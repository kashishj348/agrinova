from flask import jsonify

def api_response(success, message, data=None, status_code=200):
    """
    Standardize API JSON response format.
    
    :param success: bool indicating request success
    :param message: string message details
    :param data: dict/list optional payload data
    :param status_code: int HTTP status code
    :return: Flask JSON response with correct status code
    """
    response = {
        "success": success,
        "message": message,
        "data": data or {}
    }
    return jsonify(response), status_code


def validate_required_fields(data, required_fields):
    """
    A reusable, modular helper to validate that required fields exist in a JSON payload.
    
    :param data: dict containing the incoming JSON request payload
    :param required_fields: list of strings representing the expected key names
    :return: (is_valid, error_message) tuple
    """
    if not data or not isinstance(data, dict):
        return False, "Invalid payload. Request body must be a valid JSON object."
        
    for field in required_fields:
        if field not in data or data[field] is None:
            return False, f"Missing required parameter: '{field}'."
            
    return True, None


def validate_numeric_range(value, field_name, min_val=None, max_val=None):
    """
    A reusable, modular helper to check if a value is numeric and falls within an optional range.
    
    :param value: any value to validate
    :param field_name: string name of the field for descriptive error messaging
    :param min_val: float/int optional lower bound
    :param max_val: float/int optional upper bound
    :return: (is_valid, parsed_float, error_message) tuple
    """
    try:
        parsed_value = float(value)
    except (ValueError, TypeError):
        return False, None, f"Parameter '{field_name}' must be a valid numeric value."
        
    if min_val is not None and parsed_value < min_val:
        return False, None, f"Parameter '{field_name}' must be at least {min_val}."
        
    if max_val is not None and parsed_value > max_val:
        return False, None, f"Parameter '{field_name}' cannot be greater than {max_val}."
        
    return True, parsed_value, None


def validate_soil_data(data):
    """
    Validate soil input data for farming recommendation.
    Refactored to utilize our new modular validation helpers!
    
    :param data: dict containing user input
    :return: (is_valid, error_message) tuple
    """
    # 1. Validate required fields are present
    required_fields = ['ph', 'nitrogen', 'phosphorus', 'potassium', 'moisture']
    is_valid, err_msg = validate_required_fields(data, required_fields)
    if not is_valid:
        return False, err_msg
        
    # 2. Validate pH value ranges (0 - 14)
    is_valid_ph, _, ph_err = validate_numeric_range(data['ph'], 'ph', 0.0, 14.0)
    if not is_valid_ph:
        return False, ph_err
        
    # 3. Validate moisture percentage ranges (0 - 100)
    is_valid_moisture, _, moisture_err = validate_numeric_range(data['moisture'], 'moisture', 0.0, 100.0)
    if not is_valid_moisture:
        return False, moisture_err
        
    # 4. Validate nutrients (N, P, K) are non-negative numbers
    for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
        is_valid_nutrient, _, nutrient_err = validate_numeric_range(data[nutrient], nutrient, 0.0)
        if not is_valid_nutrient:
            return False, nutrient_err
            
    return True, None
