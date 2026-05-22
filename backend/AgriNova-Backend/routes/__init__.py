from flask import Blueprint

def register_blueprints(app):
    """
    Register all application blueprints with the Flask app.
    
    :param app: Flask application instance
    """
    from .health import health_bp
    from .prediction_routes import prediction_bp
    from .weather_routes import weather_bp
    
    app.register_blueprint(health_bp, url_prefix='')
    app.register_blueprint(prediction_bp, url_prefix='')
    app.register_blueprint(weather_bp, url_prefix='')

