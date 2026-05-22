# AgriNova - AI Farming Recommendation System Backend

A clean, modular, and beginner-friendly Flask backend for the AgriNova AI Farming Recommendation System. Designed with modular layers (Config, Routes, Services, ML, and Utilities) for maximum readability, portability, and scalability.

---

## 🚀 Project Structure

```
AgriNova/
│
├── config/
│   ├── __init__.py
│   └── settings.py              # Environment configurations & API settings
│
├── ml/                          # Unified Machine Learning Package
│   ├── data/
│   │   └── crop_recommendation_data.csv # CSV training dataset
│   ├── models/
│   │   ├── crop_recommendation_xgboost.joblib # Serialized XGBoost model
│   │   └── label_encoder.joblib # Serialized Label Encoder
│   ├── __init__.py
│   ├── feature_mapper.py        # Qualitative to scientific feature mapping logic
│   ├── predictor.py             # Inference pipeline & model lazy loading
│   └── train.py                 # XGBoost training pipeline
│
├── routes/                      # API Endpoint Blueprints
│   ├── __init__.py              # Blueprint registration helper
│   ├── health.py                # Service uptime & status endpoint
│   ├── prediction_routes.py     # Crop, yield & chemical recommendation endpoints
│   └── weather_routes.py        # Real & Mock weather forecast endpoints
│
├── services/                    # Business Logic Layer
│   ├── __init__.py
│   ├── crop_prediction_service.py # Intermediary coordinator for ML predictions
│   ├── recommendation_service.py # Rule-based recommendation engine
│   └── weather_service.py       # Integration with OpenWeather API
│
├── utils/                       # Generic Utility Functions
│   ├── __init__.py
│   └── helpers.py               # Standardized API response formatters & validations
│
├── .env                         # Secrets (Ignored by Git)
├── .gitignore                   # Standard Python ignores
├── app.py                       # Application Entry Point
├── README.md                    # Project documentation
└── requirements.txt             # Dependency packages
```

---

## 🛠️ Getting Started

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Set Up Virtual Environment
Create a virtual environment inside the root directory and activate it:

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries inside the virtual environment:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and configure your keys:

```ini
SECRET_KEY=your-dev-secret-key-here
OPENWEATHER_API_KEY=YOUR_OPENWEATHER_API_KEY_HERE
HOST=127.0.0.1
PORT=5000
```

---

## 🤖 Machine Learning Pipeline

### Model Training
To train the XGBoost crop recommendation model and generate the serialization artifacts, run:

```bash
python ml/train.py
```
This script will read the dataset in `ml/data/`, encode text labels to classes, split the dataset, fit the XGBoost model, evaluate accuracy, and output serialization files into `ml/models/`.

---

## 📡 API Documentation

### 1. Health Check
* **URL**: `/api/health`
* **Method**: `GET`
* **Sample Response**:
  ```json
  {
    "success": true,
    "message": "Service is up and running",
    "data": {
      "status": "healthy",
      "uptime_seconds": 15.34,
      "system": "AgriNova Backend API",
      "version": "1.0.0"
    }
  }
  ```

### 2. AI Crop Recommendation (ML)
* **URL**: `/api/predict`
* **Method**: `POST`
* **Request Body**:
  ```json
  {
    "soil_type": "alluvial",
    "water_retention": "high",
    "previous_yield": "low",
    "temperature": 29.5,
    "humidity": 80.0
  }
  ```
* **Sample Response**:
  ```json
  {
    "success": true,
    "message": "Crop recommendation generated successfully using XGBoost!",
    "data": {
      "crop": "Rice",
      "confidence": 0.9423,
      "season": "Kharif"
    }
  }
  ```

### 3. Crop Yield Prediction (MVP Rule-based)
* **URL**: `/api/predict/yield`
* **Method**: `POST`
* **Request Body**:
  ```json
  {
    "crop": "rice",
    "rainfall_mm": 1200.0,
    "temperature_c": 28.0,
    "area_hectares": 5.0
  }
  ```
* **Sample Response**:
  ```json
  {
    "success": true,
    "message": "Crop yield prediction generated successfully!",
    "data": {
      "crop": "rice",
      "area_hectares": 5.0,
      "estimated_yield_tons": 23.1,
      "yield_per_hectare_tons": 4.62,
      "confidence_score": 0.88
    }
  }
  ```

### 4. Soil Recommendations (Rule-based)
* **URL**: `/api/recommendations`
* **Method**: `POST`
* **Request Body**:
  ```json
  {
    "ph": 6.2,
    "nitrogen": 45,
    "phosphorus": 35,
    "potassium": 40,
    "moisture": 48.0
  }
  ```
* **Sample Response**:
  ```json
  {
    "success": true,
    "message": "Crop recommendation generated successfully",
    "data": {
      "recommended_crop": "Tomato",
      "soil_analysis": {
        "ph_class": "Optimal",
        "moisture_status": "Optimal"
      },
      "tips": [
        "Optimal pH range for tomato cultivation.",
        "Provide consistent watering."
      ],
      "confidence": 0.9
    }
  }
  ```

### 5. Weather Forecast & Agricultural Advice
* **URL**: `/api/weather`
* **Method**: `GET`
* **Usage**:
  * Coordinate search: `/api/weather?latitude=19.076&longitude=72.877`
  * City search (Mock database fallback): `/api/weather?city=Mumbai`
* **Sample Response (City fallback)**:
  ```json
  {
    "success": true,
    "message": "Weather forecast and agricultural advice retrieved for Mumbai.",
    "data": {
      "city": "Mumbai",
      "temperature_c": 30.5,
      "humidity_percent": 78,
      "condition": "Humid & Cloudy",
      "rainfall_mm": 5.2,
      "farming_advice": "High humidity warning. Keep an eye out for fungal crop disease or pest activity."
    }
  }
  ```
