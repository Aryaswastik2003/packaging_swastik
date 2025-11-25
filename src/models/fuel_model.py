import enum
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import csv
import os
from src.configs.config import BASE_DIR

"""============= csv data====================
name,unit,cost_per_unit,region
Diesel Standard,L,110,IN
Diesel Bio Blend B20,L,120,IN
Diesel Bio Blend B30,L,130,IN
Compressed Natural Gas (CNG),kg,80,IN
Liquefied Natural Gas (LNG),kg,95,IN
Electric Cell (EVs),kWh,12,IN
Hydrogen Fuel Cell (HFCVs),kg,500,IN
============================================"""



class FuelUnit(enum.Enum):
    Liter="L"
    KWh="KWh"
    Kg="kg"


@dataclass(frozen=True)
class Fuel:
    name: str
    unit: FuelUnit  # "L", "kWh", "kg", etc.
    cost_per_unit: Optional[float]=None  # ₹ per unit
    region: Optional[str]=None  # e.g., "All", "Urban", "Industrial"
    created_at: datetime=datetime.utcnow()
    updated_at: datetime=datetime.utcnow()
    status: str="active"
    deleted_at: Optional[datetime]=None


FUEL_CSV_PATH = os.path.join(BASE_DIR, "data", "fuel.csv")


def fuels_list() -> List[Fuel]:
    """
    Get fuels from database. If empty, read from CSV, insert into DB, and return Fuel objects.
    """
    from src.services.mongo import mongo_db

    try:
        # Try to get from database
        fuels_data = mongo_db.get_fuels()

        if fuels_data and len(fuels_data) > 0:
            return [Fuel(**f) for f in fuels_data]

        # If DB is empty, read from CSV
        fuels_from_csv = []
        try:
            with open(FUEL_CSV_PATH, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    fuels_from_csv.append(
                        Fuel(
                            name=row["name"],
                            unit=row["unit"],
                            cost_per_unit=float(row["cost_per_unit"]),
                            region=row["region"]
                        )
                    )
        except Exception as csv_e:
            print(f"Error reading fuels CSV: {csv_e}")
            return []

        # Insert into DB
        try:

            mongo_db.insert_fuels(fuels_from_csv)
        except Exception as db_e:
            print(f"Error inserting fuels into DB: {db_e}")

        return fuels_from_csv

    except Exception as e:
        print(f"Error loading fuels from DB: {e}")
        return []
