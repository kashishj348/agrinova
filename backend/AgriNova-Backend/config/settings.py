import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Load environment variables from .env file using python-dotenv
load_dotenv()

class Config:
    """
    Application Configuration settings.
    Stores system parameters and API keys loaded from the environment.
    """
    # Flask Secret Key used for session security and cryptographic signatures
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # OpenWeather API Key loaded securely from environment / .env
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
    
    # Default development server host and port
    HOST = os.getenv('HOST', '127.0.0.1')
    PORT = int(os.getenv('PORT', 5000))
