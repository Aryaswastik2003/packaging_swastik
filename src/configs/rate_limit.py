from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Initialize limiter WITHOUT app
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100000 per day", "1000 per hour"],
    storage_uri="memory://"
)