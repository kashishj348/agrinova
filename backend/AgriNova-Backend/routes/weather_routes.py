from flask import Blueprint, request
from utils.helpers import api_response

# 1. Create a Flask Blueprint for weather-related routes
weather_bp = Blueprint('weather', __name__)

@weather_bp.route('/weather', methods=['GET'])
@weather_bp.route('/api/weather', methods=['GET'])
def get_weather():
    """
    Endpoint to retrieve current weather.
    Can query by latitude & longitude (calling the real OpenWeather API via WeatherService)
    or fall back to regional mock city names.
    
    Usage:
    - Coordinate search: GET /api/weather?latitude=19.076&longitude=72.877
    - City search:       GET /api/weather?city=Mumbai
    """
    latitude = request.args.get('latitude')
    longitude = request.args.get('longitude')
    city = request.args.get('city')
    
    # Scenario A: User queries by latitude and longitude coordinates
    if latitude is not None or longitude is not None:
        # Validate that both parameters are provided
        if not latitude or not longitude:
            return api_response(
                success=False,
                message="Missing query parameters. When searching by coordinates, both 'latitude' and 'longitude' must be provided.",
                status_code=400
            )
            
        # 1. Parse string coordinates to float first
        try:
            lat_val = float(latitude)
            lon_val = float(longitude)
        except ValueError:
            return api_response(
                success=False,
                message="Data type error: 'latitude' and 'longitude' must be valid numeric values.",
                status_code=400
            )

        # 2. Perform coordinate plausibility/boundary checks
        if lat_val < -90 or lat_val > 90:
            return api_response(
                success=False,
                message="Plausibility check failed: 'latitude' must be between -90 and 90.",
                status_code=400
            )
        if lon_val < -180 or lon_val > 180:
            return api_response(
                success=False,
                message="Plausibility check failed: 'longitude' must be between -180 and 180.",
                status_code=400
            )

        # 3. Call the weather service inside a try-catch for runtime/API issues
        try:
            # Import and trigger our weather service
            from services.weather_service import WeatherService
            weather_data = WeatherService.get_weather_by_coords(lat_val, lon_val)
            
            return api_response(
                success=True,
                message="Weather data fetched successfully from OpenWeather API.",
                data=weather_data
            )

        except PermissionError as pe:
            return api_response(
                success=False,
                message=str(pe),
                status_code=401
            )
        except LookupError as le:
            return api_response(
                success=False,
                message=str(le),
                status_code=404
            )
        except Exception as e:
            return api_response(
                success=False,
                message=f"Could not retrieve weather data from OpenWeather API: {str(e)}",
                status_code=502
            )
            
    # Scenario B: User queries by city name (retains backward compatibility)
    elif city:
        city_name = city.strip()
        mock_weather_db = {
            "mumbai": {"temp": 30.5, "humidity": 78, "condition": "Humid & Cloudy", "rainfall_mm": 5.2},
            "delhi": {"temp": 35.0, "humidity": 45, "condition": "Sunny & Dry", "rainfall_mm": 0.0},
            "bangalore": {"temp": 24.0, "humidity": 60, "condition": "Pleasant", "rainfall_mm": 1.5},
            "chennai": {"temp": 32.8, "humidity": 82, "condition": "Hot & Humid", "rainfall_mm": 0.0}
        }
        
        city_key = city_name.lower()
        weather_info = mock_weather_db.get(
            city_key, 
            {"temp": 28.0, "humidity": 65, "condition": "Partly Cloudy", "rainfall_mm": 0.5}
        )
        
        temp = weather_info["temp"]
        humidity = weather_info["humidity"]
        
        # Formulate beginner-friendly advice
        if temp > 33.0:
            advice = "High temperature detected. Schedule evening or early morning irrigation to avoid water loss."
        elif temp < 25.0:
            advice = "Mild and comfortable temperatures. Great conditions for field weeding and compost application."
        elif humidity > 75:
            advice = "High humidity warning. Keep an eye out for fungal crop disease or pest activity."
        else:
            advice = "Ideal agricultural conditions. Continue with regular crop monitoring and standard care."
            
        response_data = {
            "city": city_name,
            "temperature_c": temp,
            "humidity_percent": humidity,
            "condition": weather_info["condition"],
            "rainfall_mm": weather_info["rainfall_mm"],
            "farming_advice": advice
        }
        
        return api_response(
            success=True,
            message=f"Weather forecast and agricultural advice retrieved for {city_name}.",
            data=response_data
        )
        
    # Scenario C: No arguments supplied
    else:
        return api_response(
            success=False,
            message="Missing query parameters. Please provide 'latitude' and 'longitude' (e.g. /api/weather?latitude=19.076&longitude=72.877) or 'city' (e.g. /api/weather?city=Mumbai)",
            status_code=400
        )


