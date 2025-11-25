import os
import random
import logging
from datetime import datetime, timedelta
from src.services.mongo import mongo_db
from src.services.email_service import send_email

logger = logging.getLogger(__name__)

OTP_EXPIRY_MINUTES = 5
MAX_ATTEMPTS = 3


def generate_otp():
    """Generate 6-digit OTP"""
    return str(random.randint(100000, 999999))


def send_otp(email: str) -> dict:
    """
    Generate and send OTP to email
    Returns: {'success': bool, 'message': str, 'expires_at': datetime (optional)}
    """
    try:
        otp_code = generate_otp()
        expires_at = datetime.utcnow() + timedelta(minutes=OTP_EXPIRY_MINUTES)

        otp_data = {
            'email': email,
            'otp': otp_code,
            'created_at': datetime.utcnow(),
            'expires_at': expires_at,
            'attempts': 0,
            'verified': False,
            'status': 'active'   # ✅ new field
        }

        # Instead of deleting old, mark them as expired (for history)
        mongo_db.get_db().otps.update_many(
            {'email': email, 'status': 'active'},
            {'$set': {'status': 'expired'}}
        )

        # Insert new OTP
        mongo_db.get_db().otps.insert_one(otp_data)

        # Send OTP
        subject = "Your OTP Code"
        body = f"""
        <html>
        <body>
            <h2>Fitsol Packaging Tool Login OTP Code</h2>
            <p>Your One-Time Password is: <strong style="font-size: 24px;">{otp_code}</strong></p>
            <p>This OTP will expire in {OTP_EXPIRY_MINUTES} minutes.</p>
            <p>If you didn't request this, please ignore this email.</p>
        </body>
        </html>
        """

        email_result = send_email(to_email=email, subject=subject, body=body)

        if email_result['success']:
            logger.info(f"✅ OTP sent successfully to {email}")
            return {
                'success': True,
                'message': f'OTP sent to {email}',
                'expires_at': expires_at
            }
        else:
            return {
                'success': False,
                'message': f'Failed to send OTP: {email_result.get("error")}'
            }

    except Exception as e:
        logger.error(f"❌ Error sending OTP: {str(e)}")
        return {
            'success': False,
            'message': str(e)
        }


def verify_otp(email: str, otp_code: str) -> dict:
    """
    Verify OTP for email
    Returns: {'success': bool, 'message': str, 'attempts_left': int (optional)}
    """
    try:
        otp_record = mongo_db.get_db().otps.find_one({'email': email, 'status': 'active'})

        if not otp_record:
            return {
                'success': False,
                'message': 'No active OTP found. Please request a new one.'
            }

        # Check expiration
        if datetime.utcnow() > otp_record['expires_at']:
            mongo_db.get_db().otps.update_one(
                {'_id': otp_record['_id']},
                {'$set': {'status': 'expired'}}
            )
            return {
                'success': False,
                'message': 'OTP has expired. Please request a new one.'
            }

        # Check attempts
        if otp_record['attempts'] >= MAX_ATTEMPTS:
            mongo_db.get_db().otps.update_one(
                {'_id': otp_record['_id']},
                {'$set': {'status': 'max_attempts_reached'}}
            )
            return {
                'success': False,
                'message': 'Maximum attempts reached. Please request a new OTP.'
            }

        # Verify OTP
        if otp_record['otp'] == otp_code:
            mongo_db.get_db().otps.update_one(
                {'_id': otp_record['_id']},
                {'$set': {
                    'verified': True,
                    'status': 'verified',
                    'verified_at': datetime.utcnow()
                }}
            )
            logger.info(f"✅ OTP verified successfully for {email}")
            return {
                'success': True,
                'message': 'OTP verified successfully'
            }

        # If invalid OTP
        new_attempts = otp_record['attempts'] + 1
        update_data = {'attempts': new_attempts}
        if new_attempts >= MAX_ATTEMPTS:
            update_data['status'] = 'max_attempts_reached'

        mongo_db.get_db().otps.update_one(
            {'_id': otp_record['_id']},
            {'$set': update_data}
        )

        attempts_left = max(0, MAX_ATTEMPTS - new_attempts)

        if attempts_left > 0:
            return {
                'success': False,
                'message': f'Invalid OTP. {attempts_left} attempts remaining.',
                'attempts_left': attempts_left
            }
        else:
            return {
                'success': False,
                'message': 'Invalid OTP. Maximum attempts reached. Please request a new OTP.'
            }

    except Exception as e:
        logger.error(f"❌ Error verifying OTP: {str(e)}")
        return {
            'success': False,
            'message': str(e)
        }
