from dataclasses import dataclass
from typing import Tuple

USER_DAILY_LIMIT = 50
GLOBAL_DAILY_LIMIT = 5000

@dataclass(frozen=True)
class RateLimiter:
    user_daily_limit: int
    global_daily_limit: int


def get_uses_limits(limit_type):
    """Get rate limits from database, insert defaults if empty"""
    from src.services.mongo import mongo_db

    try:
        # Try to get from database
        config = mongo_db.get_rate_limits_config()

        # If no config in DB, insert defaults
        if not config:
            mongo_db.insert_rate_limits_config(USER_DAILY_LIMIT, GLOBAL_DAILY_LIMIT)
            config = mongo_db.get_rate_limits_config()

        # Return requested limit
        if config:
            if limit_type == "user_daily":
                return config.get("user_daily_limit", USER_DAILY_LIMIT)
            else:
                return config.get("global_daily_limit", GLOBAL_DAILY_LIMIT)

        # Fallback to code defaults
        if limit_type == "user_daily":
            return USER_DAILY_LIMIT
        else:
            return GLOBAL_DAILY_LIMIT
    except Exception as e:
        # Fallback to code defaults on error
        if limit_type == "user_daily":
            return USER_DAILY_LIMIT
        else:
            return GLOBAL_DAILY_LIMIT
