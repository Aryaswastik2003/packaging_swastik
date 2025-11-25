"""
Run this script once to set up the admin account
"""
import os
from src.services.mongo import mongo_db
from src.services.auth import hash_password
from datetime import datetime


DATABASE_URL = os.getenv('DATABASE_URL',
                         'mongodb+srv://mukul:mukul%40123@cluster0.wdxy6.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0')

# Connect to database
mongo_db.connect(DATABASE_URL, "packaging_db")

# Create admin account
admin_doc = {
    "email": "mukul.verma@fitsol.green",
    "password_hash": hash_password("admin@123"),
    "roles": ["all"],
    "created_at": datetime.utcnow(),
    "updated_at": datetime.utcnow()
}

try:
    # Check if admin exists
    existing = mongo_db.get_db().admins.find_one({"email": "mukul.verma@fitsol.green"})

    if existing:
        print("✅ Admin already exists")
    else:
        mongo_db.get_db().admins.insert_one(admin_doc)
        print("✅ Admin account created successfully!")
        print(f"   Email: mukul.verma@fitsol.green")
        print(f"   Password: admin@123")
except Exception as e:
    print(f"❌ Error: {e}")
finally:
    mongo_db.close()