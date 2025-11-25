import csv
import os
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from src.configs.config import BASE_DIR
from src.models.fuel_model import Fuel, FuelUnit


@dataclass(frozen=True)
class TruckPrice:
    source: str
    destination: str
    size_in_feet: float
    weight_in_tonne: float
    price: float
    distance_km: float
    fuel_type: Fuel
    created_at: datetime=datetime.utcnow()
    updated_at: datetime=datetime.utcnow()
    status: str="active"


"""============= CSV data for truck prices ==================== 
source,destination,size_in_feet,weight_in_tonne,price,distance_km,fuel_type_name
NCR,Chennai,32,25,98000,2194,Diesel Standard
NCR,Chennai,22,15,78000,2194,Diesel Standard
===================================================="""

# File path
TRUCK_PRICE_CSV_PATH = os.path.join(BASE_DIR, "data", "truck_price.csv")


def truck_prices_list() -> List[TruckPrice]:
    """
    Get truck prices from database. If empty, read from CSV, insert into DB, and return TruckPrice objects.
    """
    from src.services.mongo import mongo_db
    from src.models.fuel_model import fuels_list

    try:
        # Try to get from database
        prices_data = mongo_db.get_truck_prices()

        if prices_data and len(prices_data) > 0:
            # Get fuels to map fuel names to Fuel objects
            fuels = {f.name: f for f in fuels_list()}

            truck_prices = []
            for price_data in prices_data:
                fuel_obj = fuels.get(price_data["fuel_type_name"])
                if fuel_obj:
                    truck_prices.append(TruckPrice(
                        source=price_data["source"],
                        destination=price_data["destination"],
                        size_in_feet=price_data["size_in_feet"],
                        weight_in_tonne=price_data["weight_in_tonne"],
                        price=price_data["price"],
                        distance_km=price_data["distance_km"],
                        fuel_type=fuel_obj
                    ))
            return truck_prices

        # If DB is empty, read from CSV
        prices_from_csv = []
        fuels = {f.name: f for f in fuels_list()}  # Get available fuels

        try:
            with open(TRUCK_PRICE_CSV_PATH, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    # Find the fuel object by name
                    fuel_obj = fuels.get(row["fuel_type_name"])
                    if not fuel_obj:
                        print(
                            f"Warning: Fuel '{row['fuel_type_name']}' not found for route '{row['source']}-{row['destination']}'")
                        continue

                    prices_from_csv.append(
                        TruckPrice(
                            source=row["source"],
                            destination=row["destination"],
                            size_in_feet=float(row["size_in_feet"]),
                            weight_in_tonne=float(row["weight_in_tonne"]),
                            price=float(row["price"]),
                            distance_km=float(row["distance_km"]),
                            fuel_type=fuel_obj
                        )
                    )
        except Exception as csv_e:
            print(f"Error reading truck prices CSV: {csv_e}")
            return []

        # Insert into DB
        try:
            if prices_from_csv and len(prices_from_csv) > 0:
                # Convert back to dict for DB insertion
                prices_dict = [
                    {
                        "source": tp.source,
                        "destination": tp.destination,
                        "size_in_feet": tp.size_in_feet,
                        "weight_in_tonne": tp.weight_in_tonne,
                        "price": tp.price,
                        "distance_km": tp.distance_km,
                        "fuel_type_name": tp.fuel_type.name
                    }
                    for tp in prices_from_csv
                ]
                mongo_db.insert_truck_prices(prices_dict)
        except Exception as db_e:
            print(f"Error inserting truck prices into DB: {db_e}")

        return prices_from_csv

    except Exception as e:
        print(f"Error loading truck prices from DB: {e}")
        return []


# Helper functions
def get_truck_prices_by_route(source: str, destination: str) -> List[TruckPrice]:
    """Get truck prices for a specific route"""
    return [
        tp for tp in truck_prices_list()
        if tp.source.upper() == source.upper() and tp.destination.upper() == destination.upper()
    ]


def get_truck_prices_by_source(source: str) -> List[TruckPrice]:
    """Get truck prices from a specific source city"""
    return [
        tp for tp in truck_prices_list()
        if tp.source.upper() == source.upper()
    ]


def get_truck_prices_by_destination(destination: str) -> List[TruckPrice]:
    """Get truck prices to a specific destination city"""
    return [
        tp for tp in truck_prices_list()
        if tp.destination.upper() == destination.upper()
    ]


def get_truck_prices_by_size(size_in_feet: float) -> List[TruckPrice]:
    """Get truck prices for a specific truck size"""
    return [
        tp for tp in truck_prices_list()
        if tp.size_in_feet == size_in_feet
    ]


def get_all_truck_prices() -> List[TruckPrice]:
    """Get all available truck prices"""
    return truck_prices_list()


def get_unique_routes() -> List[tuple]:
    """Get all unique routes (source, destination pairs)"""
    routes = set()
    for tp in truck_prices_list():
        routes.add((tp.source, tp.destination))
    return sorted(list(routes))


def get_unique_cities() -> List[str]:
    """Get all unique cities from truck prices"""
    cities = set()
    for tp in truck_prices_list():
        cities.add(tp.source)
        cities.add(tp.destination)
    return sorted(list(cities))