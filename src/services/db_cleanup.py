from src.services.mongo import mongo_db

DATABASE_URL="mongodb+srv://mukul:mukul%40123@cluster0.wdxy6.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

# Connect

mongo_db.connect(DATABASE_URL, "packaging_db")

# Completely wipe boxes
mongo_db._db.boxes.drop()
print("✅ Dropped boxes collection")

# Close
mongo_db.close()