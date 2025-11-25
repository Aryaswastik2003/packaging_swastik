import os
import logging
from uuid import UUID
from flask import Flask
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS
from src.configs.rate_limit import limiter
from src.routes.admin_route import admin_bp
from src.routes.email_route import email_route_bp
from src.routes.insert_route import insert_route
from src.routes.home_route import main_bp
from src.routes.location_route import location_route
from src.routes.optimizer_route import optimize_bp
from src.routes.box_route import box_route
from src.routes.otp_route import otp_route
from src.routes.trucks_route import trucks_route
from src.services.mongo import mongo_db
from src.routes.contact_route import contact_route
from src.routes.transport_route import transport_route
from src.routes.visualization_route import visualization_bp


import dotenv


dotenv.load_dotenv()


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'Fitsol-Secret-Key-Encryption'
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "https://www.fitsol.green"],
        "methods": ["POST"],
        "allow_headers": ["Content-Type", "X-API-Key"]
    },
    r"/*": {"origins": "*"}
})
app.config["PREFERRED_URL_SCHEME"] = "https"

limiter.init_app(app)



class CustomJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if hasattr(obj, "to_dict"):
            return obj.to_dict()
        if hasattr(obj, "__dict__"):
            return obj.__dict__
        if isinstance(obj, UUID):
            return str(obj)
        return super().default(obj)


app.json = CustomJSONProvider(app)

# Register blueprints
app.register_blueprint(main_bp)
app.register_blueprint(optimize_bp)
app.register_blueprint(box_route)
app.register_blueprint(insert_route)
app.register_blueprint(admin_bp)
app.register_blueprint(contact_route)
app.register_blueprint(email_route_bp)
app.register_blueprint(transport_route)
app.register_blueprint(location_route)
app.register_blueprint(trucks_route)
app.register_blueprint(otp_route)
app.register_blueprint(visualization_bp)


# Initialize MongoDB connection
@app.before_request
def initialize_db():
    """Initialize database connection on first request"""
    if not hasattr(app, 'db_initialized'):
        try:
            database_url = os.getenv('DATABASE_URL')
            if not database_url:
                logger.error("❌ DATABASE_URL not found in environment variables")
                return

            mongo_db.connect(database_url, "packaging_db")
            app.db_initialized = True
            logger.info("✅ Database initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {str(e)}")
            app.db_initialized = False


@app.teardown_appcontext
def close_db(error):
    """Close database connection on app teardown"""
    if error:
        logger.error(f"App context error: {error}")


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5002)
