import logging
from functools import wraps
from flask import request, jsonify
from datetime import datetime, timedelta

from src.configs.config import GLOBAL_DAILY_LIMIT, USER_DAILY_LIMIT
from src.models.rate_limiter import get_uses_limits
from src.services.mongo import mongo_db

logger = logging.getLogger(__name__)




def rate_limit(f):
    """
    Decorator to enforce rate limits using jobs collection:
    - Per user: 50 requests per 24 hours (based on user_email)
    - Global: 5000 requests per day (all users)
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Get user email from request
            data = request.get_json() or {}
            user_email = data.get("user_email") or data.get("autoPartDetails", {}).get("user_email")

            if not user_email:
                return jsonify({
                    'success': False,
                    'error': 'user_email is required for rate limiting'
                }), 400

            db = mongo_db.get_db()
            now = datetime.utcnow()
            today_start = datetime(now.year, now.month, now.day)

            # Check global daily limit
            global_count = db.jobs.count_documents({
                "created_at": {"$gte": today_start}
            })

            if global_count >= get_uses_limits("global_daily"):
                logger.warning(f"⚠️ Global daily limit reached: {global_count}/{GLOBAL_DAILY_LIMIT}")
                return jsonify({
                    'success': False,
                    'error': 'Global daily request limit exceeded. Please try again tomorrow.',
                    'limit': GLOBAL_DAILY_LIMIT,
                    'current_usage': global_count
                }), 429

            # Check user daily limit (last 24 hours)
            user_count = db.jobs.count_documents({
                "user_email": user_email,
                "created_at": {"$gte": now - timedelta(hours=24)}
            })

            if user_count >= get_uses_limits("user_daily"):
                # Find oldest request to calculate reset time
                oldest_request = db.jobs.find_one(
                    {"user_email": user_email, "created_at": {"$gte": now - timedelta(hours=24)}},
                    sort=[("created_at", 1)]
                )

                if oldest_request:
                    reset_time = oldest_request["created_at"] + timedelta(hours=24)
                    time_until_reset = reset_time - now
                    hours = int(time_until_reset.total_seconds() // 3600)
                    minutes = int((time_until_reset.total_seconds() % 3600) // 60)

                    logger.warning(f"⚠️ User {user_email} limit exceeded: {user_count}/{USER_DAILY_LIMIT}")
                    return jsonify({
                        'success': False,
                        'error': f'Daily request limit exceeded. Limit resets in {hours}h {minutes}m',
                        'limit': USER_DAILY_LIMIT,
                        'current_usage': user_count,
                        'reset_in_hours': hours,
                        'reset_in_minutes': minutes
                    }), 429

            # Execute the actual function
            return f(*args, **kwargs)

        except Exception as e:
            logger.error(f"⚠️ Rate limit error: {str(e)}")
            return f(*args, **kwargs)

    return decorated_function