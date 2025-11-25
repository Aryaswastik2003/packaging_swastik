import os
import logging

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATIC_DIR = os.path.join(BASE_DIR, 'src', 'static')
IMAGE_DIR = os.path.join(STATIC_DIR, 'src', 'images')
logging.info(BASE_DIR)


# Constants
ERGONOMIC_LIFT_KG = 25.0
SIDE_CLEARANCE = 2.5
TOP_CLEARANCE = 5
BOTTOM_CLEARANCE = 0
PARTITION_THICKNESS = 5
PP_DENSITY_G_CM3 = 0.9
PP_DENSITY_G_MM3 = 0.0009


PORT=6002



CO2_FACTORS = {"Highway": 0.08, "Semi-Urban": 0.12, "Village": 0.15}

LOCATIONS = ["Chennai", "Bangalore", "Delhi", "Pune", "Hyderabad", "Mumbai", "Kolkata"]

ROUTE_DISTANCES = {
    ("Chennai", "Bangalore"): 346,
    ("Chennai", "Delhi"): 2165,
    ("Chennai", "Pune"): 1100,
    ("Chennai", "Hyderabad"): 626,
    ("Chennai", "Mumbai"): 1338,
    ("Chennai", "Kolkata"): 1670,
    ("Bangalore", "Chennai"): 346,
    ("Bangalore", "Delhi"): 2072,
    ("Bangalore", "Pune"): 835,
    ("Bangalore", "Hyderabad"): 569,
    ("Bangalore", "Mumbai"): 982,
    ("Bangalore", "Kolkata"): 1871,
}

FUEL_COST_PER_KM = {
    "9T Truck": {"Highway": 8.5, "Semi-Urban": 12.0, "Village": 15.5},
    "16T Truck": {"Highway": 12.0, "Semi-Urban": 16.5, "Village": 21.0},
    "22T Truck": {"Highway": 15.5, "Semi-Urban": 21.0, "Village": 27.0},
}



CUSHION_FACTORS = {
    "Polypropylene": 0.90,
    "Honeycomb Layer Pad": 0.85,
    "Thermo-vac Polypropylene Tray": 0.80,
    "Woven Polypropylene Pouch": 0.75
}


BOX_INSERT_MARGIN = 10
LZ_JOINT_MARGIN = 80
ADD_EXTRA_LAYER_MARGIN = 20
SEPARATOR_MULTIPLIER_FACTOR = 1e9
FALLBACK_BOX_HANDLING_COST = 40
FALLBACK_INSERT_COST_PER_KG = 175
DEFAULT_BOX_WEIGHT_PERCENTAGE_FOR_SEPARATOR_SELECTION = .80
ALLOW_PARTIAL_LAYER = False

USER_DAILY_LIMIT = 50
GLOBAL_DAILY_LIMIT = 5000


# Insert Material Specifications
INSERT_THICKNESS_STANDARD = 5.0  # mm
INSERT_THICKNESS_HEAVY = 6.0     # mm
HEAVY_LOAD_THRESHOLD = 20        # kg

# GSM Ranges based on total load (kg)
GSM_LOAD_RANGES = [
    (30, 750),    # Up to 30kg
    (150, 900),   # Up to 150kg
    (200, 1000),  # Up to 200kg
    (250, 1200),  # Up to 250kg
    (300, 1400),  # Up to 300kg
    (400, 1500),  # Up to 400kg
    (float('inf'), 1600)  # Above 400kg
]

WEIGHT_THICKNESS_RANGES = [
    (0, 30, 5),      # 25-30 KG
    (31, 150, 5),    # 50-150 KG
    (151, 200, 5),   # 150-200 KG
    (201, 250, 6),   # 200-250 KG
    (251, 300, 6),   # 250-300 KG
    (301, 400, 6),   # 300-400 KG
    (401, 500, 6),   # 400-500 KG
    (501, 100000, 6)
]
# Material Types Configuration
MATERIAL_TYPES = {
    "HIGH_FRAGILITY_LARGE": {
        "type": "Thermo-vac Polypropylene Tray",
        "gsm_or_thickness": "{thickness}mm Polypropylene sheet",
        "note": "Form-fit tray for fragile parts (thickness: {thickness}mm)",
        "weight_calculation": "volume"  # Use volume-based calculation
    },
    "HIGH_FRAGILITY_SMALL": {
        "type": "Woven Polypropylene Pouch",
        "gsm_or_thickness": "{thickness}mm equivalent thickness",
        "note": "Soft pouch for small/fragile parts (thickness: {thickness}mm)",
        "weight_calculation": "area"  # Use area-based calculation
    },
    "STANDARD": {
        "type": "Polypropylene",
        "gsm_or_thickness": "{thickness}mm corrugated Polypropylene",
        "note": "Grid partition (thickness: {thickness}mm, load factor: {load_factor:.1f})",
        "weight_calculation": "volume"
    }
}

# Fragility thresholds
HIGH_FRAGILITY_AREA_THRESHOLD = 0.02  # m²
HIGH_FRAGILITY_SIZE_FACTOR_THRESHOLD = 0.6

# Area-based weight calculation factor
AREA_WEIGHT_FACTOR = 10.0  # Divider for thickness to weight conversion


ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx', 'txt', 'xlsx', 'html'}
TEMP_DIR = '/tmp'
API_KEY = os.getenv('SOURCE_AUTH_API_KEY')

ORIENTATIONS= ["Height Standing", "Width Standing", "Length Standing"]

