import logging

import certifi
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from datetime import datetime
from typing import Optional, Dict, Any

from src.utils.utils import make_serializable

logger = logging.getLogger(__name__)


class MongoDB:
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDB, cls).__new__(cls)
        return cls._instance

    def connect(self, uri: str, db_name: str = "packaging_db"):
        """Initialize MongoDB connection with pooling"""
        try:
            if self._client is None:
                self._client = MongoClient(
                    uri,
                    maxPoolSize=50,
                    minPoolSize=10,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=10000,
                    socketTimeoutMS=10000,
                    tlsCAFile=certifi.where(),  # Use certifi for SSL certificates
                    tls=True
                )

                # Test connection
                self._client.admin.command('ping')
                logger.info("✅ MongoDB connected successfully")

                # Set database
                self._db = self._client[db_name]

                # Create collections if they don't exist
                self._ensure_collections()

            return self._db

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ MongoDB connection failed: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"❌ Unexpected error during MongoDB setup: {str(e)}")
            raise

    def _ensure_collections(self):
        """Create required collections if they don't exist"""
        try:
            existing_collections = self._db.list_collection_names()

            if "jobs" not in existing_collections:
                self._db.create_collection("jobs")
                logger.info("📦 Created 'jobs' collection")

            if "boxes" not in existing_collections:
                self._db.create_collection("boxes")
                logger.info("📦 Created 'boxes' collection")

            if "separators" not in existing_collections:
                self._db.create_collection("separators")
                logger.info("📦 Created 'separators' collection")

            if "rate_limits_config" not in existing_collections:
                self._db.create_collection("rate_limits_config")
                logger.info("📦 Created 'rate_limits_config' collection")

            if "admins" not in existing_collections:
                self._db.create_collection("admins")
                logger.info("📦 Created 'admins' collection")
                self._create_default_admin()

            if "contact_requests" not in existing_collections:
                self._db.create_collection("contact_requests")
                logger.info("📦 Created 'contact_requests' collection")

            # Add new collections for transport models
            if "fuels" not in existing_collections:
                self._db.create_collection("fuels")
                logger.info("📦 Created 'fuels' collection")

            if "locations" not in existing_collections:
                self._db.create_collection("locations")
                logger.info("📦 Created 'locations' collection")

            if "trucks" not in existing_collections:
                self._db.create_collection("trucks")
                logger.info("📦 Created 'trucks' collection")

            if "truck_prices" not in existing_collections:
                self._db.create_collection("truck_prices")
                logger.info("📦 Created 'truck_prices' collection")

            # Create indexes for new collections
            self._db.fuels.create_index([("name", 1), ("status", 1)], unique=True)
            self._db.locations.create_index([("country", 1), ("location", 1), ("status", 1)], unique=True)
            self._db.trucks.create_index([
                ("name", 1),
                ("container_length", 1),
                ("container_width", 1),
                ("container_height", 1),
                ("fuel_type_name", 1),
                ("status", 1)
            ], unique=True)
            self._db.truck_prices.create_index([
                ("source", 1),
                ("destination", 1),
                ("size_in_feet", 1),
                ("status", 1)
            ], unique=True)
            self._db.jobs.create_index("job_id", unique=True)
            self._db.jobs.create_index("created_at")
            self._db.jobs.create_index("user_email")
            self._db.admins.create_index("email", unique=True)
            self._db.contact_requests.create_index("email_id")
            self._db.contact_requests.create_index("created_at")
            self._db.contact_requests.create_index("status")

            # DON'T create boxes index here - it's handled by completely_reset_boxes()
            # self._db.boxes.create_index([("box_type", 1), ("dims", 1)], unique=True)

            self._db.separators.create_index("gsm", unique=True)
            logger.info("🔑 Indexes created")

        except Exception as e:
            logger.error(f"⚠️ Error ensuring collections: {str(e)}")

    def completely_reset_boxes(self):
        """Completely reset boxes collection - drops collection AND all indexes"""
        try:
            # First, try to drop all indexes on boxes collection
            try:
                self._db.boxes.drop_indexes()
                logger.info("🗑️ Dropped all box indexes")
            except Exception as e:
                logger.warning(f"Could not drop indexes: {e}")

            # Drop the entire collection
            self._db.boxes.drop()
            logger.info("🗑️ Dropped boxes collection completely")

            # Small delay to ensure MongoDB processes the drop
            import time
            time.sleep(0.5)

            # Recreate collection
            self._db.create_collection("boxes")
            logger.info("📦 Created fresh boxes collection")

            # Create index on a COMPUTED UNIQUE KEY instead of the array
            self._db.boxes.create_index("box_key", unique=True)
            logger.info("✅ Created box index: box_key")

            return True
        except Exception as e:
            logger.error(f"❌ Error completely resetting boxes collection: {str(e)}")
            return False

    def _create_default_admin(self):
        """Create default admin if not exists"""
        try:
            from src.services.auth import hash_password
            from datetime import datetime

            existing_admin = self._db.admins.find_one({"email": "mukul.verma@fitsol.green"})
            if not existing_admin:
                admin_doc = {
                    "email": "mukul.verma@fitsol.green",
                    "password_hash": hash_password("mukul@123"),
                    "roles": ["all"],
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                self._db.admins.insert_one(admin_doc)
                logger.info("👤 Created default admin account")
        except Exception as e:
            logger.error(f"⚠️ Error creating default admin: {str(e)}")

    def get_db(self):
        """Get database instance"""
        if self._db is None:
            raise RuntimeError("Database not initialized. Call connect() first.")
        return self._db

    def close(self):
        """Close MongoDB connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("🔌 MongoDB connection closed")


    # Box methods
    def get_boxes(self):
        """Get all boxes from database"""
        try:
            boxes = list(self._db.boxes.find({}, {"_id": 0}))
            return boxes
        except Exception as e:
            logger.error(f"❌ Error fetching boxes: {str(e)}")
            return []

    def reset_boxes_collection(self):
        """Drop and recreate boxes collection with proper index"""
        try:
            # Drop the entire collection
            self._db.boxes.drop()
            logger.info("🗑️ Dropped boxes collection")

            # Recreate collection
            self._db.create_collection("boxes")
            logger.info("📦 Created fresh boxes collection")

            # Create the index properly
            self._db.boxes.create_index([("box_type", 1), ("dims", 1)], unique=True)
            logger.info("✅ Created box index")

            return True
        except Exception as e:
            logger.error(f"❌ Error resetting boxes collection: {str(e)}")
            return False

    def insert_boxes(self, boxes_list):
        """Insert default boxes into database"""
        try:
            # First verify the collection is clean
            existing_count = self._db.boxes.count_documents({})
            if existing_count > 0:
                logger.warning(f"Found {existing_count} existing boxes - collection should be empty!")
                return False

            boxes_data = []
            for box in boxes_list:
                box_dict = vars(box).copy()

                # Convert tuples to lists for MongoDB compatibility
                box_dict['dims'] = list(box_dict['dims'])
                box_dict['internal_dims'] = list(box_dict['internal_dims'])
                box_dict['lid_dim'] = list(box_dict['lid_dim'])
                box_dict['folding_dim'] = list(box_dict['folding_dim'])

                # Add a unique key field (string representation of box_type + dims)
                box_dict[
                    'box_key'] = f"{box_dict['box_type']}_{box_dict['dims'][0]}x{box_dict['dims'][1]}x{box_dict['dims'][2]}"

                boxes_data.append(box_dict)

            # Use insert_many for atomic insertion
            result = self._db.boxes.insert_many(boxes_data, ordered=False)
            logger.info(f"✅ Inserted {len(result.inserted_ids)} boxes")
            return True

        except Exception as e:
            logger.error(f"❌ Error inserting boxes: {str(e)}")
            return False

    # Separator methods
    def get_separators(self):
        """Get all separators from database"""
        try:
            separators = list(self._db.separators.find({}, {"_id": 0}))
            return separators
        except Exception as e:
            logger.error(f"❌ Error fetching separators: {str(e)}")
            return []

    def insert_separators(self, separators_list):
        """Insert default separators into database"""
        try:
            separators_data = []
            for sep in separators_list:
                sep_dict = vars(sep)
                separators_data.append(sep_dict)

            for sep_data in separators_data:
                self._db.separators.update_one(
                    {"gsm": sep_data["gsm"]},
                    {"$set": sep_data},
                    upsert=True
                )

            logger.info(f"✅ Inserted/Updated {len(separators_data)} separators")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting separators: {str(e)}")
            return False

    # Rate limits config methods
    def get_rate_limits_config(self):
        """Get rate limits configuration from database"""
        try:
            config = self._db.rate_limits_config.find_one({}, {"_id": 0})
            return config
        except Exception as e:
            logger.error(f"❌ Error fetching rate limits config: {str(e)}")
            return None

    def insert_rate_limits_config(self, user_limit, global_limit):
        """Insert default rate limits configuration"""
        try:
            config = {
                "user_daily_limit": user_limit,
                "global_daily_limit": global_limit
            }
            self._db.rate_limits_config.update_one(
                {},
                {"$set": config},
                upsert=True
            )
            logger.info(f"✅ Inserted/Updated rate limits config")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting rate limits config: {str(e)}")
            return False

    def get_admin(self, email: str):
        """Get admin by email"""
        try:
            admin = self._db.admins.find_one({"email": email}, {"_id": 0})
            return admin
        except Exception as e:
            logger.error(f"❌ Error fetching admin {email}: {str(e)}")
            return None

    # Contact request methods
    def save_contact_request(self, contact_doc: Dict[Any, Any]) -> bool:
        """Save a new contact request"""
        try:
            self._db.contact_requests.insert_one(contact_doc)
            logger.info(f"💾 Contact request saved from {contact_doc.get('email_id')}")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving contact request: {str(e)}")
            return False

    def get_contact_requests(self, skip: int = 0, limit: int = 10, status: str = None):
        """Get contact requests with pagination"""
        try:
            query = {}
            if status:
                query['status'] = status

            total = self._db.contact_requests.count_documents(query)
            contacts = list(
                self._db.contact_requests
                .find(query, {"_id": 0})
                .sort("created_at", -1)
                .skip(skip)
                .limit(limit)
            )
            return {"contacts": contacts, "total": total}
        except Exception as e:
            logger.error(f"❌ Error fetching contact requests: {str(e)}")
            return {"contacts": [], "total": 0}

    def update_contact_status(self, email_id: str, created_at: datetime, status: str) -> bool:
        """Update contact request status"""
        try:
            result = self._db.contact_requests.update_one(
                {"email_id": email_id, "created_at": created_at},
                {"$set": {"status": status, "updated_at": datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"❌ Error updating contact status: {str(e)}")
            return False

    def delete_contact_request(self, email_id: str, created_at: datetime) -> bool:
        """Delete a contact request"""
        try:
            result = self._db.contact_requests.delete_one(
                {"email_id": email_id, "created_at": created_at}
            )
            return result.deleted_count > 0
        except Exception as e:
            logger.info(f"Error deleting contact request: {email_id}, {str(e)}")
            return False


    def insert_fuels(self, fuels_list):
        """Insert fuels into database"""
        try:
            fuels_data = []
            for fuel in fuels_list:
                fuel_dict = {
                    "name": fuel.name,
                    "unit": fuel.unit,
                    "cost_per_unit": fuel.cost_per_unit,
                    "region": fuel.region,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                    "status": "active",
                }
                fuels_data.append(fuel_dict)

            for fuel_data in fuels_data:
                self._db.fuels.update_one(
                    {"name": fuel_data["name"]},
                    {"$set": fuel_data},
                    upsert=True
                )

            logger.info(f"✅ Inserted/Updated {len(fuels_data)} fuels")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting fuels: {str(e)}")
            return False

    def insert_locations(self, locations_list):
        """Insert locations into database"""
        try:
            for location_data in locations_list:
                location_data['created_at'] = datetime.utcnow()
                location_data['updated_at'] = datetime.utcnow()
                location_data['status'] = "active"
                self._db.locations.update_one(
                    {"country": location_data["country"], "location": location_data["location"]},
                    {"$set": location_data},
                    upsert=True
                )

            logger.info(f"✅ Inserted/Updated {len(locations_list)} locations")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting locations: {str(e)}")
            return False

    def insert_trucks(self, trucks_list):
        """Insert trucks into database"""
        try:
            for truck_data in trucks_list:
                truck_data['status'] = 'active'
                truck_data['created_at'] = datetime.utcnow()
                truck_data['updated_at'] = datetime.utcnow()
                self._db.trucks.update_one(
                    {"name": truck_data["name"]},
                    {"$set": truck_data},
                    upsert=True
                )

            logger.info(f"✅ Inserted/Updated {len(trucks_list)} trucks")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting trucks: {str(e)}")
            return False

    def insert_truck_prices(self, prices_list):
        """Insert truck prices into database"""
        try:
            for price_data in prices_list:
                # Create unique key for upsert
                key = {
                    "source": price_data["source"],
                    "destination": price_data["destination"],
                    "size_in_feet": price_data["size_in_feet"],
                }
                price_data["created_at"]= datetime.utcnow()
                price_data["updated_at"]= datetime.utcnow()
                price_data["price_history"]: {}
                price_data["status"]= "active"
                self._db.truck_prices.update_one(
                    key,
                    {"$set": price_data},
                    upsert=True
                )

            logger.info(f"✅ Inserted/Updated {len(prices_list)} truck prices")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting truck prices: {str(e)}")
            return False

    def update_truck_price(self, price_key, price_data):
        """Update truck price in database"""
        try:
            # Parse price key to get source, destination, size
            parts = price_key.split('_')
            source = parts[0]
            destination = parts[1]
            size = float(parts[2])

            result = self._db.truck_prices.update_one(
                {"source": source, "destination": destination, "size_in_feet": size},
                {"$set": price_data}
            )
            if result.modified_count > 0:
                logger.info(f"✅ Updated truck price: {price_key}")
                return True
            else:
                logger.warning(f"⚠️ Truck price not found: {price_key}")
                return False
        except Exception as e:
            logger.error(f"❌ Error updating truck price: {str(e)}")
            return False

    def delete_truck_price(self, price_key):
        """Delete truck price from database"""
        try:
            # Parse price key to get source, destination, size
            parts = price_key.split('_')
            source = parts[0]
            destination = parts[1]
            size = float(parts[2])

            result = self._db.truck_prices.delete_one({
                "source": source,
                "destination": destination,
                "size_in_feet": size
            })
            if result.deleted_count > 0:
                logger.info(f"✅ Deleted truck price: {price_key}")
                return True
            else:
                logger.warning(f"⚠️ Truck price not found: {price_key}")
                return False
        except Exception as e:
            logger.error(f"❌ Error deleting truck price: {str(e)}")
            return False

    # ===================== LOCATION METHODS WITH CASCADE =====================
    def update_location(self, old_country, old_location, new_data):
        """Update location in database with CASCADE UPDATE"""
        try:
            old_location_name = old_location
            new_location_name = new_data.get('location', old_location)
            new_country = new_data.get('country', old_country)

            # Update the location record
            result = self._db.locations.update_one(
                {"country": old_country, "location": old_location_name},
                {"$set": new_data}
            )

            if result.modified_count > 0:
                # CASCADE UPDATE: Update all truck prices that reference this location
                if old_location_name != new_location_name:
                    # Update source references
                    source_update = self._db.truck_prices.update_many(
                        {"source": old_location_name},
                        {"$set": {"source": new_location_name}}
                    )
                    logger.info(
                        f"🔄 Updated {source_update.modified_count} truck prices with source {old_location_name}")

                    # Update destination references
                    dest_update = self._db.truck_prices.update_many(
                        {"destination": old_location_name},
                        {"$set": {"destination": new_location_name}}
                    )
                    logger.info(
                        f"🔄 Updated {dest_update.modified_count} truck prices with destination {old_location_name}")

                logger.info(f"✅ Updated location: {old_location_name}")
                return True
            else:
                logger.warning(f"⚠️ Location not found: {old_location_name}")
                return False
        except Exception as e:
            logger.error(f"❌ Error updating location: {str(e)}")
            return False

    # ===================== TRUCK METHODS (No cascades needed) =====================
    def update_truck(self, truck_name, truck_data):
        """Update truck in database"""
        try:
            old_name = truck_name
            new_name = truck_data.get('name', truck_name)

            result = self._db.trucks.update_one(
                {"name": old_name},
                {"$set": truck_data}
            )

            if result.modified_count > 0:
                # Note: Trucks aren't referenced by other entities in current schema
                # If they were, you'd add cascade logic here
                logger.info(f"✅ Updated truck: {old_name}")
                return True
            else:
                logger.warning(f"⚠️ Truck not found: {old_name}")
                return False
        except Exception as e:
            logger.error(f"❌ Error updating truck: {str(e)}")
            return False

    def delete_truck(self, truck_name):
        """Delete truck from database"""
        try:
            # Note: If trucks were referenced by other entities,
            # you'd add SET NULL cascade logic here
            result = self._db.trucks.delete_one({"name": truck_name})
            if result.deleted_count > 0:
                logger.info(f"✅ Deleted truck: {truck_name}")
                return True
            else:
                logger.warning(f"⚠️ Truck not found: {truck_name}")
                return False
        except Exception as e:
            logger.error(f"❌ Error deleting truck: {str(e)}")
            return False

    def cleanup_orphaned_records(self):
        """Remove records with None foreign keys (optional cleanup utility)"""
        try:
            # Remove truck prices without valid source or destination
            invalid_prices = self._db.truck_prices.delete_many({
                "$or": [
                    {"source": None}, {"source": {"$exists": False}},
                    {"destination": None}, {"destination": {"$exists": False}}
                ]
            })

            logger.info(f"🧹 Cleaned up {invalid_prices.deleted_count} invalid truck prices")
            return invalid_prices.deleted_count
        except Exception as e:
            logger.error(f"❌ Error cleaning orphaned records: {str(e)}")
            return 0

    def update_truck_by_composite_key(self, truck_name, length, width, height, truck_data):
        """Update truck using composite key (name + dimensions)"""
        try:
            result = self._db.trucks.update_one(
                {
                    "name": truck_name,
                    "container_length": length,
                    "container_width": width,
                    "container_height": height
                },
                {"$set": truck_data}
            )

            if result.modified_count > 0:
                logger.info(f"✅ Updated truck: {truck_name} ({length}x{width}x{height})")
                return True
            else:
                logger.warning(f"⚠️ Truck not found: {truck_name} ({length}x{width}x{height})")
                return False
        except Exception as e:
            logger.error(f"❌ Error updating truck: {str(e)}")
            return False

    def delete_truck_by_composite_key(self, truck_name, length, width, height):
        """Delete truck using composite key (name + dimensions)"""
        try:
            result = self._db.trucks.delete_one({
                "name": truck_name,
                "container_length": length,
                "container_width": width,
                "container_height": height
            })

            if result.deleted_count > 0:
                logger.info(f"✅ Deleted truck: {truck_name} ({length}x{width}x{height})")
                return True
            else:
                logger.warning(f"⚠️ Truck not found: {truck_name} ({length}x{width}x{height})")
                return False
        except Exception as e:
            logger.error(f"❌ Error deleting truck: {str(e)}")
            return False

    def update_fuel(self, fuel_name, fuel_data, status="active"):
        """Update fuel in database with CASCADE UPDATE"""
        try:
            # Always ensure status is active for updated records
            fuel_data['status'] = fuel_data.get("status", status)

            # Check if fuel name is being changed
            old_name = fuel_name
            new_name = fuel_data.get('name', fuel_name)

            # Update the fuel record
            result = self._db.fuels.update_one(
                {"name": old_name},
                {"$set": fuel_data}
            )

            if result.modified_count > 0:
                # CASCADE UPDATE: Update all active references if name changed

                # Update trucks that reference this fuel
                truck_update = self._db.trucks.update_many(
                    {"fuel_type_name": old_name},
                    {"$set": {"fuel_type_name": new_name, "status": status}}
                )
                logger.info(f"🔄 Updated {truck_update.modified_count} trucks referencing fuel {old_name}")

                # Update truck prices that reference this fuel
                price_update = self._db.truck_prices.update_many(
                    {"fuel_type_name": old_name},
                    {"$set": {"fuel_type_name": new_name, "status": status}}
                )
                logger.info(f"🔄 Updated {price_update.modified_count} truck prices referencing fuel {old_name}")

                logger.info(f"✅ Updated fuel: {old_name}")
                return True
            else:
                logger.warning(f"⚠️ Active fuel not found: {old_name}")
                return False
        except Exception as e:
            logger.error(f"❌ Error updating fuel: {str(e)}")
            return False

    def delete_fuel(self, fuel_name):
        """Soft delete fuel and set dependent records to inactive"""
        try:
            # First check if active fuel exists
            fuel = self._db.fuels.delete_one({"name": fuel_name})
            if not fuel:
                logger.warning(f"⚠️ Active fuel not found: {fuel_name}")
                return False

            # CASCADE SET INACTIVE: Set status to inactive in dependent records
            truck_update = self._db.trucks.update_many(
                {"fuel_type_name": fuel_name, "status": "active"},
                {"$set": {"status": "inactive"}}
            )
            logger.info(f"🔄 Set {truck_update.modified_count} trucks to inactive")

            price_update = self._db.truck_prices.update_many(
                {"fuel_type_name": fuel_name, "status": "active"},
                {"$set": {"status": "inactive"}}
            )
            logger.info(f"🔄 Set {price_update.modified_count} truck prices to inactive")


            if fuel.deleted_count > 0:
                logger.info(f"✅ deleted fuel: {fuel_name}")
                return True
            else:
                logger.warning(f"⚠️ Failed to delete fuel: {fuel_name}")
                return False
        except Exception as e:
            logger.error(f"❌ Error deleting fuel: {str(e)}")
            return False

    def delete_location(self, country, location):
        """Soft delete location and set dependent records to inactive"""
        try:
            # First check if active location exists
            loc = self._db.locations.find_one({"country": country, "location": location, "status": "active"})
            if not loc:
                logger.warning(f"⚠️ Active location not found: {location}")
                return False

            # CASCADE SET INACTIVE: Set dependent truck prices to inactive
            source_update = self._db.truck_prices.update_many(
                {"source": location, "status": "active"},
                {"$set": {"status": "inactive"}}
            )
            logger.info(f"🔄 Set {source_update.modified_count} truck prices to inactive (source)")

            dest_update = self._db.truck_prices.update_many(
                {"destination": location, "status": "active"},
                {"$set": {"status": "inactive"}}
            )
            logger.info(f"🔄 Set {dest_update.modified_count} truck prices to inactive (destination)")

            # Soft delete the location
            result = self._db.locations.update_one(
                {"country": country, "location": location, "status": "active"},
                {"$set": {"status": "inactive", "deleted_at": datetime.utcnow()}}
            )
            if result.modified_count > 0:
                logger.info(f"✅ Soft deleted location: {location}")
                return True
            else:
                logger.warning(f"⚠️ Failed to soft delete location: {location}")
                return False
        except Exception as e:
            logger.error(f"❌ Error deleting location: {str(e)}")
            return False

    def get_fuels(self):
        """Get all fuels from database (both active and inactive)"""
        try:
            # Remove status filter to show all fuels
            fuels = list(self._db.fuels.find({}, {"_id": 0}).sort("name", 1))
            return fuels
        except Exception as e:
            logger.error(f"❌ Error fetching fuels: {str(e)}")
            return []

    def get_locations(self):
        """Get all active locations from database"""
        try:
            locations = list(self._db.locations.find({"status": "active"}, {"_id": 0}))
            return locations
        except Exception as e:
            logger.error(f"❌ Error fetching locations: {str(e)}")
            return []

    def get_trucks(self):
        """Get all active trucks from database"""
        try:
            trucks = list(self._db.trucks.find({"status": "active"}, {"_id": 0}))
            return trucks
        except Exception as e:
            logger.error(f"❌ Error fetching trucks: {str(e)}")
            return []

    def get_truck_prices(self):
        """Get all active truck prices from database"""
        try:
            prices = list(self._db.truck_prices.find({"status": "active"}, {"_id": 0}))
            return prices
        except Exception as e:
            logger.error(f"❌ Error fetching truck prices: {str(e)}")
            return []

    # ===================== INSERT METHODS (SET STATUS ACTIVE) =====================
    def insert_fuel(self, fuel_data):
        """Insert single fuel into database with active status"""
        try:
            fuel_data['created_at'] = datetime.utcnow()
            fuel_data['updated_at'] = datetime.utcnow()
            fuel_data['status'] = 'active'
            self._db.fuels.insert_one(fuel_data)
            logger.info(f"✅ Inserted fuel: {fuel_data['name']}")
            try:
                truck_update = self._db.trucks.update_many(
                    {"fuel_type_name": fuel_data['name']},
                    {"$set": {"status": "active"}}
                )
                logger.info(f"🔄 Updated {truck_update.modified_count} trucks referencing fuel {fuel_data['name']}")

                # Update truck prices that reference this fuel
                price_update = self._db.truck_prices.update_many(
                    {"fuel_type_name": fuel_data['name']},
                    {"$set": {"status": "active"}}
                )
                logger.info(f"🔄 Updated {price_update.modified_count} truck prices referencing fuel ")
            except Exception as e:
                logger.error(e)
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting fuel: {str(e)}")
            return False

    def insert_location(self, location_data):
        """Insert single location into database with active status"""
        try:
            location_data['created_at'] = datetime.utcnow()
            location_data['updated_at'] = datetime.utcnow()
            location_data['status'] = 'active'
            self._db.locations.insert_one(location_data)
            logger.info(f"✅ Inserted location: {location_data['location']}")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting location: {str(e)}")
            return False

    def insert_truck(self, truck_data):
        """Insert single truck into database with active status"""
        try:
            truck_data['created_at'] = datetime.utcnow()
            truck_data['updated_at'] = datetime.utcnow()
            truck_data['status'] = 'active'
            self._db.trucks.insert_one(truck_data)
            logger.info(f"✅ Inserted truck: {truck_data['name']}")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting truck: {str(e)}")
            return False

    def insert_truck_price(self, price_data):
        """Insert single truck price into database with active status"""
        try:
            price_data['created_at'] = datetime.utcnow()
            price_data['updated_at'] = datetime.utcnow()
            price_data["price_history"] = {str(datetime.utcnow().date()): price_data["price"]}
            price_data['status'] = 'active'
            self._db.truck_prices.insert_one(price_data)
            logger.info(f"✅ Inserted truck price: {price_data['source']} -> {price_data['destination']}")
            return True
        except Exception as e:
            logger.error(f"❌ Error inserting truck price: {str(e)}")
            return False

    # ===================== ORPHANED RECORDS (INACTIVE STATUS) =====================
    def get_orphaned_records(self):
        """Find records with inactive status or missing references"""
        try:
            orphaned = {
                "trucks_with_inactive_fuel": list(self._db.trucks.find(
                    {
                        "status": "active",
                        "$or": [
                            {"fuel_type_name": {"$in": self._get_inactive_fuel_names()}},
                            {"fuel_type_name": None},
                            {"fuel_type_name": {"$exists": False}},
                            {"fuel_type_name": ""}
                        ]
                    },
                    {
                        "_id": 0,
                        "name": 1,
                        "category": 1,
                        "weight_capacity_tonne": 1,
                        "container_length": 1,
                        "container_width": 1,
                        "container_height": 1,
                        "fuel_type_name": 1,
                        "status": 1
                    }
                )),
                "prices_with_inactive_fuel": list(self._db.truck_prices.find(
                    {
                        "status": "active",
                        "$or": [
                            {"fuel_type_name": {"$in": self._get_inactive_fuel_names()}},
                            {"fuel_type_name": None},
                            {"fuel_type_name": {"$exists": False}},
                            {"fuel_type_name": ""}
                        ]
                    },
                    {
                        "_id": 0,
                        "source": 1,
                        "destination": 1,
                        "size_in_feet": 1,
                        "weight_in_tonne": 1,
                        "price": 1,
                        "fuel_type_name": 1,
                        "status": 1
                    }
                )),
                "prices_with_inactive_locations": list(self._db.truck_prices.find(
                    {
                        "status": "active",
                        "$or": [
                            {"source": {"$in": self._get_inactive_location_names()}},
                            {"destination": {"$in": self._get_inactive_location_names()}},
                            {"source": None}, {"source": {"$exists": False}}, {"source": ""},
                            {"destination": None}, {"destination": {"$exists": False}}, {"destination": ""}
                        ]
                    },
                    {
                        "_id": 0,
                        "source": 1,
                        "destination": 1,
                        "size_in_feet": 1,
                        "price": 1,
                        "weight_in_tonne": 1,
                        "status": 1
                    }
                ))
            }

            return orphaned
        except Exception as e:
            logger.error(f"❌ Error finding orphaned records: {str(e)}")
            return {
                "trucks_with_inactive_fuel": [],
                "prices_with_inactive_fuel": [],
                "prices_with_inactive_locations": []
            }

    def _get_inactive_fuel_names(self):
        """Get list of inactive fuel names"""
        try:
            inactive_fuels = self._db.fuels.find({"status": "inactive"}, {"name": 1})
            return [fuel["name"] for fuel in inactive_fuels]
        except:
            return []

    def _get_inactive_location_names(self):
        """Get list of inactive location names"""
        try:
            inactive_locations = self._db.locations.find({"status": "inactive"}, {"location": 1})
            return [loc["location"] for loc in inactive_locations]
        except:
            return []

    # ===================== DEPENDENCY CHECKING WITH STATUS =====================
    def check_fuel_dependencies(self, fuel_name):
        """Check what active records depend on a fuel"""
        try:
            truck_count = self._db.trucks.count_documents({"fuel_type_name": fuel_name, "status": "active"})
            price_count = self._db.truck_prices.count_documents({"fuel_type_name": fuel_name, "status": "active"})

            return {
                "trucks": truck_count,
                "truck_prices": price_count,
                "total": truck_count + price_count
            }
        except Exception as e:
            logger.error(f"❌ Error checking fuel dependencies: {str(e)}")
            return {"trucks": 0, "truck_prices": 0, "total": 0}

    def check_location_dependencies(self, location_name):
        """Check what active records depend on a location"""
        try:
            source_count = self._db.truck_prices.count_documents({"source": location_name, "status": "active"})
            dest_count = self._db.truck_prices.count_documents({"destination": location_name, "status": "active"})

            return {
                "as_source": source_count,
                "as_destination": dest_count,
                "total": source_count + dest_count
            }
        except Exception as e:
            logger.error(f"❌ Error checking location dependencies: {str(e)}")
            return {"as_source": 0, "as_destination": 0, "total": 0}

    def reactivate_all_inactive_records(self):
        """Reactivate all inactive records"""
        try:
            total_reactivated = 0

            # Reactivate fuels
            fuel_result = self._db.fuels.update_many(
                {"status": "inactive"},
                {"$set": {"status": "active", "reactivated_at": datetime.utcnow()}}
            )
            total_reactivated += fuel_result.modified_count

            # Reactivate locations
            location_result = self._db.locations.update_many(
                {"status": "inactive"},
                {"$set": {"status": "active", "reactivated_at": datetime.utcnow()}}
            )
            total_reactivated += location_result.modified_count

            # Reactivate trucks
            truck_result = self._db.trucks.update_many(
                {"status": "inactive"},
                {"$set": {"status": "active", "reactivated_at": datetime.utcnow()}}
            )
            total_reactivated += truck_result.modified_count

            # Reactivate truck prices
            price_result = self._db.truck_prices.update_many(
                {"status": "inactive"},
                {"$set": {"status": "active", "reactivated_at": datetime.utcnow()}}
            )
            total_reactivated += price_result.modified_count

            logger.info(f"✅ Reactivated {total_reactivated} records")
            return total_reactivated

        except Exception as e:
            logger.error(f"❌ Error reactivating records: {str(e)}")
            return 0

    def permanently_delete_inactive_records(self):
        """Permanently delete all inactive records"""
        try:
            total_deleted = 0

            # Delete inactive fuels
            fuel_result = self._db.fuels.delete_many({"status": "inactive"})
            total_deleted += fuel_result.deleted_count

            # Delete inactive locations
            location_result = self._db.locations.delete_many({"status": "inactive"})
            total_deleted += location_result.deleted_count

            # Delete inactive trucks
            truck_result = self._db.trucks.delete_many({"status": "inactive"})
            total_deleted += truck_result.deleted_count

            # Delete inactive truck prices
            price_result = self._db.truck_prices.delete_many({"status": "inactive"})
            total_deleted += price_result.deleted_count

            logger.info(f"🗑️ Permanently deleted {total_deleted} inactive records")
            return total_deleted

        except Exception as e:
            logger.error(f"❌ Error deleting inactive records: {str(e)}")
            return 0

    def migrate_add_status_fields(self):
        """One-time migration to add status fields to existing records"""
        try:
            # Add status='active' to all existing fuels without status field
            fuel_result = self._db.fuels.update_many(
                {"status": {"$exists": False}},
                {"$set": {"status": "active", "created_at": datetime.utcnow()}}
            )
            logger.info(f"🔄 Added status to {fuel_result.modified_count} fuels")

            # Add status='active' to all existing locations without status field
            location_result = self._db.locations.update_many(
                {"status": {"$exists": False}},
                {"$set": {"status": "active", "created_at": datetime.utcnow()}}
            )
            logger.info(f"🔄 Added status to {location_result.modified_count} locations")

            # Add status='active' to all existing trucks without status field
            truck_result = self._db.trucks.update_many(
                {"status": {"$exists": False}},
                {"$set": {"status": "active", "created_at": datetime.utcnow()}}
            )
            logger.info(f"🔄 Added status to {truck_result.modified_count} trucks")

            # Add status='active' to all existing truck prices without status field
            price_result = self._db.truck_prices.update_many(
                {"status": {"$exists": False}},
                {"$set": {"status": "active", "created_at": datetime.utcnow()}}
            )
            logger.info(f"🔄 Added status to {price_result.modified_count} truck prices")

            total_migrated = (fuel_result.modified_count + location_result.modified_count +
                              truck_result.modified_count + price_result.modified_count)

            logger.info(f"✅ Migration completed: {total_migrated} records updated")
            return total_migrated

        except Exception as e:
            logger.error(f"❌ Error during migration: {str(e)}")
            return 0

            # Add this method to your mongo.py file

    def update_truck_by_full_composite_key(self, truck_name, length, width, height, fuel_type, truck_data):
        """Update truck using full composite key (name + dimensions + fuel_type) with status support"""
        try:
            # Handle NULL fuel type from composite key
            query_fuel = fuel_type if fuel_type != 'NULL' else None

            # Ensure updated truck remains active
            truck_data['status'] = 'active'
            truck_data['updated_at'] = datetime.utcnow()

            # Build query for composite key lookup
            query = {
                "name": truck_name,
                "container_length": length,
                "container_width": width,
                "container_height": height,
                "status": "active"  # Only update active trucks
            }

            # Handle fuel type query (can be None, empty string, or actual fuel name)
            if query_fuel is None:
                query["$or"] = [
                    {"fuel_type_name": None},
                    {"fuel_type_name": {"$exists": False}},
                    {"fuel_type_name": ""}
                ]
            else:
                query["fuel_type_name"] = query_fuel

            result = self._db.trucks.update_one(query, {"$set": truck_data})

            if result.modified_count > 0:
                logger.info(f"✅ Updated truck: {truck_name} ({length}x{width}x{height}) fuel:{fuel_type}")
                return True
            else:
                logger.warning(
                    f"⚠️ Active truck not found: {truck_name} ({length}x{width}x{height}) fuel:{fuel_type}")
                return False

        except Exception as e:
            logger.error(f"❌ Error updating truck by composite key: {str(e)}")
            return False

    def delete_truck_by_full_composite_key(self, truck_name, length, width, height, fuel_type):
        """Soft delete truck using full composite key (name + dimensions + fuel_type)"""
        try:
            # Handle NULL fuel type from composite key
            query_fuel = fuel_type if fuel_type != 'NULL' else None

            # Build query for composite key lookup
            query = {
                "name": truck_name,
                "container_length": length,
                "container_width": width,
                "container_height": height,
                "status": "active"  # Only delete active trucks
            }

            # Handle fuel type query
            if query_fuel is None:
                query["$or"] = [
                    {"fuel_type_name": None},
                    {"fuel_type_name": {"$exists": False}},
                    {"fuel_type_name": ""}
                ]
            else:
                query["fuel_type_name"] = query_fuel

            # Soft delete (set status to inactive)
            result = self._db.trucks.update_one(
                query,
                {"$set": {"status": "inactive", "deleted_at": datetime.utcnow()}}
            )

            if result.modified_count > 0:
                logger.info(f"✅ Soft deleted truck: {truck_name} ({length}x{width}x{height}) fuel:{fuel_type}")
                return True
            else:
                logger.warning(
                    f"⚠️ Active truck not found: {truck_name} ({length}x{width}x{height}) fuel:{fuel_type}")
                return False

        except Exception as e:
            logger.error(f"❌ Error deleting truck by composite key: {str(e)}")
            return False

    # Add these methods to your existing MongoDB service class (mongo_db)

    def update_job_with_truck_data(self, job_id: str, request_payload: dict, truck_response: dict):
        """
        Update existing job with truck optimization data

        Args:
            job_id: Job identifier
            request_payload: Original request data for truck optimization
            truck_response: Response from truck optimization
        """
        try:
            update_data = {
                "$set": {
                    "truck_optimization": {
                        "request": request_payload,
                        "response": make_serializable(truck_response),
                        "optimized_at": datetime.utcnow()
                    },
                    "updated_at": datetime.utcnow()
                }
            }

            # Update status if provided in response
            if "status" in truck_response:
                update_data["$set"]["status"] = truck_response["status"]

            result = self._db.jobs.update_one(
                {"job_id": job_id},
                update_data
            )

            if result.matched_count == 0:
                logger.warning(f"Job {job_id} not found for truck optimization update")
                return False

            logger.info(f"✅ Successfully updated job {job_id} with truck optimization data")
            return True

        except Exception as e:
            logger.error(f"❌ Error updating job with truck data: {str(e)}")
            raise

    def get_job(self, job_id: str) -> dict:
        """
        Retrieve a job by job_id

        Args:
            job_id: Job identifier

        Returns:
            Job document or None if not found
        """
        try:
            job = self._db.jobs.find_one({"job_id": job_id})
            return job
        except Exception as e:
            logger.error(f"❌ Error fetching job {job_id}: {str(e)}")
            raise

    def update_job_response(self, job_id: str, response_data: dict, status: str = "completed"):
        """
        Update job with response data and status

        Args:
            job_id: Job identifier
            response_data: Response data to store
            status: Job status (box_recommended, completed, failed, etc.)
        """
        try:
            result = self._db.jobs.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "response": response_data,
                        "status": status,
                        "updated_at": datetime.utcnow()
                    }
                }
            )

            if result.matched_count == 0:
                logger.warning(f"Job {job_id} not found for response update")
                return False

            return True

        except Exception as e:
            logger.error(f"❌ Error updating job response: {str(e)}")
            raise

    def update_job_with_insert_data(self, job_id: str, request_payload: dict, insert_response: dict):
        """
        Update existing job with insert design data

        Args:
            job_id: Job identifier
            request_payload: Original request data for insert design
            insert_response: Response from insert design
        """
        try:
            update_data = {
                "$set": {
                    "insert_design": {
                        "request": request_payload,
                        "response": make_serializable(insert_response),
                        "designed_at": datetime.utcnow()
                    },
                    "updated_at": datetime.utcnow()
                }
            }

            # Update status if provided in response
            if "status" in insert_response:
                update_data["$set"]["status"] = insert_response["status"]

            result = self._db.jobs.update_one(
                {"job_id": job_id},
                update_data
            )

            if result.matched_count == 0:
                logger.warning(f"Job {job_id} not found for insert design update")
                return False

            logger.info(f"✅ Successfully updated job {job_id} with insert design data")
            return True

        except Exception as e:
            logger.error(f"❌ Error updating job with insert data: {str(e)}")
            raise

    def save_job(self, job_id: str, endpoint: str, request_payload: dict):
        """
        Create a new job entry

        Args:
            job_id: Unique job identifier
            endpoint: API endpoint called
            request_payload: Request data
        """
        try:
            job_data = {
                "job_id": job_id,
                "endpoint": endpoint,
                "request": request_payload,
                "status": "initiated",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }

            self._db.jobs.insert_one(job_data)
            logger.info(f"✅ Created new job {job_id}")
            return True

        except Exception as e:
            logger.error(f"❌ Error saving job: {str(e)}")
            raise



                # Singleton instance
mongo_db = MongoDB()