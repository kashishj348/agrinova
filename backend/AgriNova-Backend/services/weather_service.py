import os
import requests

class WeatherService:
    """
    Service class handling integrations with the OpenWeather API.
    Provides weather data based on latitude and longitude coordinates.
    """
    
    @staticmethod
    def get_weather_by_coords(lat, lon):
        """
        Fetch weather data from OpenWeather API using latitude and longitude.
        
        :param lat: float or string representation of latitude
        :param lon: float or string representation of longitude
        :return: dict containing city, temperature, humidity, and weather condition
        """
        # 1. Retrieve the OpenWeather API key securely from Flask config or environment fallback
        from flask import current_app
        api_key = None
        
        # Check if we are running within a Flask application context
        if current_app:
            api_key = current_app.config.get('OPENWEATHER_API_KEY')
            
        # Fall back to direct environment variable loading if context is unavailable
        if not api_key:
            api_key = os.getenv('OPENWEATHER_API_KEY')
        
        if not api_key or api_key == "YOUR_OPENWEATHER_API_KEY_HERE":
            # Fall back to a realistic mock weather generator to support out-of-the-box local testing
            print("[WARNING] OpenWeather API key is not configured. Falling back to local mock coordinates logic.")
            
            lat_val = float(lat)
            lon_val = float(lon)
            
            # Regional India box estimation
            if 8.0 <= lat_val <= 37.0 and 68.0 <= lon_val <= 97.0:
                city = f"Regional Area (Lat: {round(lat_val, 2)}, Lon: {round(lon_val, 2)})"
                temp = 28.5
                humidity = 72
                condition = "Partly Cloudy"
            else:
                city = f"Global Station (Lat: {round(lat_val, 2)}, Lon: {round(lon_val, 2)})"
                temp = 22.0
                humidity = 60
                condition = "Clear Sky"
                
            return {
                "city": city,
                "temperature": temp,
                "humidity": humidity,
                "weather_condition": condition
            }

            
        # 2. Define OpenWeather Current Weather URL and parameters
        # units=metric returns temperature in Celsius instead of Kelvin
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            'lat': lat,
            'lon': lon,
            'appid': api_key,
            'units': 'metric'
        }
        
        # 3. Send GET request to OpenWeather API
        # We set a timeout (e.g. 5 seconds) to prevent the application from hanging if the server is slow
        response = requests.get(url, params=params, timeout=5)
        
        # 4. Check for HTTP errors (e.g. 401 Unauthorized, 404 Not Found)
        if response.status_code == 401:
            raise PermissionError("Unauthorized. Please check if your OPENWEATHER_API_KEY is valid.")
        elif response.status_code == 404:
            raise LookupError("Location not found. Please verify the latitude and longitude coordinates.")
            
        # Raise an exception for other unsuccessful status codes (5xx, etc.)
        response.raise_for_status()
        
        # 5. Parse JSON data from the response
        data = response.json()
        
        # 6. Extract the requested fields safely
        city = data.get('name', 'Unknown Location')
        main_data = data.get('main', {})
        temperature = main_data.get('temp')
        humidity = main_data.get('humidity')
        
        # The 'weather' field is a list, typically containing 1 item with description
        weather_list = data.get('weather', [])
        weather_condition = "Unknown"
        if weather_list:
            # Get description and capitalize first letter (e.g., 'scattered clouds' -> 'Scattered clouds')
            weather_condition = weather_list[0].get('description', 'Unknown').capitalize()
            
        # 7. Return beginner-friendly mapped dictionary
        return {
            "city": city,
            "temperature": temperature,
            "humidity": humidity,
            "weather_condition": weather_condition
        }
