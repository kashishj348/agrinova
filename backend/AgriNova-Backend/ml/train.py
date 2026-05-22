import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
from xgboost import XGBClassifier
import joblib

# Resolve paths relative to this file inside the ml module
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "data", "crop_recommendation_data.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "crop_recommendation_xgboost.joblib")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoder.joblib")

def run_xgboost_training():
    """
    Beginner-friendly pipeline to train an XGBoost Classifier for crop recommendation.
    Loads dataset, encodes target labels, trains model, prints accuracy, and serializes models.
    """
    print("=" * 60)
    print("     AgriNova ML Pipeline: XGBoost Training & Evaluation     ")
    print("=" * 60)

    # 1. Load CSV dataset using pandas
    if not os.path.exists(DATASET_PATH):
        print(f"[ERROR] Dataset not found at: {DATASET_PATH}")
        sys.exit(1)

    print(f"[INFO] Loading dataset from: {DATASET_PATH}...")
    df = pd.read_csv(DATASET_PATH)

    # 2. Split features and labels
    # Features (X) are the agricultural/soil measurements
    # Label (y) is the categorical crop label (e.g. 'rice', 'maize')
    feature_cols = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    X = df[feature_cols]
    y = df['label']

    print(f"[SUCCESS] Loaded {len(df)} samples with features: {feature_cols}")

    # 3. Encode crop labels
    # XGBoost requires target labels to be numeric (e.g., 0, 1, 2...) for classification
    print("[INFO] Encoding crop text labels to integers...")
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    
    # Print the mapping for visual reference
    mapping = dict(zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_)))
    print(f"[INFO] Label Encoding Map: {mapping}")

    # Split into train (80%) and test (20%) sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    # 4. Train XGBoost classifier
    # XGBClassifier is the standard, high-performance gradient boosting implementation for Scikit-Learn API
    print("[INFO] Initializing XGBoost Classifier...")
    model = XGBClassifier(
        n_estimators=50,
        max_depth=4,
        learning_rate=0.1,
        random_state=42,
        eval_metric='mlogloss'  # Multi-class log loss evaluation metric
    )

    print("[INFO] Training the XGBoost model...")
    model.fit(X_train, y_train)
    print("[SUCCESS] XGBoost training complete!")
    print("-" * 60)

    # 5. Print model accuracy and classification report
    print("[INFO] Evaluating model on test data...")
    y_pred = model.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    print(f"[RESULT] Testing Accuracy: {accuracy * 100:.2f}%")
    
    # Decode numeric predictions back to original crop names for the report
    target_names = label_encoder.classes_
    print("\n[REPORT] Detailed Classification Report:")
    print(classification_report(y_test, y_pred, target_names=target_names))
    print("-" * 60)

    # Ensure models directory exists
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)

    # 6. Save trained model using joblib
    print(f"[INFO] Saving trained XGBoost model to: {MODEL_PATH}...")
    joblib.dump(model, MODEL_PATH)

    # 7. Save label encoder
    print(f"[INFO] Saving label encoder to: {ENCODER_PATH}...")
    joblib.dump(label_encoder, ENCODER_PATH)

    print("[SUCCESS] XGBoost pipeline execution and serialization successful!")
    print("=" * 60)


if __name__ == "__main__":
    run_xgboost_training()
