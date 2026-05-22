import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import configuration
from config.settings import Config

# Import helper response function
from utils.helpers import api_response

# Import blueprint registration utility
from routes import register_blueprints


# Initialize Flask app
app = Flask(__name__)

# Load config
app.config.from_object(Config)

# Enable CORS
CORS(app)


register_blueprints(app)


# ==============================
# ROOT HEALTH CHECK
# ==============================

@app.route('/', methods=['GET'])
def home():
    return api_response(
        success=True,
        message="AgriNova Backend Running Successfully",
        data={
            "status": "healthy",
            "version": "1.0.0"
        },
        status_code=200
    )


# ==============================
# ERROR HANDLERS
# ==============================

@app.errorhandler(400)
def bad_request(error):
    return api_response(
        success=False,
        message="Bad Request",
        data={"error": str(error)},
        status_code=400
    )


@app.errorhandler(404)
def not_found(error):
    return api_response(
        success=False,
        message="Route Not Found",
        data={"error": str(error)},
        status_code=404
    )


@app.errorhandler(405)
def method_not_allowed(error):
    return api_response(
        success=False,
        message="Method Not Allowed",
        data={"error": str(error)},
        status_code=405
    )


@app.errorhandler(500)
def internal_server_error(error):
    return api_response(
        success=False,
        message="Internal Server Error",
        data={"error": str(error)},
        status_code=500
    )


# ==============================
# RUN SERVER
# ==============================

if __name__ == '__main__':
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True
    )