import time
from flask import Blueprint
from utils.helpers import api_response

health_bp = Blueprint('health', __name__)

# Track server startup time
START_TIME = time.time()

@health_bp.route('/health', methods=['GET'])
@health_bp.route('/api/health', methods=['GET'])
def health_check():
    """
    Sample health check route to verify server status and uptime.
    """
    uptime = time.time() - START_TIME
    data = {
        "status": "healthy",
        "uptime_seconds": round(uptime, 2),
        "system": "AgriNova Backend API",
        "version": "1.0.0"
    }
    return api_response(success=True, message="Service is up and running", data=data)
