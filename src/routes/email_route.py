import os
import logging
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from src.configs.config import TEMP_DIR
from src.configs.rate_limit import limiter
from src.services.email_service import send_report_email
from src.services.mongo import mongo_db
from src.utils.utils import require_api_key

logger = logging.getLogger(__name__)
email_route_bp = Blueprint('email', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'csv', 'json', 'html'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@email_route_bp.route('/send-report', methods=['POST'])
@require_api_key
@limiter.limit("25 per hour")  # Only 10 emails per hour per IP
def send_report():
    """
    Send packaging optimization report via email

    Required:
    - job_id: str (form data)
    - file: PDF/CSV/JSON/HTML attachment (file upload)

    The recipient email is fetched from job's user_email field in database.
    """
    try:
        # Validate job_id
        if 'job_id' not in request.form:
            return jsonify({
                'success': False,
                'error': 'job_id is required in form data'
            }), 400

        # Validate file
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'Report file is required'
            }), 400

        job_id = request.form['job_id']
        file = request.files['file']

        # Check if file selected
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400

        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'Invalid file type. Allowed: PDF, CSV, JSON, HTML'
            }), 400

        # Fetch job from database
        logger.info(f"📋 Fetching job: {job_id}")
        job = mongo_db.get_job(job_id)

        if not job:
            return jsonify({
                'success': False,
                'error': f'Job not found: {job_id}'
            }), 404

        # Get recipient email from job
        recipient_email = job.get('user_email')

        if not recipient_email:
            return jsonify({
                'success': False,
                'error': 'No user_email found in job. Cannot send email.'
            }), 400

        logger.info(f"📧 Recipient: {recipient_email}")

        # Save file temporarily
        filename = secure_filename(file.filename)
        temp_dir = TEMP_DIR
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, filename)
        file.save(temp_path)

        logger.info(f"💾 File saved temporarily: {temp_path}")

        # Send email
        result = send_report_email(
            job=job,
            recipient_email=recipient_email,
            attachment_path=temp_path,
            attachment_filename=filename
        )

        # Clean up temp file
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                logger.info(f"🗑️ Cleaned up temp file")
        except Exception as e:
            logger.warning(f"Could not delete temp file: {e}")

        if result['success']:
            logger.info(f"✅ Email sent successfully to {recipient_email}")
            return jsonify({
                'success': True,
                'message': f'Report sent successfully to {recipient_email}',
                'recipient': recipient_email
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500

    except Exception as e:
        logger.error(f"❌ Error sending report email: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500