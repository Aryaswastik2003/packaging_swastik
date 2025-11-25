import logging
from flask import Blueprint, request, jsonify

from src.configs.config import ORIENTATIONS
from src.controllers.recommendation_controller import recommend_boxes
from src.models.separators import inserts_list
from src.services.mongo import mongo_db

logger = logging.getLogger(__name__)
insert_route = Blueprint('insert', __name__)


@insert_route.route('/inserts_list', methods=['GET'])
def get_insert_list():
    boxes = inserts_list()
    if len(boxes) == 0:
        return {"message": "No insert found", "status_code": 400}
    return jsonify({"inserts_list": boxes, "status_code": 200})


@insert_route.route('/insert_design', methods=['POST'])
def insert_design():
    job_id = None
    try:
        data = request.json
        print("Received data:", data)

        # Get job_id from request
        job_id = data.get("job_id")

        if not job_id:
            return jsonify({
                'success': False,
                'error': 'job_id is required in the request body'
            }), 400

        # Check if job exists in database
        try:
            existing_job = mongo_db.get_job(job_id)
            if not existing_job:
                return jsonify({
                    'success': False,
                    'error': f'Job with job_id {job_id} not found in database'
                }), 404

            logger.info(f"✅ Found existing job {job_id}")
        except Exception as db_error:
            logger.error(f"⚠️ Database error while fetching job: {str(db_error)}")
            return jsonify({
                'success': False,
                'error': 'Database error while fetching job'
            }), 500

        # Extract auto part details
        auto = data.get("autoPartDetails", {})
        is_custom = auto.get("isCustom", False)
        box = data.get("box", {})
        part_length = int(auto.get("length", {}).get("value", 0))
        part_width = int(auto.get("width", {}).get("value", 0))
        part_height = int(auto.get("height", {}).get("value", 0))
        part_weight = float(auto.get("weight", {}).get("value", 0))
        fragility = auto.get("fragility", None)

        # Handling details
        handling = data.get("handlingDetails", {})
        stacking_allowed = handling.get("stackInOuterBox", True)
        forklift_available = handling.get("forkliftUsed", False)
        orientation_restriction = handling.get("orientationRestriction", [])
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

        # Current packaging details
        current_packaging = data.get("currentPackagingDetails", {})
        current_box_type = current_packaging.get("boxType", None)
        current_parts_per_box = current_packaging.get("currentAutopartsPerBox", None)

        # External dimensions
        external_dims = current_packaging.get("externalDimensions", {})
        external_length = external_dims.get("length", {}).get("value", None)
        external_width = external_dims.get("width", {}).get("value", None)
        external_height = external_dims.get("height", {}).get("value", None)

        # Payload limit
        payload_limit = current_packaging.get("payloadLimit", {}).get("value", None)

        # Calculate annual parts
        annual_parts = current_parts_per_box * 12 if current_parts_per_box else 1000

        # Route info
        source = data.get("source", "")
        destination = data.get("destination", "")
        route_percentages = data.get("route_percentages", {})

        # Run Optimization
        part_dim = (part_length, part_width, part_height)
        result = recommend_boxes(
            part_dim, part_weight, stacking_allowed, fragility,
            forklift_available, forklift_capacity, forklift_dim,
            annual_parts, orientation_restriction, box=box
        )

        # # Calculate orientation details
        # orientation_details = {}
        # rec_result = result.get("data", {}).get("recommendedOuterBox", {})
        #
        # for orientation in ["Height Standing", "Width Standing", "Length Standing"]:
        #     if orientation in rec_result.get("insert_details", {}).get("standing_category", ""):
        #         orientation_details[orientation] = {
        #             "no_of_autoparts_in_outer_box": rec_result.get("total_parts_in_box", None),
        #             "no_of_autoparts_in_insert": rec_result.get("parts_per_full_layer", None),
        #             "no_of_inserts": rec_result.get("layers", None),
        #             "matrix": rec_result.get("insert_details", {}).get("matrix", None),
        #         }
        #     else:
        #         result_ = recommend_boxes(
        #             part_dim, part_weight, stacking_allowed, fragility,
        #             forklift_available, forklift_capacity, forklift_dim,
        #             annual_parts, orientation_restriction=[orientation], box=box
        #         )
        #         rec_result_ = result_.get("data", {}).get("recommendedOuterBox", {})
        #         orientation_details[orientation] = {
        #             "no_of_autoparts_in_outer_box": rec_result_.get("total_parts_in_box", None),
        #             "no_of_autoparts_in_insert": rec_result_.get("parts_per_full_layer", None),
        #             "no_of_inserts": rec_result_.get("layers", None),
        #             "matrix": rec_result_.get("insert_details", {}).get("matrix", None),
        #         }

        # result["data"]["insert_orientation_details"] = orientation_details

        if (not result) or len(result) == 0:
            error_response = {
                'success': False,
                'error': 'No suitable packaging found',
                'rejection_log': result.get('rejection_log', {}) if result else {}
            }

            # Update job with insert error
            try:
                mongo_db.update_job_with_insert_data(job_id, data, error_response)
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

            return jsonify(error_response)

        # Add job_id to response
        if isinstance(result, dict):
            result['job_id'] = job_id

        # Update job with insert design data
        try:
            result["status"] = "insert_design_complete"
            mongo_db.update_job_with_insert_data(job_id, data, result)
            logger.info(f"✅ Updated job {job_id} with insert design data")
        except Exception as db_error:
            logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return result

    except Exception as e:
        import traceback
        traceback.print_exc()

        error_response = {'success': False, "status": "fail", 'error': f'Server error: {str(e)}'}

        # Update job with error if job_id exists
        if job_id:
            try:
                mongo_db.update_job_with_insert_data(job_id, data, error_response)
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return jsonify(error_response), 500