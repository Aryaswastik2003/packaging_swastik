from datetime import datetime
from functools import wraps
from typing import Tuple

from flask import request, jsonify

from src.configs.config import *
# from src.models.box import Box
from src.models.separators import Separator, INSERTS_COSTS, SEPARATORS, inserts_list
import uuid
from datetime import datetime, date
from decimal import Decimal
from src.configs.config import (
    INSERT_THICKNESS_STANDARD, INSERT_THICKNESS_HEAVY, HEAVY_LOAD_THRESHOLD,
    GSM_LOAD_RANGES, MATERIAL_TYPES, PP_DENSITY_G_MM3,
    HIGH_FRAGILITY_AREA_THRESHOLD, HIGH_FRAGILITY_SIZE_FACTOR_THRESHOLD,
    AREA_WEIGHT_FACTOR, FALLBACK_INSERT_COST_PER_KG
)


def calculate_part_size_factor(part_dim):
    L, W, H = part_dim
    volume_cm3 = (L * W * H) / 1000
    if volume_cm3 <= 50:
        return 0.2
    elif volume_cm3 <= 200:
        return 0.4
    elif volume_cm3 <= 500:
        return 0.6
    elif volume_cm3 <= 1000:
        return 0.8
    return 1.0


def calculate_load_factor(part_weight, units_per_insert):
    total_weight = part_weight * units_per_insert
    if total_weight <= 5:
        return 0.3
    elif total_weight <= 15:
        return 0.6
    elif total_weight <= 30:
        return 0.8
    return 1.0


# def select_material_specs(fragility, part_dim, part_weight, units_per_insert, insert_area_m2):
#     size_factor = calculate_part_size_factor(part_dim)
#     load_factor = calculate_load_factor(part_weight, units_per_insert)
#
#     total_load = part_weight * units_per_insert
#     insert_thickness = 6.0 if total_load > 20 or fragility == "High" else 5.0
#
#     # Determine GSM based on load
#     if total_load <= 30:
#         gsm = 750
#     elif total_load <= 150:
#         gsm = 900
#     elif total_load <= 200:
#         gsm = 1000
#     elif total_load <= 250:
#         gsm = 1200
#     elif total_load <= 300:
#         gsm = 1400
#     elif total_load <= 400:
#         gsm = 1500
#     else:
#         gsm = 1600
#
#     cost_per_kg = INSERTS_COSTS.get(gsm, 175)
#
#     if fragility == "High":
#         if insert_area_m2 >= 0.02 or size_factor >= 0.6:
#             volume_mm3 = insert_area_m2 * 1e6 * insert_thickness
#             weight_kg = (volume_mm3 * PP_DENSITY_G_MM3) / 1000.0
#             return {
#                 "type": "Thermo-vac Polypropylene Tray",
#                 "gsm_or_thickness": f"{insert_thickness}mm Polypropylene sheet",
#                 "weight_kg": round(weight_kg, 2),
#                 "cost_per_kg": cost_per_kg,
#                 "note": f"Form-fit tray for fragile parts (thickness: {insert_thickness}mm)",
#                 "thickness": insert_thickness
#             }
#         else:
#             weight_kg = insert_area_m2 * (insert_thickness / 10.0)
#             return {
#                 "type": "Woven Polypropylene Pouch",
#                 "gsm_or_thickness": f"{insert_thickness}mm equivalent thickness",
#                 "weight_kg": round(weight_kg, 2),
#                 "cost_per_kg": cost_per_kg,
#                 "note": f"Soft pouch for small/fragile parts (thickness: {insert_thickness}mm)",
#                 "thickness": insert_thickness
#             }
#
#     volume_mm3 = insert_area_m2 * 1e6 * insert_thickness
#     weight_kg = (volume_mm3 * PP_DENSITY_G_MM3) / 1000.0
#     return {
#         "type": "Polypropylene",
#         "gsm_or_thickness": f"{insert_thickness}mm corrugated Polypropylene",
#         "weight_kg": round(weight_kg, 2),
#         "cost_per_kg": cost_per_kg,
#         "note": f"Grid partition (thickness: {insert_thickness}mm, load factor: {load_factor:.1f})",
#         "thickness": insert_thickness
#     }

def get_insert_thickness(total_load, fragility):
    """
    Determine insert thickness based on load and fragility.
    Returns thickness in MM.
    """
    # Default to 6MM for heavy loads or high fragility
    if total_load > HEAVY_LOAD_THRESHOLD or fragility == "High":
        return 6

    # Find thickness based on weight ranges
    for min_weight, max_weight, thickness in WEIGHT_THICKNESS_RANGES:
        if min_weight <= total_load <= max_weight:
            return thickness
    return 6


def select_material_specs(fragility, part_dim, part_weight, units_per_insert, insert_area_m2):
    """
    Select appropriate material specifications based on fragility, dimensions, and load

    Args:
        fragility: "Low", "Medium", or "High"
        part_dim: (L, W, H) in mm
        part_weight: Weight in kg
        units_per_insert: Number of parts per insert
        insert_area_m2: Insert area in square meters

    Returns:
        dict: Material specifications including type, thickness, weight, cost
    """


    # Calculate factors
    size_factor = calculate_part_size_factor(part_dim)
    load_factor = calculate_load_factor(part_weight, units_per_insert)
    total_load = part_weight * units_per_insert

    # Determine insert thickness
    insert_thickness = get_insert_thickness(total_load, fragility)

    # Determine GSM based on total load
    gsm = _get_gsm_for_load(total_load, GSM_LOAD_RANGES)

    # Get cost per kg
    cost_per_kg = INSERTS_COSTS.get(gsm, FALLBACK_INSERT_COST_PER_KG)

    # Select material type and calculate weight
    if fragility == "High":
        if (insert_area_m2 >= HIGH_FRAGILITY_AREA_THRESHOLD or
                size_factor >= HIGH_FRAGILITY_SIZE_FACTOR_THRESHOLD):
            # Large fragile parts - use thermoformed tray
            material_config = MATERIAL_TYPES["HIGH_FRAGILITY_LARGE"]
            weight_kg = _calculate_volume_weight(insert_area_m2, insert_thickness)
        else:
            # Small fragile parts - use soft pouch
            material_config = MATERIAL_TYPES["HIGH_FRAGILITY_SMALL"]
            weight_kg = _calculate_area_weight(insert_area_m2, insert_thickness)
    else:
        # Standard parts - use PP grid partition
        material_config = MATERIAL_TYPES["STANDARD"]
        weight_kg = _calculate_volume_weight(insert_area_m2, insert_thickness)

    # Build response
    return {
        "type": material_config["type"],
        "gsm_or_thickness": material_config["gsm_or_thickness"].format(thickness=insert_thickness),
        "weight_kg": round(weight_kg, 2),
        "cost_per_kg": cost_per_kg,
        "note": material_config["note"].format(
            thickness=insert_thickness,
            load_factor=load_factor
        ),
        "thickness": insert_thickness,
        "gsm": gsm
    }


def _get_gsm_for_load(total_load, gsm_ranges):
    """
    Get appropriate GSM value based on total load

    Args:
        total_load: Total weight in kg
        gsm_ranges: List of (max_load, gsm) tuples

    Returns:
        int: GSM value
    """
    for max_load, gsm in gsm_ranges:
        if total_load <= max_load:
            return gsm
    return gsm_ranges[-1][1]  # Return highest GSM if exceeds all ranges


def _calculate_volume_weight(insert_area_m2, thickness_mm):
    """
    Calculate weight based on volume (area × thickness × density)

    Args:
        insert_area_m2: Area in square meters
        thickness_mm: Thickness in millimeters

    Returns:
        float: Weight in kg
    """
    from src.configs.config import PP_DENSITY_G_MM3

    volume_mm3 = insert_area_m2 * 1e6 * thickness_mm
    weight_kg = (volume_mm3 * PP_DENSITY_G_MM3) / 1000.0
    return weight_kg


def _calculate_area_weight(insert_area_m2, thickness_mm):
    """
    Calculate weight based on area (simplified calculation for soft materials)

    Args:
        insert_area_m2: Area in square meters
        thickness_mm: Thickness in millimeters

    Returns:
        float: Weight in kg
    """
    from src.configs.config import AREA_WEIGHT_FACTOR

    weight_kg = insert_area_m2 * (thickness_mm / AREA_WEIGHT_FACTOR)
    return weight_kg


def categorize_orientations(part_dim):
    L, W, H = part_dim
    return {
        "Height Standing": [(L, W, H), (W, L, H)],
        "Length Standing": [(H, W, L), (W, H, L)],
        "Width Standing": [(L, H, W), (H, L, W)]
    }


def get_route_distance(source, destination):
    if source == destination:
        return 0
    route = (source, destination)
    reverse_route = (destination, source)
    if route in ROUTE_DISTANCES:
        return ROUTE_DISTANCES[route]
    elif reverse_route in ROUTE_DISTANCES:
        return ROUTE_DISTANCES[reverse_route]
    return 500


def requires_forklift(box) -> bool:
    return box.box_type in ["FLC", "PLS"]


def supports_fragility(box, fragility: str) -> bool:
    if box.box_type == "Foldable Crate":
        return True
    elif box.box_type == "FLC":
        return True
    elif box.box_type == "PLS":
        return fragility in ["Low", "Medium"]
    return True



def select_separator(weight_kg, dim):
    all_weights = {}

    for spec in inserts_list():
        all_weights[spec.min_kg] = spec
        all_weights[spec.max_kg] = spec

        if spec.min_kg <= weight_kg <= spec.max_kg:
            separator_weight_kg = dim[0] * dim[1] * spec.gsm / SEPARATOR_MULTIPLIER_FACTOR

            return Separator(
                thickness=spec.thickness,
                gsm=spec.gsm,
                weight_kg=round(separator_weight_kg, 2),
                cost_per_kg=spec.cost_per_kg,
                min_kg=spec.min_kg,
                max_kg=spec.max_kg
            )

    weight_sorted = sorted(all_weights.keys())
    for k in weight_sorted:
        if k >= weight_kg:
            spec = all_weights[k]
            separator_weight_kg = dim[0] * dim[1] * spec.gsm / SEPARATOR_MULTIPLIER_FACTOR

            return Separator(
                thickness=spec.thickness,
                gsm=spec.gsm,
                weight_kg=round(separator_weight_kg, 2),
                cost_per_kg=spec.cost_per_kg,
                min_kg=spec.min_kg,
                max_kg=spec.max_kg
            )

    return Separator(
        thickness=0,
        gsm=0,
        weight_kg=0.0,
        cost_per_kg=0.0,
        min_kg=0,
        max_kg=0
    )


def unused_space(cols, rows, insert, box_details):
    insert_dims = insert['outer_dims']
    internal_dims = box_details['Internal Dimensions']

    cols = int(cols)
    rows = int(rows)
    layers = int(box_details['Layers'])
    cell_dim = insert["cell_dims"]
    used_length = cols * (cell_dim[0] + insert["thickness"])
    used_width = rows * (cell_dim[1] + insert["thickness"])
    used_height = layers * (cell_dim[2] + insert["thickness"])


    unused_length = insert_dims[0] - insert["thickness"] - used_length
    unused_width = insert_dims[1] - insert["thickness"] - used_width
    if unused_length >= ADD_EXTRA_LAYER_MARGIN:
        unused_length -= insert["thickness"]
        used_length += insert["thickness"]
    if unused_width >= ADD_EXTRA_LAYER_MARGIN:
        unused_width-=insert["thickness"]
        used_width += insert["thickness"]
    unused_height = internal_dims[2] - used_height
    used_dim = used_length, used_width, used_height
    unused_dim = unused_length, unused_width, unused_height

    return unused_dim, used_dim



def make_serializable(obj):

    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj

    elif isinstance(obj, uuid.UUID):
        return str(obj)

    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()

    elif isinstance(obj, Decimal):
        return float(obj)

    elif isinstance(obj, dict):
        return {key: make_serializable(value) for key, value in obj.items()}

    elif isinstance(obj, list):
        return [make_serializable(item) for item in obj]

    elif isinstance(obj, tuple):
        return [make_serializable(item) for item in obj]

    elif isinstance(obj, set):
        return [make_serializable(item) for item in obj]

    elif hasattr(obj, "__dict__"):
        return make_serializable(vars(obj))

    elif hasattr(obj, "to_dict") and callable(getattr(obj, "to_dict")):
        return make_serializable(obj.to_dict())

    else:
        return str(obj)


def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')

        if not api_key:
            return jsonify({'error': 'API key is missing'}), 401

        if api_key != API_KEY:
            return jsonify({'error': 'Invalid API key'}), 403

        return f(*args, **kwargs)

    return decorated_function