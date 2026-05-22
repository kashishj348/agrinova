import json
from flask import Blueprint, request, jsonify
from utils.helpers import api_response, validate_soil_data
from services.recommendation_service import RecommendationService
from ml.feature_mapper import FeatureMapper
from services.crop_prediction_service import CropPredictionService

# 1. Initialize prediction blueprint
prediction_bp = Blueprint('prediction', __name__)

@prediction_bp.route('/predict', methods=['POST'])
@prediction_bp.route('/api/predict', methods=['POST'])
def predict_crop():
    """
    ML Endpoint to recommend the optimal crop based on soil type, water retention, previous yield, temperature, and humidity.
    """
    # 1. Safely handle Content-Type & missing JSON / empty request body
    if not request.is_json:
        return jsonify({
            "success": False,
            "message": "Invalid Content-Type. Request must be 'application/json'."
        }), 415

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid JSON payload. Request body must be a valid JSON object."
        }), 400

    # 9. Add temporary debug logging: print incoming JSON
    print("\n[DEBUG] Incoming request JSON:")
    print(json.dumps(data, indent=2))

    # 2. Define required fields
    required_fields = ['soil_type', 'water_retention', 'previous_yield', 'temperature', 'humidity']
    
    # Check for missing or empty parameters
    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "success": False,
                "message": f"Missing required parameter: '{field}'."
            }), 400
            
        if isinstance(data[field], str) and data[field].strip() == "":
            return jsonify({
                "success": False,
                "message": f"Parameter '{field}' cannot be empty."
            }), 400
            
    soil_type = str(data.get('soil_type')).strip().lower()
    water_retention = str(data.get('water_retention')).strip().lower()
    previous_yield = str(data.get('previous_yield')).strip().lower()
    temperature = data.get('temperature')
    humidity = data.get('humidity')
    
    # 3. Validate soil_type value
    valid_soils = ['alluvial', 'black', 'clayey', 'red', 'sandy', 'loamy']
    if soil_type not in valid_soils:
        return jsonify({
            "success": False,
            "message": f"Invalid soil_type '{data.get('soil_type')}'. Supported values are: {', '.join(valid_soils)}."
        }), 400
        
    # 4. Validate water_retention value (low, medium, high)
    valid_options = ['low', 'medium', 'high']
    if water_retention not in valid_options:
        return jsonify({
            "success": False,
            "message": f"Invalid water_retention '{data.get('water_retention')}'. Supported values are: low, medium, high."
        }), 400
        
    # 5. Validate previous_yield value (low, medium, high)
    if previous_yield not in valid_options:
        return jsonify({
            "success": False,
            "message": f"Invalid previous_yield '{data.get('previous_yield')}'. Supported values are: low, medium, high."
        }), 400
        
    # 6. Validate and parse temperature
    try:
        temp_val = float(temperature)
        if temp_val < -10.0 or temp_val > 60.0:
            return jsonify({
                "success": False,
                "message": "Parameter 'temperature' must be a realistic climate value between -10.0 and 60.0 degrees Celsius."
            }), 400
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Parameter 'temperature' must be a valid numeric value."
        }), 400
        
    # 7. Validate and parse humidity
    try:
        hum_val = float(humidity)
        if hum_val < 0.0 or hum_val > 100.0:
            return jsonify({
                "success": False,
                "message": "Parameter 'humidity' must be a relative percentage value between 0.0 and 100.0."
            }), 400
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Parameter 'humidity' must be a valid numeric value."
        }), 400
        
    try:
        # 8. Apply feature mapping
        mapped_features = FeatureMapper.map_inputs(
            soil_type=soil_type,
            water_retention=water_retention,
            previous_yield=previous_yield,
            temperature=temp_val,
            humidity=hum_val
        )
        
        # 9. Add temporary debug logging: print mapped features
        print("[DEBUG] Mapped features:")
        print(json.dumps(mapped_features, indent=2))
        
        # 9. Run XGBoost crop prediction
        prediction_result = CropPredictionService.predict_crop(mapped_features)
        
        # 9. Add temporary debug logging: print prediction result
        print("[DEBUG] Prediction result:")
        print(json.dumps(prediction_result, indent=2))
        
        # 10. Determine traditional agricultural crop season
        season = FeatureMapper.get_season(prediction_result["crop"])
        
        # Format response according to successful response requirement:
        # crop, confidence (as integer percentage), season
        return jsonify({
            "success": True,
            "data": {
                "crop": prediction_result["crop"],
                "confidence": int(round(prediction_result["confidence"] * 100)),
                "season": season
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"An unexpected error occurred during prediction: {str(e)}"
        }), 500



@prediction_bp.route('/predict/yield', methods=['POST'])
@prediction_bp.route('/api/predict/yield', methods=['POST'])
def predict_yield():
    """
    MVP Endpoint to predict crop yield based on agricultural conditions.
    """
    data = request.get_json(silent=True) or {}
    
    crop = data.get('crop')
    rainfall = data.get('rainfall_mm')
    temperature = data.get('temperature_c')
    area = data.get('area_hectares')
    
    # 2. Simple validation for required fields
    if not all([crop, rainfall is not None, temperature is not None, area is not None]):
        return api_response(
            success=False,
            message="Missing required parameters. Please provide: crop, rainfall_mm, temperature_c, area_hectares",
            status_code=400
        )
        
    try:
        rain_val = float(rainfall)
        temp_val = float(temperature)
        area_val = float(area)
        
        # 3. Simple MVP Rule Engine for yield prediction (no ML library needed yet)
        base_yields = {
            "rice": 3.5,
            "tomato": 15.0,
            "potatoes": 20.0,
            "barley": 2.8
        }
        crop_name = str(crop).strip().lower()
        base_yield = base_yields.get(crop_name, 4.0)  # Default fallback yield
        
        # Simple climate adjustments
        rainfall_factor = 1.1 if 800 <= rain_val <= 1500 else 0.85
        temp_factor = 1.05 if 22 <= temp_val <= 30 else 0.90
        
        estimated_yield = area_val * base_yield * rainfall_factor * temp_factor
        
        response_data = {
            "crop": crop,
            "area_hectares": area_val,
            "estimated_yield_tons": round(estimated_yield, 2),
            "yield_per_hectare_tons": round(estimated_yield / area_val, 2),
            "confidence_score": 0.88
        }
        
        return api_response(
            success=True,
            message="Crop yield prediction generated successfully!",
            data=response_data
        )
    except ValueError:
        return api_response(
            success=False,
            message="Data type error: rainfall_mm, temperature_c, and area_hectares must be numeric.",
            status_code=400
        )
    except Exception as e:
        return api_response(
            success=False,
            message=f"An error occurred while generating yield prediction: {str(e)}",
            status_code=500
        )


@prediction_bp.route('/recommendations', methods=['POST'])
@prediction_bp.route('/api/recommendations', methods=['POST'])
def recommend_crop():
    """
    MVP Endpoint to fetch crop recommendations based on soil chemical data.
    """
    data = request.get_json(silent=True)
    
    # 2. Validate soil input data
    is_valid, error_message = validate_soil_data(data)
    if not is_valid:
        return api_response(success=False, message=error_message, status_code=400)
        
    try:
        # Fetch mock soil advice from services layer
        recommendation = RecommendationService.get_crop_recommendation(data)
        recommendation["confidence"] = 0.90  # Append confidence score
        
        return api_response(
            success=True, 
            message="Crop recommendation generated successfully", 
            data=recommendation
        )
    except Exception as e:
        return api_response(
            success=False, 
            message=f"Failed to generate recommendation: {str(e)}", 
            status_code=500
        )
