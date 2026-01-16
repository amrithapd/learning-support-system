import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

MODEL_PATH = "model.joblib"

class MLEngine:
    def __init__(self):
        self.model = None
        # Lazy load or train on init
        try:
            self.load_model()
        except Exception as e:
            print(f"Model loading failed, will train synthetic: {e}")
            self.train_synthetic_model()

    def load_model(self):
        if os.path.exists(MODEL_PATH):
            self.model = joblib.load(MODEL_PATH)
        else:
            print("No model found. Training initial synthetic model...")
            self.train_synthetic_model()

    def train_synthetic_model(self):
        # Generate synthetic data for prototype to ensure API is functional
        # Features: [avg_reaction_time, std_dev_reaction, error_rate, wpm, arithmetic_accuracy]
        # Classes: 0=Low Risk, 1=High Risk ADHD, 2=High Risk Dyslexia, 3=High Risk Dyscalculia
        
        print("Training synthetic model...")
        X_adhd = np.random.normal(loc=[0.8, 0.4, 0.3, 120, 0.9], scale=0.1, size=(50, 5))
        y_adhd = np.full(50, 1) # ADHD
        
        X_dyslexia = np.random.normal(loc=[0.5, 0.1, 0.1, 60, 0.9], scale=0.1, size=(50, 5))
        y_dyslexia = np.full(50, 2) # Dyslexia
        
        X_normal = np.random.normal(loc=[0.4, 0.1, 0.05, 150, 0.95], scale=0.1, size=(50, 5))
        y_normal = np.full(50, 0) # Normal
        
        X = np.vstack([X_adhd, X_dyslexia, X_normal])
        y = np.concatenate([y_adhd, y_dyslexia, y_normal])
        
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.model.fit(X, y)
        joblib.dump(self.model, MODEL_PATH)
        print("Synthetic model trained and saved.")

    def analyze_session(self, metrics: dict):
        """
        Analyze game metrics and return risk profile.
        Expected metrics: {'reaction_time': float, 'variance': float, 'errors': float, 'wpm': float, 'math_acc': float}
        """
        if not self.model:
            self.load_model()
            
        # Extract features (ensure order matches training)
        features = [
            metrics.get("reaction_time", 0.5), # Default values if missing
            metrics.get("variance", 0.1),
            metrics.get("errors", 0.0),
            metrics.get("wpm", 100),
            metrics.get("math_acc", 0.9)
        ]
        
        features_array = np.array([features])
        prediction = self.model.predict(features_array)[0]
        probs = self.model.predict_proba(features_array)[0]
        
        # Map class indices to labels
        labels = ["Low Risk", "Possible ADHD", "Possible Dyslexia", "Possible Dyscalculia"]
        
        # Handle cases where probs might not have all classes (if synthetic data is small)
        # We'll just return the max prob class
        result_label = labels[int(prediction)] if int(prediction) < len(labels) else "Unknown"

        return {
            "prediction_code": int(prediction),
            "prediction_label": result_label,
            "confidence": float(max(probs))
        }

ml_engine = MLEngine()
