import csv
import os
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from src.configs.config import BASE_DIR


@dataclass(frozen=True)
class Location:
    country: str
    location: str
    created_at: datetime=datetime.utcnow()
    updated_at: datetime=datetime.utcnow()
    status: str="active"


"""============= CSV data for locations ==================== 
country,location
India,NCR
India,Delhi
India,Gurgaon

"""
# File path
LOCATION_CSV_PATH = os.path.join(BASE_DIR, "data", "location.csv")


def locations_list() -> List[Location]:
    """
    Get locations from database. If empty, read from CSV, insert into DB, and return Location objects.
    """
    from src.services.mongo import mongo_db

    try:
        # Try to get from database
        locations_data = mongo_db.get_locations()

        if locations_data and len(locations_data) > 0:
            return [Location(**loc) for loc in locations_data]

        # If DB is empty, read from CSV
        locations_from_csv = []
        try:
            with open(LOCATION_CSV_PATH, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    locations_from_csv.append(
                        Location(
                            country=row["country"],
                            location=row["location"]
                        )
                    )
        except Exception as csv_e:
            print(f"Error reading locations CSV: {csv_e}")
            return []

        # Insert into DB
        try:
            if locations_from_csv and len(locations_from_csv) > 0:
                # Convert back to dict for DB insertion
                locations_dict = [
                    {
                        "country": loc.country,
                        "location": loc.location
                    }
                    for loc in locations_from_csv
                ]
                mongo_db.insert_locations(locations_dict)
        except Exception as db_e:
            print(f"Error inserting locations into DB: {db_e}")

        return locations_from_csv

    except Exception as e:
        print(f"Error loading locations from DB: {e}")
        return []


# Helper functions
def get_locations_by_country(country: str) -> List[Location]:
    """Get locations filtered by country"""
    return [
        loc for loc in locations_list()
        if loc.country.upper() == country.upper()
    ]


def get_location_by_name(location_name: str, country: Optional[str] = None) -> Optional[Location]:
    """Get a specific location by name, optionally filtered by country"""
    locations = locations_list()
    for loc in locations:
        if loc.location.upper() == location_name.upper():
            if country is None or loc.country.upper() == country.upper():
                return loc
    return None


def get_all_locations() -> List[Location]:
    """Get all available locations"""
    return locations_list()


def get_unique_countries() -> List[str]:
    """Get all unique countries from locations"""
    countries = set()
    for loc in locations_list():
        countries.add(loc.country)
    return sorted(list(countries))


def get_location_names_by_country(country: str) -> List[str]:
    """Get just the location names for a specific country"""
    return [
        loc.location for loc in locations_list()
        if loc.country.upper() == country.upper()
    ]


def get_all_location_names() -> List[str]:
    """Get all location names across all countries"""
    return [loc.location for loc in locations_list()]


def search_locations(search_term: str, country: Optional[str] = None) -> List[Location]:
    """Search locations by partial name match"""
    search_term = search_term.upper()
    locations = locations_list()

    if country:
        locations = [loc for loc in locations if loc.country.upper() == country.upper()]

    return [
        loc for loc in locations
        if search_term in loc.location.upper()
    ]


def is_valid_location(location_name: str, country: Optional[str] = None) -> bool:
    """Check if a location exists in the database"""
    return get_location_by_name(location_name, country) is not None


def add_location(country: str, location: str) -> bool:
    """Add a new location to the database (runtime addition)"""
    from src.services.mongo import mongo_db

    try:
        # Check if location already exists
        if is_valid_location(location, country):
            print(f"Location '{location}' in '{country}' already exists")
            return False

        # Add to database
        new_location = {"country": country, "location": location}
        mongo_db.db.locations.insert_one(new_location)
        print(f"Successfully added location '{location}' in '{country}'")
        return True

    except Exception as e:
        print(f"Error adding location: {e}")
        return False