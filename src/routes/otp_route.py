import logging
from flask import Blueprint, request, jsonify
from src.configs.rate_limit import limiter
from src.services.otp_service import send_otp, verify_otp

logger = logging.getLogger(__name__)
otp_route = Blueprint('otp', __name__)


@otp_route.route('/send-otp', methods=['POST'])
@limiter.limit("100 per hour")  # Limit OTP requests
def send_otp_endpoint():
    """
    Send OTP to email

    Request Body:
    {
        "email": "user@example.com"
    }

    Response:
    {
        "success": true,
        "message": "OTP sent to user@example.com"
    }
    """
    try:
        data = request.json

        if not data or 'email' not in data:
            return jsonify({
                'success': False,
                'error': 'Email is required'
            }), 400

        email = data['email'].strip().lower()

        # Basic email validation
        if '@' not in email or '.' not in email:
            return jsonify({
                'success': False,
                'error': 'Invalid email format'
            }), 400

        # Send OTP
        result = send_otp(email)

        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result['message']
            }), 500

    except Exception as e:
        logger.error(f"❌ Error in send-otp endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@otp_route.route('/verify-otp', methods=['POST'])
@limiter.limit("100 per hour")  # Limit verification attempts
def verify_otp_endpoint():
    """
    Verify OTP for email

    Request Body:
    {
        "email": "user@example.com",
        "otp": "123456"
    }

    Response:
    {
        "success": true,
        "message": "OTP verified successfully"
    }
    """
    try:
        data = request.json

        if not data or 'email' not in data or 'otp' not in data:
            return jsonify({
                'success': False,
                'error': 'Email and OTP are required'
            }), 400

        email = data['email'].strip().lower()
        otp = data['otp'].strip()

        # Validate OTP format (6 digits)
        if not otp.isdigit() or len(otp) != 6:
            return jsonify({
                'success': False,
                'error': 'OTP must be 6 digits'
            }), 400

        # Verify OTP
        result = verify_otp(email, otp)

        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 200
        else:
            status_code = 400
            response = {
                'success': False,
                'error': result['message']
            }

            # Include attempts left if available
            if 'attempts_left' in result:
                response['attempts_left'] = result['attempts_left']

            return jsonify(response), status_code

    except Exception as e:
        logger.error(f"❌ Error in verify-otp endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500