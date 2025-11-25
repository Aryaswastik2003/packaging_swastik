import base64
import math

from src.models.box import BOXES, BOX_HANDLING_COST
from src.utils.utils import *
from src.utils import *
from src.configs.config import *
from flask import url_for
from src.controllers.recommendation_controller import recommend_boxes as recommend_boxes_ui
  
def recommend_boxes_for_ui(
    part_dim, part_weight, stacking_allowed, fragility, forklift_available,
    forklift_capacity, forklift_dim, annual_parts, orientation_restriction,truck
 
):
    rec = recommend_boxes_ui(
        part_dim, part_weight, stacking_allowed, fragility, forklift_available,
        forklift_capacity, forklift_dim, annual_parts, orientation_restriction
    )
    try:

        print()
        recom = rec.get("data", {}).get("recommendedOuterBox", {})
        if not recom and len(recom) == 0:
            return {
                "alternative_options": None,
                "all_options": None,
                "total_options": None,
                "rejection_log": ["No suitable box found, pls try with forklift if not selected"]
            }
        box = recom["box"]
        internal_dims = box.internal_dims
        total_weight = recom["total_weight"]
        total_parts = recom["total_parts_in_box"]
        actual_layers = recom["layers"]
        parts_per_full_layer = recom["parts_per_full_layer"]
        parts_in_top_layer = recom["parts_per_full_layer"]
        is_top_layer_partial = recom["is_top_layer_partial"]
        annual_metrics = {"annual_parts": annual_parts, "annual_cost": recom["annual_cost"]}
        insert = recom["insert_details"]
        orientation_restriction = recom["insert_orientation_details"]
        separator = recom["separator"]
        weight_breakdown =recom["weight_breakdown"]
        cost_per_part = recom["cost_per_part"]
        cost_breakdown = recom["cost_breakdown"]
        all_viable_options = recom["updated_viable_options"]
        rejection_log = recom["rejection_log"]


        option = {
                "box_details": {
                    "Box Type": box.box_type,
                    "Box Dimensions": box.dims,
                    "Internal Dimensions": internal_dims,
                    "Capacity": box.capacity_kg,
                    "Total Weight": total_weight,
                    "Max Parts": total_parts,
                    "Layers": actual_layers,
                    "Parts per Full Layer": parts_per_full_layer,
                    "Parts in Top Layer": parts_in_top_layer,
                    "Top Layer Partial": is_top_layer_partial,
                    "Boxes/Year": annual_parts,
                    "Annual Cost": annual_metrics["annual_cost"],  # ADD THIS
                    "Parts Efficiency %": insert["volume_efficiency"],
                    "Insert Overhead %": 100 - insert["volume_efficiency"],
                    "Box Used %": (total_weight / box.capacity_kg) * 100,
                    "Weight Breakdown": weight_breakdown,
                    "Orientation Restriction": orientation_restriction,
                    "image": url_for('static', filename=box.image) if box and box.image else None

                },
                "insert_details": insert,
                "separator_details": separator,
                "cost_breakdown": cost_breakdown,
                "cost_per_part": cost_per_part,
                "annual_cost": annual_metrics["annual_cost"],  # ADD THIS
            }

        for i in all_viable_options:
            i["Box Type"] = i["boxType"]
            i["Box Dimensions"] = i['box']["dims"]
            i["Max Parts"] = i["total_parts_in_box"]
            i["Annual Cost"] = i["annual_cost"]

        return {
            "system_recommendation": option,
            "alternative_options": all_viable_options,
            "all_options": all_viable_options,
            "total_options": len(all_viable_options),
            "rejection_log": rejection_log
        }
    except Exception as e:
        return {
            "system_recommendation": None,
            "alternative_options": None,
            "all_options": None,
            "total_options": None,
            "rejection_log": rec.get("data", {}).get("recommendedOuterBox", {}).get("rejection_log", "No suitable box found")
        }


def design_insert_for_box(part_dim, box_internal_dim, fragility, part_weight, orientation_restriction="None", thickness_mm=5):
    best_fit = {
        "units_per_insert": 0,
        "matrix": (0, 0),
        "cell_dims": (0, 0, 0),
        "outer_dims": (0, 0, 0),
        "part_orientation": part_dim,
        "volume_efficiency": 0,
        "standing_category": "None"
    }

    L, W, H = part_dim
    box_L, box_W, box_H = box_internal_dim
    if box_L <= 0 or box_W <= 0 or box_H <= 0:
        return None

    box_volume = box_L * box_W * box_H
    if box_volume <= 0:
        return None

    categories = categorize_orientations(part_dim)

    if orientation_restriction in (None, "None"):
        orientations = []
        for category_orientations in categories.values():
            orientations.extend(category_orientations)
    elif orientation_restriction in categories:
        orientations = categories[orientation_restriction]
    else:
        orientations = []
        for category_orientations in categories.values():
            orientations.extend(category_orientations)

    for pL, pW, pH in orientations:
        available_height = box_H - TOP_CLEARANCE
        if pH > available_height:
            continue

        cell_L = pL + (2 * SIDE_CLEARANCE)
        cell_W = pW + (2 * SIDE_CLEARANCE)

        if cell_L > box_L or cell_W > box_W:
            continue

        cols = (box_L - thickness_mm)  // (cell_L + thickness_mm)
        rows = (box_W - thickness_mm) // (cell_W + thickness_mm)
        units_this_orientation = cols * rows

        if units_this_orientation > 0:
            insert_L = box_internal_dim[0]
            insert_W = box_internal_dim[1]
            insert_H = pH + TOP_CLEARANCE

            if insert_L > box_L or insert_W > box_W or insert_H > box_H:
                continue

            part_volume = pL * pW * pH
            used_volume_parts = units_this_orientation * part_volume
            volume_efficiency = (used_volume_parts / box_volume) * 100

            standing_category = "None"
            for cat_name, cat_orientations in categories.items():
                if (pL, pW, pH) in cat_orientations:
                    standing_category = cat_name
                    break

            if (volume_efficiency > best_fit["volume_efficiency"] or
                    (volume_efficiency == best_fit["volume_efficiency"] and units_this_orientation > best_fit[
                        "units_per_insert"])):
                best_fit["units_per_insert"] = units_this_orientation
                best_fit["matrix"] = (cols, rows)
                best_fit["cell_dims"] = (cell_L, cell_W, pH + TOP_CLEARANCE)
                best_fit["outer_dims"] = (insert_L, insert_W, insert_H)
                best_fit["part_orientation"] = (pL, pW, pH)
                best_fit["volume_efficiency"] = volume_efficiency
                best_fit["standing_category"] = standing_category

    if best_fit["units_per_insert"] == 0:
        return None

    insert_L, insert_W, insert_H = best_fit["outer_dims"]
    insert_area_m2 = (insert_L / 1000) * (insert_W / 1000)

    material_specs = select_material_specs(
        fragility, part_dim, part_weight, best_fit["units_per_insert"], insert_area_m2
    )

    best_fit.update(material_specs)
    return best_fit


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
    l_empty_space = internal_dim[0] - insert_od[0]
    w_empty_space = internal_dim[1] - insert_od[1]

    if l_empty_space > ADD_EXTRA_LAYER_MARGIN:
        count_length += 1
    if w_empty_space > ADD_EXTRA_LAYER_MARGIN:
        count_width += 1

    insert_volume_length = (auto_height_mm + TOP_CLEARANCE) * (auto_width_mm + SIDE_CLEARANCE * 2 + LZ_JOINT_MARGIN) * (count_length + 1)
    insert_volume_width  = (auto_height_mm + TOP_CLEARANCE) * (auto_length_mm + SIDE_CLEARANCE * 2 + LZ_JOINT_MARGIN) * (count_length)
    total_insert_volume  = insert_volume_length + insert_volume_width

    weight_length_kg = insert_volume_length * gsm / 10**9
    weight_width_kg  = insert_volume_width  * gsm / 10**9
    total_weight_kg  = weight_length_kg + weight_width_kg
    insert["insert_weight_per_layer (kg)"] = round(total_weight_kg, 2)
    insert["insert_volume_per_layer"] = round(total_insert_volume, 2)
    insert["weight_kg"] =round(total_weight_kg, 2)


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

def recommend_boxes(part_dim, part_weight, stacking_allowed, fragility, forklift_available,
                    forklift_capacity, forklift_dim, annual_parts, orientation_restriction):
    all_viable_options = []
    rejection_log = {}
    part_volume = part_dim[0] * part_dim[1] * part_dim[2]
    for box in BOXES:
        try:
            log_key = f"{box.box_type} ({box.dims[0]}x{box.dims[1]}x{box.dims[2]})"
            # if box.dims[0]==1200 and box.dims[1]==1000 and box.dims[2]==1200:
            #     print()

            if part_volume > box.volume_limit_per_part:
                rejection_log[log_key] = f"Rejected:  Part volume ({part_volume}) > box volume_limit_per_part {box.volume_limit_per_part}."
                continue

            internal_dims = box.internal_dims
            internal_dims_with_margin = (internal_dims[0] - BOX_INSERT_MARGIN, internal_dims[1] - BOX_INSERT_MARGIN, internal_dims[2])
            separator = select_separator(box.capacity_kg * DEFAULT_BOX_WEIGHT_PERCENTAGE_FOR_SEPARATOR_SELECTION, internal_dims_with_margin)

            if forklift_available and forklift_dim:
                if not (box.dims[0] < forklift_dim[0] or box.dims[1] < forklift_dim[1]) or  box.capacity_kg > forklift_capacity:
                    rejection_log[log_key] = f"Rejected: Box footprint exceeds forklift dimensions or weight limit."
                    continue

            if part_weight > box.weight_limit_per_part_kg:
                rejection_log[log_key] = f"Rejected: Part weight exceeds weight limit per part."
                continue

            if requires_forklift(box) and not forklift_available:
                rejection_log[log_key] = f"Rejected: Requires forklift but none available."
                continue

            if not supports_fragility(box, fragility):
                rejection_log[log_key] = f"Rejected: Does not support {fragility} fragility level."
                continue

            insert = design_insert_for_box(part_dim, internal_dims_with_margin, fragility, part_weight,
                                           orientation_restriction, thickness_mm=separator.thickness)

            insert = calculate_total_insert_weight(insert, internal_dims_with_margin, separator.gsm)
            if not insert or insert["units_per_insert"] == 0:
                rejection_log[log_key] = f"Rejected: Part does not fit in any orientation."
                continue

            insert_height = insert["outer_dims"][2]
            if insert_height <= 0:
                continue

            max_layers_by_height = int(internal_dims[2] // (insert_height + insert["thickness"]) if stacking_allowed else 1)
            if max_layers_by_height < 1:
                max_layers_by_height = 1

            box_empty_mass = getattr(box, "empty_weight_kg", 0.0)
            parts_per_full_layer = insert["units_per_insert"]

            # Calculate actual insert area (not full box area)

            insert_weight_per_layer = round(insert["insert_weight_per_layer (kg)"], 2)

            actual_layers = 0
            total_parts = 0

            current_weight = 0

            separator_weight_per_unit = (internal_dims_with_margin[0] * internal_dims_with_margin[1] *  separator.gsm) / SEPARATOR_MULTIPLIER_FACTOR

            # Check if we can even fit one layer of packaging
            if current_weight + insert_weight_per_layer + separator_weight_per_unit > box.capacity_kg:
                rejection_log[
                    log_key] = f"Rejected: Insert  ({insert_weight_per_layer :.2f}kg) too heavy for box capacity ({box.capacity_kg}kg)."
                continue

            for layer_num in range(1, max_layers_by_height + 1):
                # Weight needed for this layer's packaging
                layer_insert_weight = insert_weight_per_layer

                layer_separator_weight = separator_weight_per_unit;

                # Check if we can add the layer packaging itself
                if current_weight + layer_insert_weight + layer_separator_weight > box.capacity_kg:
                    break  # Can't add another layer

                # Add the layer packaging
                current_weight += layer_insert_weight + layer_separator_weight
                actual_layers += 1
                parts_added_in_layer = 0

                # Now add parts one by one to this layer
                for part_num in range(int(parts_per_full_layer)):
                    if current_weight + part_weight <= box.capacity_kg:
                        current_weight += part_weight
                        total_parts += 1
                        parts_added_in_layer += 1

                    else:
                        break  # Can't add more parts

                # If we couldn't add any parts in this layer, remove the layer packaging
                if parts_added_in_layer == 0:
                    current_weight -= (layer_insert_weight + layer_separator_weight)
                    actual_layers -= 1
                    break

            if actual_layers == 0 or total_parts == 0:
                rejection_log[
                    log_key] = f"Rejected: Cannot fit even one part within weight constraints (box: {box_empty_mass:.2f}kg, insert: {insert_weight_per_layer:.2f}kg, separator: {separator_weight_per_unit:.2f}kg, capacity: {box.capacity_kg}kg)."
                continue
        except Exception as e:
            print(e)
            continue

        # Calculate final weights for breakdown
        part_total_weight = total_parts * part_weight
        insert_weight_total = insert_weight_per_layer * actual_layers
        separator_weight_total = separator_weight_per_unit * actual_layers
        payload_weight = part_total_weight + insert_weight_total + separator_weight_total
        total_weight = payload_weight

        # Final safety check (should always pass now)
        if total_weight > box.capacity_kg:
            rejection_log[
                log_key] = f"Rejected: Final weight {total_weight:.2f}kg exceeds capacity {box.capacity_kg}kg."
            continue

        if not forklift_available and box.box_type not in ["Foldable Crate"]:
            rejection_log[log_key] = f"Rejected: Requires forklift for handling."
            continue

        if forklift_available and forklift_capacity is not None and total_weight > forklift_capacity:
            rejection_log[log_key] = f"Rejected: Package weight exceeds forklift capacity."
            continue

        weight_breakdown = {
            "Parts": round(part_total_weight, 3),
            "Inserts": round(insert_weight_total, 3),
            "Separators": round(separator_weight_total, 3),
            "Box": round(box_empty_mass, 3),
            "Joints": round((part_total_weight + insert_weight_total + separator_weight_total), 3),
            "With_Box": round((part_total_weight + insert_weight_total + separator_weight_total + box_empty_mass), 3),
        }

        cost_per_part, cost_breakdown, _ = calculate_cost_per_part(
            box, insert, separator, actual_layers, total_parts, annual_parts, part_weight
        )

        parts_in_top_layer = total_parts - ((actual_layers - 1) * parts_per_full_layer) if actual_layers > 0 else 0
        is_top_layer_partial = parts_in_top_layer < parts_per_full_layer and parts_in_top_layer > 0

        annual_metrics = calculate_annual_cost_metrics(
            cost_per_part, total_parts, annual_parts
        )

        option = {
            "box_details": {
                "Box Type": box.box_type,
                "Box Dimensions": box.dims,
                "Internal Dimensions": internal_dims,
                "Capacity": box.capacity_kg,
                "Total Weight": total_weight,
                "Max Parts": total_parts,
                "Layers": actual_layers,
                "Parts per Full Layer": parts_per_full_layer,
                "Parts in Top Layer": parts_in_top_layer,
                "Top Layer Partial": is_top_layer_partial,
                "Boxes/Year": annual_metrics["boxes_per_year"],
                "Annual Cost": annual_metrics["annual_cost"],  # ADD THIS
                "Parts Efficiency %": insert["volume_efficiency"],
                "Insert Overhead %": 100 - insert["volume_efficiency"],
                "Box Used %": (total_weight / box.capacity_kg) * 100,
                "Weight Breakdown": weight_breakdown,
                "Orientation Restriction": orientation_restriction,
                "image": url_for('static', filename=box.image) if box and box.image else None

            },
            "insert_details": insert,
            "separator_details": separator,
            "cost_breakdown": cost_breakdown,
            "cost_per_part": cost_per_part,
            "annual_cost": annual_metrics["annual_cost"],  # ADD THIS
        }
        all_viable_options.append(option)


    if not all_viable_options:
        return {"rejection_log": rejection_log}

    # all_viable_options.sort(key=lambda x: (x["cost_per_part"], -x["box_details"]["Box Used %"]))
    all_viable_options.sort(key=lambda x: (x["annual_cost"], -x["box_details"]["Box Used %"]))


    return {
        "system_recommendation": all_viable_options[0],
        "alternative_options": all_viable_options[1:5],
        "all_options": all_viable_options,
        "total_options": len(all_viable_options),
        "rejection_log": rejection_log
    }

def calculate_mixed_boxes_per_truck(box, truck): 
    box_l, box_w, box_h = box.dims 
    truck_l, truck_w, truck_h = truck.dims


# 1️⃣ Primary orientation (lengthwise)
    boxes_along_length = truck_l // box_l
    used_length = boxes_along_length * box_l 
    remaining_length = truck_l - used_length


# 2️⃣ Secondary orientation (widthwise) in leftover length area
    boxes_along_width_section = remaining_length // box_w 
    boxes_by_width_wise = truck_w // box_l # swapped on floor


    boxes_lengthwise_total = boxes_along_length * (truck_w // box_w) 
    boxes_widthwise_total = boxes_along_width_section * boxes_by_width_wise

    total_boxes = (boxes_lengthwise_total + boxes_widthwise_total) * (truck_h // box_h) 

    return total_boxes


def calculate_box_3d_coordinates(box, boxes_per_truck=None, truck=None):
    """
    Calculate 3D coordinates for box placement visualization.
    Returns base layer coordinates + metadata for efficient rendering.
    
    Args:
        box: Box object with dims attribute (L, W, H)
        boxes_per_truck: Optional - if provided, used for validation
        truck: Optional - Truck object with dims attribute (L, W, H)
    
    Returns:
        dict: Visualization data with base layer coordinates
    """
    if not truck:
        # Return box dimensions only if no truck specified
        return {
            'box_dimensions': {
                'length': box.dims[0],
                'width': box.dims[1],
                'height': box.dims[2]
            },
            'message': 'No truck specified - box dimensions only'
        }
    
    box_l, box_w, box_h = box.dims
    truck_l, truck_w, truck_h = truck.dims
    
    # Primary orientation calculations (matches calculate_mixed_boxes_per_truck logic)
    boxes_along_length = truck_l // box_l
    boxes_along_width = truck_w // box_w
    used_length = boxes_along_length * box_l
    remaining_length = truck_l - used_length
    
    # Calculate layers
    total_layers = truck_h // box_h
    
    # Generate base layer coordinates
    base_layer_positions = []
    
    # Primary orientation (lengthwise)
    for i in range(boxes_along_length):
        for j in range(boxes_along_width):
            base_layer_positions.append({
                'x': i * box_l,
                'y': j * box_w,
                'z': 0,
                'orientation': 'lengthwise',
                'rotation': 0
            })
    
    # Secondary orientation (widthwise) in remaining space
    if remaining_length >= box_w:
        boxes_along_width_section = remaining_length // box_w
        boxes_by_width_wise = truck_w // box_l
        
        for i in range(boxes_along_width_section):
            for j in range(boxes_by_width_wise):
                base_layer_positions.append({
                    'x': used_length + (i * box_w),
                    'y': j * box_l,
                    'z': 0,
                    'orientation': 'widthwise',
                    'rotation': 90
                })
    
    boxes_per_layer = len(base_layer_positions)
    calculated_total = boxes_per_layer * total_layers
    
    # Calculate utilization
    box_volume = box_l * box_w * box_h
    truck_volume = truck_l * truck_w * truck_h
    volume_utilization = (calculated_total * box_volume) / truck_volume * 100
    
    return {
        'box_dimensions': {
            'length': box_l,
            'width': box_w,
            'height': box_h
        },
        'truck_dimensions': {
            'length': truck_l,
            'width': truck_w,
            'height': truck_h
        },
        'base_layer': base_layer_positions,
        'total_layers': total_layers,
        'boxes_per_layer': boxes_per_layer,
        'total_boxes': calculated_total,
        'layer_height': box_h,
        'volume_utilization_percent': round(volume_utilization, 2),
        'layout_info': {
            'primary_orientation_boxes': boxes_along_length * boxes_along_width,
            'secondary_orientation_boxes': boxes_per_layer - (boxes_along_length * boxes_along_width),
            'boxes_along_length': boxes_along_length,
            'boxes_along_width': boxes_along_width,
            'remaining_length': remaining_length
        }
    }


def enhance_recommendation_with_3d_coords(recommendation_data, truck=None):
    """
    Add 3D visualization coordinates to existing recommendation
    
    Args:
        recommendation_data: Output from recommend_boxes_for_ui
        truck: Optional Truck object
        
    Returns:
        Enhanced recommendation with visualization_3d field
    """
    if not recommendation_data or not isinstance(recommendation_data, dict):
        return recommendation_data
    
    try:
        # Check if we have system recommendation
        if 'system_recommendation' in recommendation_data:
            sys_rec = recommendation_data['system_recommendation']
            
            # Get box from box_details
            if 'box_details' in sys_rec:
                box_details = sys_rec['box_details']
                
                # Create a mock Box object from box_details
                from src.models.box import Box
                box = Box(
                    box_type=box_details.get('Box Type', 'Unknown'),
                    dims=tuple(box_details.get('Box Dimensions', (0, 0, 0))),
                    internal_dims=tuple(box_details.get('Internal Dimensions', (0, 0, 0))),
                    capacity_kg=box_details.get('Capacity', 0),
                    empty_weight_kg=box_details['Weight Breakdown'].get('Box', 0) if 'Weight Breakdown' in box_details else 0,
                    image=box_details.get('image', '')
                )
                
                # Add 3D coordinates
                if truck:
                    sys_rec['visualization_3d'] = calculate_box_3d_coordinates(
                        box, 
                        boxes_per_truck=None,
                        truck=truck
                    )
                else:
                    sys_rec['visualization_3d'] = calculate_box_3d_coordinates(box)
        
        # Also add to alternative options if they exist
        if 'alternative_options' in recommendation_data and truck:
            for alt_option in recommendation_data['alternative_options'][:3]:  # Limit to first 3
                if 'box_details' in alt_option:
                    box_details = alt_option['box_details']
                    from src.models.box import Box
                    box = Box(
                        box_type=box_details.get('Box Type', 'Unknown'),
                        dims=tuple(box_details.get('Box Dimensions', (0, 0, 0))),
                        internal_dims=tuple(box_details.get('Internal Dimensions', (0, 0, 0))),
                        capacity_kg=box_details.get('Capacity', 0),
                        empty_weight_kg=box_details['Weight Breakdown'].get('Box', 0) if 'Weight Breakdown' in box_details else 0,
                        image=box_details.get('image', '')
                    )
                    alt_option['visualization_3d'] = calculate_box_3d_coordinates(box, truck=truck)
                    
    except Exception as e:
        print(f"Error adding 3D coordinates: {e}")
        # Don't fail the whole response if 3D coords fail
        pass
    
    return recommendation_data
# def calculate_boxes_per_truck(box, truck):
#     box_l, box_w, box_h = box.dims
#     truck_l, truck_w, truck_h = truck.dims

#     boxes_by_length = truck_l // box_l
#     boxes_by_width = truck_w // box_w
#     boxes_by_height = truck_h // box_h

#     boxes_by_dims = boxes_by_length * boxes_by_width * boxes_by_height
#     return max(0, boxes_by_dims)


def calculate_truck_utilization(box, box_weight, boxes_per_truck, truck):
    box_l, box_w, box_h = box.dims
    truck_l, truck_w, truck_h = truck.dims

    box_volume = box_l * box_w * box_h
    truck_volume = truck_l * truck_w * truck_h
    volume_utilization = (boxes_per_truck * box_volume) / truck_volume * 100

    total_weight = boxes_per_truck * box_weight
    weight_utilization = (total_weight / truck.payload_kg) * 100

    return volume_utilization, weight_utilization


def calculate_trip_cost(truck, distance, route_percentages, boxes_per_truck, box_type, box_asset_cost):
    if distance <= 0:
        return 0, 0, 0, 0, 0

    fuel_cost = 0
    co2_emission = 0

    for route_type, percentage in route_percentages.items():
        if percentage > 0:
            route_distance = distance * (percentage / 100)
            fuel_rate = FUEL_COST_PER_KM.get(truck.name, {}).get(route_type, 10)
            co2_rate = CO2_FACTORS.get(route_type, 0.1)

            fuel_cost += route_distance * fuel_rate
            co2_emission += route_distance * co2_rate

    handling_cost_per_box = BOX_HANDLING_COST.get(box_type, FALLBACK_BOX_HANDLING_COST)
    total_handling_cost = boxes_per_truck * handling_cost_per_box
    
    total_asset_cost = boxes_per_truck * box_asset_cost

    total_trip_cost = truck.trip_cost + fuel_cost + total_handling_cost + total_asset_cost

    return total_trip_cost, fuel_cost, total_handling_cost, total_asset_cost, co2_emission

