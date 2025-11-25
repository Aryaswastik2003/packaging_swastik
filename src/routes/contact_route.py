import logging
from flask import Blueprint, request, jsonify
from datetime import datetime

from src.services.mongo import mongo_db

logger = logging.getLogger(__name__)
contact_route = Blueprint('contact', __name__)


@contact_route.route('/contact_us', methods=['POST'])
def contact_us():
    try:
        data = request.json
        print("Received contact data:", data)

        # Validate required fields
        required_fields = ['name', 'email_id', 'phone_no', 'message']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400

        # Prepare contact document
        contact_doc = {
            'name': data.get('name'),
            'company_name': data.get('company_name', ''),
            'email_id': data.get('email_id'),
            'phone_no': data.get('phone_no'),
            'message': data.get('message'),
            'status': 'new',  # new, read, resolved
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

        # Save to database
        try:
            result = mongo_db.save_contact_request(contact_doc)
            if result:
                logger.info(f"✅ Contact request saved from {data.get('email_id')}")
                return jsonify({
                    'success': True,
                    'message': 'Thank you for contacting us! We will get back to you soon.'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'error': 'Failed to save contact request'
                }), 500

        except Exception as db_error:
            logger.error(f"⚠️ Database error: {str(db_error)}")
            return jsonify({
                'success': False,
                'error': 'Database error occurred'
            }), 500

    except Exception as e:
        import traceback
        traceback.print_exc()
        logger.error(f"❌ Error processing contact request: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500