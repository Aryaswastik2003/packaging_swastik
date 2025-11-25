import enum
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any
import csv
import os
import json
from src.configs.config import BASE_DIR
from src.models.fuel_model import Fuel, fuels_list
from src.services.mongo import mongo_db

"""============= CSV data for trucks ==================== 
name,category,fuel_type_name,weight_capacity_tonne,container_length,container_width,container_height,emission_factor,mileage_per_km
Tata Prima 4938.S,HCV,Diesel Standard,49.0,6.1,2.5,2.8,"{""ef_CO2"": 0.3}",3.5
Ashok Leyland 3118,MCV,Diesel Bio Blend B20,31.0,5.8,2.4,2.5,"{""ef_CO2"": 0.25}",4.2
Mahindra Bolero Pickup,LCV,Compressed Natural Gas (CNG),1.7,2.4,1.5,1.2,"{""ef_CO2"": 0.15}",8.5
Eicher Pro 6049,MCV,Electric Cell (EVs),30.0,5.5,2.3,2.4,"{""ef_CO2"": 0.0}",12.0
BharatBenz 1617R,MCV,Diesel Standard,16.0,4.9,2.1,2.2,"{""ef_CO2"": 0.28}",5.1
===================================================="""


class TruckCategory(enum.Enum):
    HCV = "HCV"  # Heavy Commercial Vehicle
    MCV = "MCV"  # Medium Commercial Vehicle
    LCV = "LCV"  # Light Commercial Vehicle


@dataclass(frozen=True)
class Truck:
    name: str
    category: TruckCategory
    fuel_type: Fuel
    weight_capacity_tonne: float
    container_length: float
    container_width: float
    container_height: float
    emission_factor: Dict[str, float]  # {"ef_CO2": .3}
    mileage_per_km: float
    created_at: datetime=datetime.utcnow()
    updated_at: datetime=datetime.utcnow()
    status: str="active"


# File paths
TRUCK_CSV_PATH = os.path.join(BASE_DIR, "data", "trucks.csv")



def trucks_list() -> List[Truck]:
    """
    Get trucks from database. If empty, read from CSV, insert into DB, and return Truck objects.
    """

    try:
        # Try to get from database
        trucks_data = mongo_db.get_trucks()

        if trucks_data and len(trucks_data) > 0:
            # Get fuels to map fuel names to Fuel objects
            fuels = {f.name: f for f in fuels_list()}

            trucks = []
            for truck_data in trucks_data:
                fuel_obj = fuels.get(truck_data["fuel_type_name"])
                if fuel_obj:
                    trucks.append(Truck(
                        name=truck_data["name"],
                        category=TruckCategory(truck_data["category"]),
                        fuel_type=fuel_obj,
                        weight_capacity_tonne=truck_data["weight_capacity_tonne"],
                        container_length=truck_data["container_length"],
                        container_width=truck_data["container_width"],
                        container_height=truck_data["container_height"],
                        emission_factor=truck_data["emission_factor"],
                        mileage_per_km=truck_data["mileage_per_km"]
                    ))
            return trucks

        # If DB is empty, read from CSV
        trucks_from_csv = []
        fuels = {f.name: f for f in fuels_list()}  # Get available fuels

        try:
            with open(TRUCK_CSV_PATH, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    # Find the fuel object by name
                    fuel_obj = fuels.get(row["fuel_type_name"])
                    if not fuel_obj:
                        print(f"Warning: Fuel '{row['fuel_type_name']}' not found for truck '{row['name']}'")
                        continue

                    # Parse emission factor JSON
                    try:
                        emission_factor = json.loads(row["emission_factor"])
                    except json.JSONDecodeError:
                        print(f"Warning: Invalid emission_factor JSON for truck '{row['name']}'")
                        emission_factor = {}

                    trucks_from_csv.append(
                        Truck(
                            name=row["name"],
                            category=TruckCategory(row["category"]),
                            fuel_type=fuel_obj,
                            weight_capacity_tonne=float(row["weight_capacity_tonne"]),
                            container_length=float(row["container_length"]),
                            container_width=float(row["container_width"]),
                            container_height=float(row["container_height"]),
                            emission_factor=emission_factor,
                            mileage_per_km=float(row["mileage_per_km"])
                        )
                    )
        except Exception as csv_e:
            print(f"Error reading trucks CSV: {csv_e}")
            return []

        # Insert into DB
        try:
            if trucks_from_csv and len(trucks_from_csv) > 0:
                # Convert back to dict for DB insertion
                trucks_dict = [
                    {
                        "name": t.name,
                        "category": t.category.value,
                        "fuel_type_name": t.fuel_type.name,
                        "weight_capacity_tonne": t.weight_capacity_tonne,
                        "container_length": t.container_length,
                        "container_width": t.container_width,
                        "container_height": t.container_height,
                        "emission_factor": t.emission_factor,
                        "mileage_per_km": t.mileage_per_km
                    }
                    for t in trucks_from_csv
                ]
                mongo_db.insert_trucks(trucks_dict)
        except Exception as db_e:
            print(f"Error inserting trucks into DB: {db_e}")

        return trucks_from_csv

    except Exception as e:
        print(f"Error loading trucks from DB: {e}")
        return []


# Helper function to get trucks by category
def get_trucks_by_category(category: TruckCategory) -> List[Truck]:
    """Get trucks filtered by category"""
    return [truck for truck in trucks_list() if truck.category == category]


# Helper function to get trucks by fuel type
def get_trucks_by_fuel_type(fuel_name: str) -> List[Truck]:
    """Get trucks filtered by fuel type name"""
    return [truck for truck in trucks_list() if truck.fuel_type.name == fuel_name]


# Additional utility functions
def get_truck_by_name(name: str) -> Optional[Truck]:
    """Get a specific truck by name"""
    trucks = trucks_list()
    for truck in trucks:
        if truck.name.lower() == name.lower():
            return truck
    return None


def get_trucks_by_weight_capacity(min_capacity: float = 0, max_capacity: float = float('inf')) -> List[Truck]:
    """Get trucks within a weight capacity range"""
    return [
        truck for truck in trucks_list()
        if min_capacity <= truck.weight_capacity_tonne <= max_capacity
    ]


def get_truck_summary() -> Dict[str, Any]:
    """Get summary statistics of all trucks"""
    trucks = trucks_list()
    if not trucks:
        return {"message": "No trucks available"}

    categories = {}
    fuel_types = {}
    total_trucks = len(trucks)

    for truck in trucks:
        # Count by category
        cat = truck.category.value
        categories[cat] = categories.get(cat, 0) + 1

        # Count by fuel type
        fuel = truck.fuel_type.name
        fuel_types[fuel] = fuel_types.get(fuel, 0) + 1

    return {
        "total_trucks": total_trucks,
        "by_category": categories,
        "by_fuel_type": fuel_types,
        "weight_range": {
            "min": min(t.weight_capacity_tonne for t in trucks),
            "max": max(t.weight_capacity_tonne for t in trucks)
        }
    }

def get_trucks_list_json(fields=()) -> List[Dict[str, Any]]:
    data = mongo_db.get_trucks()
    if not data:
        return []

    if fields:
        temp = []
        for truck in data:
            sub = {k: truck.get(k, None) for k in fields}
            temp.append(sub)
        return temp
    return data


@dataclass(frozen=True)
class TruckForVisualization:
    """
    Simplified truck model for 3D visualization compatibility.
    Adapts the main Truck model to match optimizer expectations.
    """
    name: str
    dims: tuple  # (length_mm, width_mm, height_mm)
    payload_kg: float
    truck_type: str  # Same as name for compatibility
    
    @classmethod
    def from_truck(cls, truck: Truck):
        """Convert main Truck model to visualization model"""
        return cls(
            name=truck.name,
            dims=(
                int(truck.container_length * 1000),  # meters to mm
                int(truck.container_width * 1000),   # meters to mm
                int(truck.container_height * 1000)   # meters to mm
            ),
            payload_kg=truck.weight_capacity_tonne * 1000,  # tonnes to kg
            truck_type=truck.name
        )


def truck_list_for_visualization() -> List[TruckForVisualization]:
    """
    Get trucks in format compatible with 3D visualization.
    Converts from main Truck model to simplified model.
    """
    main_trucks = trucks_list()
    return [TruckForVisualization.from_truck(t) for t in main_trucks]


def get_truck_for_visualization(name: str) -> Optional[TruckForVisualization]:
    """
    Get a specific truck by name for visualization.
    
    Args:
        name: Truck name (e.g., "Tata Prima 4938.S")
    
    Returns:
        TruckForVisualization object or None
    """
    truck = get_truck_by_name(name)
    if truck:
        return TruckForVisualization.from_truck(truck)
    return None


def get_truck_by_category_for_viz(category: TruckCategory) -> List[TruckForVisualization]:
    """Get visualization-ready trucks filtered by category"""
    trucks = get_trucks_by_category(category)
    return [TruckForVisualization.from_truck(t) for t in trucks]


# Alias for backward compatibility with visualization code
def truck_list():
    """Alias that returns visualization-compatible trucks"""
    return truck_list_for_visualization()