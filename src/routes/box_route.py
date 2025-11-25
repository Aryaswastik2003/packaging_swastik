import uuid
import logging
from flask import Blueprint, request, jsonify, url_for

from src.configs.config import ORIENTATIONS
from src.models.box import box_list
from src.controllers.recommendation_controller import recommend_boxes
from src.services.mongo import mongo_db
from src.services.rate_limiter import rate_limit

logger = logging.getLogger(__name__)
box_route = Blueprint('box', __name__)


@box_route.route('/boxes_list', methods=['GET'])
def get_box_list():
    boxes = box_list().copy()
    if len(boxes) == 0:
        return {"message": "No boxes found", "status_code": 400}
    return jsonify({"boxes_list": boxes, "status_code": 200})


@box_route.route('/recommend', methods=['POST'])
@rate_limit  # Add this decorator
def optimize():
    job_id = None
    try:
        job_id = str(uuid.uuid4())
        data = request.json
        print("Received data:", data)

        # Save job with payload to MongoDB
        try:
            mongo_db.save_job(job_id, "/recommend", data)
        except Exception as db_error:
            logger.error(f"⚠️ Failed to save job to DB: {str(db_error)}")
            # Continue processing even if DB save fails

        # Extract auto part details
        auto = data.get("autoPartDetails", {})
        part_length = int(auto.get("length", {}).get("value", 0))
        part_width = int(auto.get("width", {}).get("value", 0))
        part_height = int(auto.get("height", {}).get("value", 0))
        part_weight = float(auto.get("weight", {}).get("value", 0))
        fragility = auto.get("fragility", None)
        annual_parts = auto.get("annual_parts", 0)

        # Handling details
        handling = data.get("handlingDetails", {})
        stacking_allowed = handling.get("stackInOuterBox", True)
        forklift_available = handling.get("forkliftUsed", False)
        orientation_restriction = handling.get("orientationRestriction",
                                    ["Height Standing", "Width Standing", "Length Standing"])
        if not orientation_restriction:
            orientation_restriction = []
        if orientation_restriction in ORIENTATIONS:
            orientation_restriction = [orientation_restriction]

        forklift_constraints = handling.get("forkliftConstraints", {})
        forklift_capacity = (
            float(forklift_constraints.get("capacity", {}).get("value"))
            if forklift_available and forklift_constraints.get("capacity")
            else None
        )
        forklift_dim = None
        if forklift_available:
            forklift_dim = (
                int(forklift_constraints.get("maxLength", {}).get("value", 0)),
                int(forklift_constraints.get("maxWidth", {}).get("value", 0)),
                int(forklift_constraints.get("maxHeight", {}).get("value", 0)),
            )

        # Run Optimization
        part_dim = (part_length, part_width, part_height)
        result = recommend_boxes(
            part_dim, part_weight, stacking_allowed, fragility,
            forklift_available, forklift_capacity, forklift_dim,
            annual_parts, orientation_restriction
        )

        if (not result) or len(result) == 0:
            error_response = {
                'success': False,
                'error': 'No suitable packaging found',
                'rejection_log': result.get('rejection_log', {}) if result else {}
            }

            # Update job with error response
            try:
                mongo_db.update_job_response(job_id, error_response, status="failed")
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

            return jsonify(error_response)

        # Add job_id to response
        if isinstance(result, dict):
            result['job_id'] = job_id

        # Update job with successful response
        try:
            mongo_db.update_job_response(job_id, result, status="box_recommended")
        except Exception as db_error:
            logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return result

    except Exception as e:
        import traceback
        traceback.print_exc()

        error_response = {'success': False, 'error': f'Server error: {str(e)}'}

        # Update job with error if job_id exists
        if job_id:
            try:
                mongo_db.update_job_response(job_id, error_response, status="error")
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return jsonify(error_response), 500