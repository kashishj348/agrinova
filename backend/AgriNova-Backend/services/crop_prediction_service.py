from ml.predictor import XGBoostCropPredictor

class CropPredictionService:
    """
    Beginner-friendly service layer that coordinates the AI inference pipeline
    by leveraging the modular prediction helpers.
    """

    @classmethod
    def predict_crop(cls, mapped_features: dict) -> dict:
        """
        Accepts mapped soil & weather values and returns the predicted crop and confidence.
        Delegates underlying inference to the dedicated XGBoost helper.

        :param mapped_features: dict containing keys ('N', 'P', 'K', 'ph', 'rainfall', 'temperature', 'humidity')
        :return: dict with 'crop' (str) and 'confidence' (float)
        """
        # Delegate prediction execution to the modular, cached XGBoost inference engine
        result = XGBoostCropPredictor.predict(
            n=mapped_features['N'],
            p=mapped_features['P'],
            k=mapped_features['K'],
            temp=mapped_features['temperature'],
            hum=mapped_features['humidity'],
            ph=mapped_features['ph'],
            rain=mapped_features['rainfall']
        )

        # Return capitalized crop name and confidence score
        return {
            "crop": result["crop"].capitalize(),
            "confidence": result["confidence"]
        }

