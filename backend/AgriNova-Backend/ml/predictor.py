import os
import joblib
import pandas as pd
import numpy as np

# Resolve path relative to this file inside the ml module
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "crop_recommendation_xgboost.joblib")
ENCODER_PATH = os.path.join(BASE_DIR, "models", "label_encoder.joblib")

class XGBoostCropPredictor:
    """
    Modular, self-contained crop prediction engine for the XGBoost pipeline.
    Caches the model and the label encoder in memory to speed up multiple API requests.
    """
    _model = None
    _label_encoder = None

    @classmethod
    def load_artifacts(cls):
        """
        Loads the trained XGBoost model and label encoder if not already cached.
        """
        if cls._model is None or cls._label_encoder is None:
            if not os.path.exists(MODEL_PATH) or not os.path.exists(ENCODER_PATH):
                raise FileNotFoundError(
                    f"[ERROR] Model artifacts not found. Please run the training script first: "
                    f"'python ml/train.py'"
                )
            
            try:
                cls._model = joblib.load(MODEL_PATH)
                cls._label_encoder = joblib.load(ENCODER_PATH)
                print("[INFO] XGBoostCropPredictor: Model & LabelEncoder loaded successfully.")
            except Exception as e:
                raise RuntimeError(f"Error loading XGBoost artifacts: {str(e)}")
        return cls._model, cls._label_encoder

    @classmethod
    def predict(cls, n: float, p: float, k: float, temp: float, hum: float, ph: float, rain: float):
        """
        Runs inference on the trained XGBoost classifier.

        :return: dict containing the decoded crop prediction and prediction probability (confidence)
        """
        # 1. Load model and label encoder
        model, label_encoder = cls.load_artifacts()

        # 2. Structure incoming measurements into a DataFrame matching training features
        input_data = {
            'N': [float(n)],
            'P': [float(p)],
            'K': [float(k)],
            'temperature': [float(temp)],
            'humidity': [float(hum)],
            'ph': [float(ph)],
            'rainfall': [float(rain)]
        }
        input_df = pd.DataFrame(input_data)

        # 3. Predict integer class representation (e.g. 6)
        predicted_idx = model.predict(input_df)[0]

        # 4. Inverse-transform the integer class to original crop name (e.g. 'rice')
        predicted_crop = label_encoder.inverse_transform([predicted_idx])[0]

        # 5. Extract prediction confidence (probability of predicted class)
        probabilities = model.predict_proba(input_df)[0]
        confidence = float(probabilities[predicted_idx])

        return {
            "crop": str(predicted_crop),
            "confidence": round(confidence, 4),
            "inputs": {
                "N": float(n),
                "P": float(p),
                "K": float(k),
                "temperature_c": float(temp),
                "humidity_percent": float(hum),
                "ph": float(ph),
                "rainfall_mm": float(rain)
            }
        }
