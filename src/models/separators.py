from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass(frozen=True)
class Separator:
    thickness: int
    gsm: int
    min_kg: float
    max_kg: float
    cost_per_kg: float  # ₹ per kg
    weight_kg: Optional[float]=None


SEPARATORS = [
    Separator(5, 750, 25, 30, 130, None),     # Average of 110-150
    Separator(5, 900, 50, 150, 155, None),    # Average of 130-180
    Separator(5, 1000, 150, 200, 175, None),  # Average of 150-200
    Separator(6, 1200, 200, 250, 205, None),  # Average of 180-230
    Separator(6, 1400, 250, 300, 230, None),  # Average of 200-260
    Separator(6, 1500, 300, 400, 250, None),  # Average of 220-280
    Separator(6, 1600, 400, 5000, 270, None), # Average of 240-300
]


INSERTS_COSTS = {vars(x)["gsm"]: vars(x)["cost_per_kg"] for x in SEPARATORS}
# print(INSERT_COSTS)

def inserts_list():
    """Get separators from database, insert defaults if empty"""
    from src.services.mongo import mongo_db

    try:
        # Try to get from database
        seps_data = mongo_db.get_separators()

        # If no separators in DB, insert defaults
        if not seps_data or len(seps_data) == 0:
            mongo_db.insert_separators(SEPARATORS)
            seps_data = mongo_db.get_separators()

        # Convert dict to Separator objects
        if seps_data:
            return [Separator(**s) for s in seps_data]

        # Fallback to code defaults
        return SEPARATORS
    except Exception as e:
        print(f"Error loading separators from DB: {e}")
        return SEPARATORS