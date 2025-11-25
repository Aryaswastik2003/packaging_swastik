import base64
import logging
import math

import pandas as pd
from flask import url_for

from src.models.box import BOXES, BOX_HANDLING_COST, box_list, create_box_from_dict, FOLDABILITY_FACTOR
from src.utils.utils import *
from src.configs.config import *
from datetime import datetime
import traceback
import uuid


import uuid

def make_serializable(obj):
    """
    Recursively convert objects to JSON-serializable types.
    Handles:
    - Custom classes (uses __dict__)
    - UUID -> str
    - datetime -> ISO format
    - Tuples -> lists
    """
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    elif isinstance(obj, dict):
        return {k: make_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [make_serializable(v) for v in obj]
    elif isinstance(obj, tuple):
        return [make_serializable(v) for v in obj]
    elif isinstance(obj, uuid.UUID):
        return str(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif hasattr(obj, "__dict__"):
        return make_serializable(vars(obj))  # recursively convert class instances
    else:
        return str(obj)  # fallback: convert unknown objects to string


def design_insert_for_box(part_dim, box_internal_dim, fragility, part_weight, orientation_restriction="None", thickness_mm=5):
    list_best_fit = {}

    L, W, H = part_dim
    box_L, box_W, box_H = box_internal_dim
    if box_L <= 0 or box_W <= 0 or box_H <= 0:
        return None

    box_volume = box_L * box_W * box_H
    if box_volume <= 0:
        return None

    categories = categorize_orientations(part_dim)


    for cat_name, cat_orientations in categories.items():
        count = 0
        for pL, pW, pH in cat_orientations:
            best_fit = {
                "units_per_insert": 0,
                "matrix": (0, 0),
                "cell_dims": (0, 0, 0),
                "outer_dims": (0, 0, 0),
                "part_orientation": part_dim,
                "volume_efficiency": 0,
                "standing_category": cat_name
            }
            available_height = box_H - TOP_CLEARANCE
            if pH > available_height:
                list_best_fit[cat_name + "_"+ str(count)] = best_fit
                count +=90
                continue

            cell_L = pL + (2 * SIDE_CLEARANCE)
            cell_W = pW + (2 * SIDE_CLEARANCE)

            if cell_L > box_L or cell_W > box_W:
                list_best_fit[cat_name + "_" + str(count)] = best_fit
                count += 90
                continue

            cols = (box_L - thickness_mm)  // (cell_L + thickness_mm)
            rows = (box_W - thickness_mm) // (cell_W + thickness_mm)
            units_this_orientation = cols * rows

            if units_this_orientation > 0:
                insert_L = box_internal_dim[0]
                insert_W = box_internal_dim[1]
                insert_H = pH + TOP_CLEARANCE

                if insert_L > box_L or insert_W > box_W or insert_H > box_H:
                    list_best_fit[cat_name + "_" + str(count)] = best_fit
                    count += 90
                    continue

                part_volume = pL * pW * pH
                used_volume_parts = units_this_orientation * part_volume
                volume_efficiency = (used_volume_parts / box_volume) * 100


                best_fit["units_per_insert"] = units_this_orientation
                best_fit["matrix"] = (cols, rows)
                best_fit["cell_dims"] = (cell_L, cell_W, pH + TOP_CLEARANCE)
                best_fit["outer_dims"] = (insert_L, insert_W, insert_H)
                best_fit["part_orientation"] = (pL, pW, pH)
                best_fit["volume_efficiency"] = volume_efficiency
                best_fit["standing_category"] = cat_name

                insert_L, insert_W, insert_H = best_fit["outer_dims"]
                insert_area_m2 = (insert_L / 1000) * (insert_W / 1000)

                material_specs = select_material_specs(
                    fragility, part_dim, part_weight, best_fit["units_per_insert"], insert_area_m2
                )

                best_fit.update(material_specs)
                list_best_fit[cat_name + "_" + str(count)] = best_fit
                count += 90
    return list_best_fit


def get_separator_details(insert, stacking_allowed):
    if not stacking_allowed or not insert:
        return {"needed": False, "type": "N/A", "weight_kg": 0.0, "note": "Stacking disabled."}
    if insert["type"] in ("Polypropylene", "Thermo-vac Polypropylene Tray"):
        return {"needed": True, "type": "Honeycomb Layer Pad", "weight_kg": 1.49,
                "note": "Adds strength between stacked layers."}
    return {"needed": True, "type": "Polypropylene Sheet Separator", "weight_kg": 1.0,
            "note": "General separator for multiple layers."}

def calculate_total_insert_weight(
    insert,
    internal_dim,
    gsm
) -> dict:
    count_length = insert["matrix"][0]
    count_width= insert["matrix"][1]
    auto_height_mm = insert['part_orientation'][2]
    auto_length_mm = insert['part_orientation'][0]
    auto_width_mm = insert['part_orientation'][1]

    insert_od = insert['outer_dims']
    l_empty_space = internal_dim[0] - ((auto_length_mm + SIDE_CLEARANCE * 2 + insert["thickness"]) * insert["matrix"][0]) + insert["thickness"]
    w_empty_space = internal_dim[1] - ((auto_width_mm + SIDE_CLEARANCE * 2 + insert["thickness"]) * insert["matrix"][1]) + insert["thickness"]

    if l_empty_space > ADD_EXTRA_LAYER_MARGIN:
        count_length += 1
    if w_empty_space > ADD_EXTRA_LAYER_MARGIN:
        count_width += 1

    # insert_volume_length = (auto_height_mm + TOP_CLEARANCE) * (auto_width_mm + SIDE_CLEARANCE * 2 + LZ_JOINT_MARGIN) * (count_length)
    # insert_volume_width  = (auto_height_mm + TOP_CLEARANCE) * (auto_length_mm + SIDE_CLEARANCE * 2 + LZ_JOINT_MARGIN) * (count_length)
    insert_volume_length = round((((insert_od[0] + (LZ_JOINT_MARGIN)) * insert_od[2]) * count_length))
    insert_volume_width = round((((insert_od[1] + (LZ_JOINT_MARGIN))* insert_od[2]) * count_width))

    total_insert_volume  = insert_volume_length + insert_volume_width

    weight_length_kg = insert_volume_length * gsm / 10**9
    weight_width_kg  = insert_volume_width  * gsm / 10**9
    total_weight_kg  = weight_length_kg + weight_width_kg
    insert["insert_weight_per_layer (kg)"] = total_weight_kg
    insert["insert_volume_per_layer"] = round(total_insert_volume, 2)
    insert["weight_kg"] = total_weight_kg


    return insert


def calculate_annual_cost_metrics(cost_per_part, total_parts_per_box, annual_parts):
    """Calculate total annual costs and boxes needed"""
    boxes_needed_per_year = math.ceil(annual_parts / total_parts_per_box)
    annual_cost = cost_per_part * annual_parts

    return {
        "boxes_per_year": boxes_needed_per_year,
        "annual_cost": round(annual_cost, 2),
        "cost_per_part": cost_per_part
    }

def calculate_cost_per_part(box, insert, separator, layers, fit_count, annual_parts, part_weight):
    if fit_count <= 0:
        return float('inf'), {}, {}

    part_total_weight = fit_count * part_weight
    insert_weight_total = insert["weight_kg"] * layers
    separator_weight_total = separator.weight_kg * max(1, layers - 1)
    box_empty_mass = getattr(box, "empty_weight_kg", 0.0)

    package_weight = part_total_weight + insert_weight_total + separator_weight_total
    total_weight = package_weight + box_empty_mass

    weight_breakdown = {
        "Parts": round(part_total_weight, 3),
        "Inserts": round(insert_weight_total, 3),
        "Separators": round(separator_weight_total, 3),
        "Box": round(box_empty_mass, 3),
        "Total Weight": round(total_weight, 3),
    }

    handling_cost = BOX_HANDLING_COST.get(box.box_type, FALLBACK_BOX_HANDLING_COST)
    asset_cost = getattr(box, "asset_cost", 0.0)

    # Calculate material costs
    insert_material_cost = insert_weight_total * insert.get("cost_per_kg", FALLBACK_INSERT_COST_PER_KG)
    separator_material_cost = separator_weight_total * separator.cost_per_kg

    cost_per_box = handling_cost + asset_cost + insert_material_cost + separator_material_cost
    cost_per_part = cost_per_box / fit_count if fit_count > 0 else float('inf')

    cost_breakdown = {
        "handling_cost_per_box": handling_cost,
        "asset_cost_per_box": asset_cost,
        "insert_material_cost": round(insert_material_cost, 2),
        "separator_material_cost": round(separator_material_cost, 2),
        "total_cost_per_box": round(cost_per_box, 2),
        "cost_per_part": round(cost_per_part, 2)
    }

    return cost_per_part, cost_breakdown, weight_breakdown



def recommend_boxes(part_dim, part_weight, stacking_allowed, fragility,
                    forklift_available, forklift_capacity, forklift_dim,
                    annual_parts, orientation_restriction, box=None):
    try:
        if orientation_restriction in (None, "None", []):
            orientation_restriction = ORIENTATIONS
        if orientation_restriction in ORIENTATIONS:
            orientation_restriction = [orientation_restriction]
        orientation_restriction_org = orientation_restriction.copy()
        orientation_restriction = ORIENTATIONS
        all_viable_options = []
        rejection_log = {}
        part_volume = part_dim[0] * part_dim[1] * part_dim[2]
        boxes = box_list()

        selected_box = None
        try:
            if box:
                selected_box = box.copy()
                selected_box_ = create_box_from_dict(selected_box)
                temp = [str(b) for b in boxes]
                if str(selected_box_) not in temp:
                    boxes.append(selected_box_)
        except Exception as e:
            logging.error("Not able to process with:  "+str(e))
            rejection_log = {"message": "Not able to process with:  "+str(e)}

        for box in boxes:

            try:
                log_key = f"{box.box_type} ({box.dims[0]}x{box.dims[1]}x{box.dims[2]})"

                if part_volume > box.volume_limit_per_part:
                    rejection_log[log_key] = "Rejected: Part volume exceeds limit."
                    continue

                internal_dims = box.internal_dims
                internal_dims_with_margin = (
                    internal_dims[0] - BOX_INSERT_MARGIN,
                    internal_dims[1] - BOX_INSERT_MARGIN,
                    internal_dims[2]
                )
                separator = select_separator(
                    box.capacity_kg * DEFAULT_BOX_WEIGHT_PERCENTAGE_FOR_SEPARATOR_SELECTION,
                    internal_dims_with_margin
                )

                if forklift_available and forklift_dim:
                    if not (box.dims[0] < forklift_dim[0] and box.dims[1] < forklift_dim[1]) or box.capacity_kg > forklift_capacity:
                        rejection_log[log_key] = "Rejected: Box exceeds forklift limits."
                        continue

                if part_weight > box.weight_limit_per_part_kg:
                    rejection_log[log_key] = "Rejected: Part too heavy for box."
                    continue

                if requires_forklift(box) and not forklift_available:
                    rejection_log[log_key] = "Rejected: Forklift required but unavailable."
                    continue

                if not supports_fragility(box, fragility):
                    rejection_log[log_key] = f"Rejected: Not suitable for {fragility} fragility."
                    continue
                if box.dims == (1200, 800, 1100):
                    print()

                inserts = design_insert_for_box(
                    part_dim, internal_dims_with_margin, fragility, part_weight,
                    orientation_restriction, thickness_mm=separator.thickness
                )

                for insert_name, insert in inserts.items():
                    if box.box_type == "PLS" and box.dims == (1200, 1000, 450):
                        print()
                    try:
                        insert = calculate_total_insert_weight(insert, internal_dims_with_margin, separator.gsm)
                        if not insert or insert["units_per_insert"] == 0:
                            rejection_log[log_key] = "Rejected: Cannot fit part in any orientation."
                            continue

                        insert_height = insert["outer_dims"][2]
                        if insert_height <= 0:
                            continue

                        max_layers_by_height = int(
                            internal_dims[2] // (insert_height + insert["thickness"])
                            if stacking_allowed else 1
                        )
                        if max_layers_by_height < 1:
                            max_layers_by_height = 1

                        box_empty_mass = getattr(box, "empty_weight_kg", 0.0)
                        parts_per_full_layer = insert["units_per_insert"]
                        insert_weight_per_layer = round(insert["insert_weight_per_layer (kg)"], 2)
                        actual_layers = 0
                        total_parts = 0
                        current_weight = 0

                        separator_weight_per_unit = (
                            (internal_dims_with_margin[0] * internal_dims_with_margin[1] * separator.gsm)
                            / SEPARATOR_MULTIPLIER_FACTOR
                        )

                        if current_weight + insert_weight_per_layer + separator_weight_per_unit > box.capacity_kg:
                            rejection_log[log_key] = "Rejected: Insert too heavy for box capacity."
                            continue

                        for _ in range(1, max_layers_by_height + 1):
                            layer_insert_weight = insert_weight_per_layer
                            layer_separator_weight = separator_weight_per_unit

                            if current_weight + layer_insert_weight + layer_separator_weight > box.capacity_kg:
                                break

                            current_weight += layer_insert_weight + layer_separator_weight
                            actual_layers += 1
                            parts_added_in_layer = 0
                            if ALLOW_PARTIAL_LAYER:
                                for _ in range(int(parts_per_full_layer)):
                                    if current_weight + part_weight <= box.capacity_kg:
                                        current_weight += part_weight
                                        total_parts += 1
                                        parts_added_in_layer += 1
                                    else:
                                        break

                                if parts_added_in_layer == 0:
                                    current_weight -= (layer_insert_weight + layer_separator_weight)
                                    actual_layers -= 1
                                    break
                            else:
                                if current_weight + (parts_per_full_layer * part_weight) <= box.capacity_kg:
                                    current_weight += (parts_per_full_layer * part_weight)
                                    total_parts += parts_per_full_layer
                                    parts_added_in_layer += parts_per_full_layer
                                else:
                                    break
                                if parts_added_in_layer == 0:
                                    current_weight -= (layer_insert_weight + layer_separator_weight)
                                    actual_layers -= 1
                                    break


                        if actual_layers == 0 or total_parts == 0:
                            rejection_log[log_key] = "Rejected: Cannot fit any part within constraints."
                            continue


                        # ---- Weight Breakdown ----
                        part_total_weight = total_parts * part_weight
                        insert_weight_total = insert_weight_per_layer * actual_layers
                        separator_weight_total = separator_weight_per_unit * actual_layers
                        payload_weight = part_total_weight + insert_weight_total + separator_weight_total
                        total_weight = payload_weight

                        if total_weight > box.capacity_kg:
                            rejection_log[log_key] = "Rejected: Final total weight exceeds capacity."
                            continue

                        if not forklift_available and box.box_type not in ["Foldable Crate"]:
                            rejection_log[log_key] = "Rejected: Forklift required for this box."
                            continue

                        if forklift_available and forklift_capacity is not None and total_weight > forklift_capacity:
                            rejection_log[log_key] = "Rejected: Package weight exceeds forklift capacity."
                            continue

                        weight_breakdown = {
                            "Parts": round(part_total_weight, 3),
                            "Inserts": round(insert_weight_total, 3),
                            "Separators": round(separator_weight_total, 3),
                            "Box": round(box_empty_mass, 3),
                            "Joints": round((part_total_weight + insert_weight_total + separator_weight_total), 3),
                            "With_Box": round(
                                (part_total_weight + insert_weight_total + separator_weight_total + box_empty_mass), 3),
                        }

                        # ---- Costing ----
                        cost_per_part, cost_breakdown, _ = calculate_cost_per_part(
                            box, insert, separator, actual_layers, total_parts, annual_parts, part_weight
                        )

                        parts_in_top_layer = total_parts - ((actual_layers - 1) * parts_per_full_layer) if actual_layers > 0 else 0
                        is_top_layer_partial = parts_in_top_layer < parts_per_full_layer and parts_in_top_layer > 0

                        annual_metrics = calculate_annual_cost_metrics(cost_per_part, total_parts, annual_parts)

                        # ---- Prepare structured recommendation ----
                        option = {
                            "box": box,
                            "boxImage": box.image if box.image else None,
                            "boxFoldability": FOLDABILITY_FACTOR.get(box.box_type, round(1/3, 2)),
                            "boxType": box.box_type,
                            "payloadLimit": {"value": box.capacity_kg, "unit": "kg"},
                            "boxCost": {"value": round(cost_per_part * total_parts, 2), "currency": "INR"},
                            "foldability": getattr(box, "foldability", 1.0),
                            "co2_emission": box.co2_emissions_tCO2e,
                            "internalDimensions": {
                                "length": {"value": internal_dims[0], "unit": "mm"},
                                "width": {"value": internal_dims[1], "unit": "mm"},
                                "height": {"value": internal_dims[2], "unit": "mm"}
                            },
                            "externalDimensions": {
                                "length": {"value": box.dims[0], "unit": "mm"},
                                "width": {"value": box.dims[1], "unit": "mm"},
                                "height": {"value": box.dims[2], "unit": "mm"}
                            },
                            "whyRecommendation": [
                                f"Part dimensions {part_dim[0]}×{part_dim[1]}×{part_dim[2]} mm fit within internal {internal_dims[0]}×{internal_dims[1]}×{internal_dims[2]} mm.",
                                f"Container payload capacity {box.capacity_kg} kg accommodates part weight {part_weight} kg safely.",
                                f"Fragility '{fragility}' supported by insert & separator design.",
                                f"Optimized for minimal empty volume and cost efficiency."
                            ],
                            "created_at": datetime.utcnow().isoformat() + "Z",
                            "updated_at": datetime.utcnow().isoformat() + "Z",
                            "insert_details": insert,
                            "insert_orientation_details": insert_name,
                            "layers": actual_layers,
                            "parts_per_full_layer": parts_per_full_layer,
                            "parts_in_top_ayer": parts_in_top_layer,
                            "is_top_layer_partial": is_top_layer_partial,
                            "separator": separator,
                            "separator_dimensions": internal_dims_with_margin[:2],
                            "total_parts_in_box": total_parts,
                            "total_weight": total_weight,
                            "weight_breakdown": weight_breakdown,
                            "cost_per_part": cost_per_part,
                            "cost_breakdown": cost_breakdown,
                            "Parts Efficiency %": insert["volume_efficiency"],
                            "Box Used %": (total_weight / box.capacity_kg) * 100,
                        }
                        option["annual_cost"] = annual_metrics["annual_cost"]

                        all_viable_options.append(option)
                    except Exception as e:
                        rejection_log[log_key] = str(e)
            except Exception as e:
                print(f"Inner Loop Error: {e}")
                continue



        # =====================================
        # No suitable box found
        # =====================================
        if not all_viable_options:
            return {
                "success": False,
                "message": "No suitable outer box found for the given specifications",
                "error": {
                    "code": "NO_RECOMMENDATION_FOUND",
                    "details": "Unable to find a box that meets all specified constraints (dimensions, weight, fragility, forklift requirements)."
                },
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }

        # Sort by annual cost
        updated_viable_options = []

        orientation_restriction= orientation_restriction_org
        for rist  in orientation_restriction:
            for option in all_viable_options:
                if option['insert_orientation_details'].startswith(rist):
                    updated_viable_options.append(option)
        updated_viable_options.sort(key=lambda x: x["annual_cost"])

        best_option = updated_viable_options[0]

        if selected_box:
            for option in updated_viable_options:
                if selected_box["box_type"] == option['box'].box_type:
                    if tuple(selected_box["dims"]) == option['box'].dims:
                        best_option = option
                        break


        orientation_details = []

        for option in all_viable_options:
            if option['box'].box_type == best_option['box'].box_type:
                if option['box'].dims == best_option['box'].dims:
                    orientation_details.append(option)
        orientation_details = orientation_details[:6]
        best_option["orientation_details"] = [make_serializable(i) for i in orientation_details]
        other_options = pd.DataFrame([make_serializable(i) for i in updated_viable_options])
        other_options = other_options.drop(axis=1, columns=["orientation_details"])
        other_options = other_options.drop_duplicates(["box"], keep="first")
        other_options = other_options.drop_duplicates(["annual_cost"], keep="first")
        best_option["updated_viable_options"] = other_options.to_dict("records")
        best_option["rejection_log"] = rejection_log


        return {
            "success": True,
            "message": "Outer box recommendation generated successfully",
            "data": {"recommendedOuterBox": best_option},
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

    except ValueError as e:
        # Example: Validation issue
        return {
            "success": False,
            "message": "Validation failed",
            "error": {
                "code": "VALIDATION_ERROR",
                "details": [{"field": "input", "message": str(e)}]
            },
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

    except Exception as e:
        # Generic server error
        print(traceback.format_exc())
        return {
            "success": False,
            "message": "Internal server error occurred",
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "details": str(e)
            },
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
