import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from typing import Dict, Tuple

class FailurePredictor:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
        self._train_model()
    
    def _generate_training_data(self, n_samples: int = 1000) -> pd.DataFrame:
        """Generate synthetic training data for failure prediction."""
        np.random.seed(42)
        
        # Features
        operating_hours = np.random.randint(0, 50000, n_samples)
        age_years = np.random.randint(0, 20, n_samples)
        avg_temperature = np.random.normal(75, 15, n_samples)
        avg_vibration = np.random.normal(0.5, 0.2, n_samples)
        maintenance_count = np.random.randint(0, 50, n_samples)
        days_since_maintenance = np.random.randint(0, 365, n_samples)
        
        # Target: Failure (1) or No Failure (0)
        # Higher risk with: high hours, old age, high temp, high vibration, low maintenance, long time since maintenance
        failure_risk = (
            (operating_hours / 50000) * 0.25 +
            (age_years / 20) * 0.2 +
            (np.clip(avg_temperature - 75, 0, 50) / 50) * 0.2 +
            (np.clip(avg_vibration - 0.5, 0, 1) / 1) * 0.15 +
            (1 - maintenance_count / 50) * 0.1 +
            (days_since_maintenance / 365) * 0.1
        )
        
        # Add noise and threshold
        failure_risk += np.random.normal(0, 0.1, n_samples)
        failure = (failure_risk > 0.6).astype(int)
        
        df = pd.DataFrame({
            'operating_hours': operating_hours,
            'age_years': age_years,
            'avg_temperature': avg_temperature,
            'avg_vibration': avg_vibration,
            'maintenance_count': maintenance_count,
            'days_since_maintenance': days_since_maintenance,
            'failure': failure
        })
        
        return df
    
    def _train_model(self):
        """Train the failure prediction model."""
        # Generate training data
        df = self._generate_training_data()
        
        # Split features and target
        X = df.drop('failure', axis=1)
        y = df['failure']
        
        # Train
        self.model.fit(X, y)
        self.is_trained = True
    
    def predict_failure(self, asset_data: Dict) -> Tuple[float, str]:
        """
        Predict probability of failure for an asset.
        
        Args:
            asset_data: Dict with asset features
        
        Returns:
            Tuple of (failure_probability, risk_level)
        """
        if not self.is_trained:
            raise ValueError("Model not trained")
        
        # Prepare features
        features = np.array([[
            asset_data['operating_hours'],
            asset_data['age_years'],
            asset_data['avg_temperature'],
            asset_data['avg_vibration'],
            asset_data['maintenance_count'],
            asset_data['days_since_maintenance']
        ]])
        
        # Predict probability
        prob = self.model.predict_proba(features)[0][1]  # Probability of failure
        
        # Determine risk level
        if prob >= 0.75:
            risk_level = "Critical"
        elif prob >= 0.50:
            risk_level = "High"
        elif prob >= 0.25:
            risk_level = "Medium"
        else:
            risk_level = "Low"
        
        return prob, risk_level

# Global predictor instance
failure_predictor = FailurePredictor()
