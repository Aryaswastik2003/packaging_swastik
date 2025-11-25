import base64
import os
from dataclasses import dataclass, asdict
from typing import Tuple, List, Dict, Any

from flask import url_for
from dataclasses import replace

from src.services.mongo import mongo_db
from src.configs.config import IMAGE_DIR, BOX_INSERT_MARGIN
from dataclasses import replace
import logging as logger

FLC_IMAGE = os.path.join("images", "box", "flc.jpg")
PLS_IMAGE = os.path.join("images", "box", "pls.jpg")
FOLDABLE_CRATE_IMAGE = os.path.join("images", "box", "foldable_crate.jpg")



BOX_HANDLING_COST = {
    "PP Box": 25,
    "Foldable Crate": 30,
    "FLC": 50,
    "PLS": 75,
}

FOLDABILITY_FACTOR = {
    "Foldable Crate": round(1/3, 2),  # plastic mid-range
    "FLC": round(1/3, 2),             # wood / composite
    "PLS": round(1/3, 2),              # steel/plastic hybrid
    "PP Box": round(1/3, 2)
}

def get_image(box_type: str):
    images  = {
        "PP Box": FOLDABLE_CRATE_IMAGE,
        "Foldable Crate": FOLDABLE_CRATE_IMAGE,
        "FLC": FLC_IMAGE,
        "PLS": PLS_IMAGE,
    }
    return images.get(box_type, FOLDABLE_CRATE_IMAGE)


def box_ef(box_type: str, empty_weight_kg: float) -> float:

    material_ef = {
        "Foldable Crate": 3.0,  # plastic mid-range
        "FLC": 0.6,             # wood / composite
        "PLS": 2.5,              # steel/plastic hybrid
        "PP Box": 3.0
    }

    key = box_type.strip().lower()
    ef_per_kg = material_ef.get(key, 2.0)  # default if unknown
    total_ef = empty_weight_kg * ef_per_kg
    return total_ef

def get_box(box_type: str):
    pass

def box_foldability(box_type: str, box_dim) -> tuple:

    return (box_dim[0], box_dim[1], box_dim[2]/FOLDABILITY_FACTOR[box_type]),



@dataclass(frozen=True)
class Box:
    box_type: str
    dims: Tuple[int, int, int]
    internal_dims: Tuple[int, int, int]
    capacity_kg: float
    empty_weight_kg: float = 0.0
    asset_cost: float = 0.0
    weight_limit_per_part_kg: float = 0.0
    required_forklift: str = "yes"    # 'yes' : - must have, 'optional':- may or may not be
    box_inner_volume: float = 0.0
    volume_limit_per_part: float = 0.0
    lid_cost: float = 0.0
    lid_dim: Tuple[int, int] = (0, 0)
    lid_weight: float = 0.0
    folding_dim: Tuple[int, int, int] = (0, 0, 0)
    box_handling_cost: float = 0.0
    co2_emissions_tCO2e: float = 0.0
    image: str = ""


def create_box_from_dict(x: Dict[str, Any]) -> Box:

    # Required fields
    box_type = x["box_type"]
    dims = tuple(x["dims"])
    internal_dims = tuple(x["internal_dims"])
    capacity_kg = x["capacity_kg"]
    empty_weight_kg = x.get("empty_weight_kg", 0.0)
    asset_cost = x.get("asset_cost", 0.0)

    # Optional / derived fields
    box_handling_cost = x.get("box_handling_cost", BOX_HANDLING_COST.get(box_type, 0.0))

    box_inner_volume = x.get(
        "box_inner_volume",
        (max(internal_dims[0] - BOX_INSERT_MARGIN, 0)) * (max(internal_dims[1] - BOX_INSERT_MARGIN, 0)) * (max(internal_dims[2], 0))
    )

    volume_limit_per_part = x.get("volume_limit_per_part", box_inner_volume / 2)
    lid_cost = x.get("lid_cost", 0.0)
    lid_dim = tuple(x.get("lid_dim", [dims[0], dims[1]]))
    lid_weight = x.get("lid_weight", 0.0)
    folding_dim = tuple(x.get("folding_dim", box_foldability(box_type, dims)))
    required_forklift = x.get("required_forklift", "optional")

    co2_emissions_tCO2e = x.get("co2_emissions_tCO2e", box_ef(box_type, empty_weight_kg))
    image = url_for('static', filename=x.get("image", get_image(box_type)), _external=True, _scheme='https')
    weight_limit_per_part_kg = x.get("weight_limit_per_part_kg", capacity_kg * .95)  #default 95%

    return Box(
        box_type=box_type,
        dims=dims,
        internal_dims=internal_dims,
        capacity_kg=capacity_kg,
        empty_weight_kg=empty_weight_kg,
        asset_cost=asset_cost,
        weight_limit_per_part_kg=weight_limit_per_part_kg,
        required_forklift=required_forklift,
        box_inner_volume=box_inner_volume,
        volume_limit_per_part=volume_limit_per_part,
        lid_cost=lid_cost,
        lid_dim=lid_dim,
        lid_weight=lid_weight,
        folding_dim=folding_dim,
        box_handling_cost=box_handling_cost,
        co2_emissions_tCO2e=co2_emissions_tCO2e,
        image=image
    )



BOXES: List[Box] = [

    # Foldable Crate
    Box("Foldable Crate", (400, 300, 120), (366, 267, 112), 15, 1.177, 341, 7.5, 'optional',
        10944864, 5211840, 149, (400, 300), 0.0, (400, 300, 47), 30, 5.2, FOLDABLE_CRATE_IMAGE),

    Box("Foldable Crate", (400, 300, 235), (366, 267, 227), 15, 1.8, 463, 7.5, 'optional',
        22182894, 10563282.86, 149, (400, 300), 0.0, (400, 300, 60), 30, 6.8, FOLDABLE_CRATE_IMAGE),

    Box("Foldable Crate", (600, 400, 120), (564, 366, 112), 15, 1.902, 483, 7.5, 'optional',
        23119488, 11009280, 193, (600, 400), 0.0, (600, 400, 47), 30, 7.1, FOLDABLE_CRATE_IMAGE),

    Box("Foldable Crate", (600, 400, 180), (564, 366, 172), 15, 2.304, 551, 7.5, 'optional',
        35504928, 16907108.57, 193, (600, 400), 0.0, (600, 400, 47), 30, 8.4, FOLDABLE_CRATE_IMAGE),

    Box("Foldable Crate", (600, 400, 235), (564, 366, 227), 15, 2.79, 637, 7.5, 'optional',
        46858248, 22313451.43, 193, (600, 400), 0.0, (600, 400, 74), 30, 9.3, FOLDABLE_CRATE_IMAGE),

    Box("Foldable Crate", (600, 400, 348), (564, 366, 340), 15, 3.57, 783, 7.5, 'optional',
        70184160, 33421028.57, 193, (600, 400), 0.0, (600, 400, 74), 30, 11.2, FOLDABLE_CRATE_IMAGE),

    # FLC
    Box("FLC", (1200, 1000, 595), (1120, 920, 406), 1000, 48.13, 17000, 500, 'yes',
        418342400, 102034731.7, 513, (1200, 1000), 5.13, (1200, 1000, 405), 50, 95.0, FLC_IMAGE),

    Box("FLC", (1200, 1000, 795), (1120, 920, 580), 1000, 58.84, 18500, 500, 'yes',
        597632000, 145763902.4, 513, (1200, 1000), 5.13, (1200, 1000, 405), 50, 110.5, FLC_IMAGE),

    Box("FLC", (1200, 1000, 975), (1120, 920, 760), 1000, 68.63, 19000, 500, 'yes',
        783104000, 191000975.6, 513, (1200, 1000), 5.13, (1200, 1000, 405), 50, 125.8, FLC_IMAGE),

    Box("FLC", (1200, 1000, 1200), (1120, 920, 985), 1000, 78.83, 21000, 500, 'yes',
        1014944000, 247547317.1, 513, (1200, 1000), 5.13, (1200, 1000, 405), 50, 143.2, FLC_IMAGE),

    # PLS
    Box("PLS", (1200, 800, 450), (1160, 760, 240), 500, 30.0, 9500, 250, 'yes',
        211584000, 51605853, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 48.5, PLS_IMAGE),

    Box("PLS", (1200, 800, 650), (1160, 760, 440), 500, 30.0, 9500, 250, 'yes',
        304128000, 74157888, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 55.0, PLS_IMAGE),

    Box("PLS", (1200, 800, 800), (1160, 760, 590), 500, 30.0, 9500, 250, 'yes',
        371200000, 90560000, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 61.3, PLS_IMAGE),

    Box("PLS", (1200, 800, 1000), (1160, 760, 790), 500, 30.0, 9500, 250, 'yes',
        464000000, 113664000, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 68.7, PLS_IMAGE),

    Box("PLS", (1200, 800, 1100), (1160, 760, 890), 500, 30.0, 9500, 250, 'yes',
        510400000, 125632000, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 73.0, PLS_IMAGE),

    Box("PLS", (1200, 800, 1200), (1160, 760, 990), 500, 30.0, 9500, 250, 'yes',
        556800000, 137600000, 0.0, (1200, 800), 0.0, (1200, 1000, 250), 75, 78.4, PLS_IMAGE),

    Box("PLS", (1200, 1000, 450), (1120, 920, 240), 500, 39.0, 10000, 250, 'yes',
        247296000, 60316097, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 52.6, PLS_IMAGE),

    Box("PLS", (1200, 1000, 650), (1120, 920, 440), 500, 39.0, 10000, 250, 'yes',
        356480000, 86900000, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 59.2, PLS_IMAGE),

    Box("PLS", (1200, 1000, 800), (1120, 920, 590), 500, 39.0, 10000, 250, 'yes',
        438400000, 106240000, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 64.5, PLS_IMAGE),

    Box("PLS", (1200, 1000, 1000), (1120, 920, 790), 500, 39.0, 10000, 250, 'yes',
        548800000, 133440000, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 71.8, PLS_IMAGE),

    Box("PLS", (1200, 1000, 1100), (1120, 920, 890), 500, 39.0, 10000, 250, 'yes',
        604800000, 147200000, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 76.4, PLS_IMAGE),

    Box("PLS", (1200, 1000, 1200), (1120, 920, 990), 500, 39.0, 10000, 250, 'yes',
        660800000, 160000000, 0.0, (1200, 1000), 0.0, (1200, 1000, 250), 75, 81.6, PLS_IMAGE),
]

BOXES = [replace(box, co2_emissions_tCO2e=box_ef(box.box_type, box.empty_weight_kg))
         for box in BOXES]

def get_internal_dims(box: Box) -> Tuple[int, int, int]:
    return box.internal_dims


def box_list():
    """Get boxes from database, insert defaults if empty"""
    from src.services.mongo import mongo_db

    try:
        # Try to get from database
        boxes_data = mongo_db.get_boxes()

        # Check if we need to reset: no boxes OR corrupted data
        needs_reset = False

        if not boxes_data or len(boxes_data) == 0:
            needs_reset = True
            logger.info("No boxes found in database")
        else:
            # Check for corrupt data: dims should be a list of 3 integers
            for box in boxes_data:
                if not isinstance(box.get('dims'), list) or len(box.get('dims', [])) != 3:
                    needs_reset = True
                    logger.warning(f"Corrupt box data detected: {box.get('box_type')} - dims: {box.get('dims')}")
                    break

            # Also check if we have the expected number of boxes
            if len(boxes_data) < len(BOXES):
                needs_reset = True
                logger.warning(f"Expected {len(BOXES)} boxes but found {len(boxes_data)}")

        if needs_reset:
            logger.info("Resetting boxes collection and inserting defaults")
            mongo_db.completely_reset_boxes()  # This creates the index properly
            mongo_db.insert_boxes(BOXES)
            boxes_data = mongo_db.get_boxes()

        # Convert dict to Box objects
        if boxes_data:
            boxes = [create_box_from_dict(b) for b in boxes_data]
            boxes = [replace(box, image=get_image(box.box_type)) for box in boxes]
            boxes = [replace(box, image=url_for('static', filename=box.image, _external=True, _scheme='https'))
                     for box in boxes]
            return boxes

        # Fallback to code defaults
        boxes = [replace(box, image=url_for('static', filename=box.image, _external=True, _scheme='https'))
                 for box in BOXES]
        return boxes
    except Exception as e:
        logger.error(f"Error loading boxes from DB: {e}")
        boxes = [replace(box, image=url_for('static', filename=box.image, _external=True, _scheme='https'))
                 for box in BOXES]
        return boxes