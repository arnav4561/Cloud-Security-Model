# train_models.py

import numpy as np
from sklearn.linear_model import LogisticRegression
import joblib # A tool for saving and loading Python objects

def train_and_save_models():
    """
    Trains a separate, simple logistic regression model for each role
    and saves them to disk.
    """
    print("🚀 Training HE-Friendly Logistic Regression models...")
    
    # We no longer need the anomaly_models dictionary here
    ROLES = ['guest', 'patient', 'doctor', 'admin']

    for role in ROLES:
        np.random.seed(42)
        
        # --- Generate Realistic Training Data ---
        # (This is the same data generation logic as before)
        if role == 'doctor':
            normal_hours = np.random.normal(loc=13, scale=3, size=300).astype(int) % 24
            normal_days = np.random.randint(0, 5, 300)
        elif role == 'patient':
            normal_hours = np.random.normal(loc=19, scale=5, size=300).astype(int) % 24
            normal_days = np.random.randint(0, 7, 300)
        else: # guest, admin
            normal_hours = np.random.randint(0, 24, 300)
            normal_days = np.random.randint(0, 7, 300)
        
        normal_sizes = np.random.randint(1, 1000, 300)
        
        # Create a "normal" dataset
        X_normal = np.vstack([normal_hours, normal_days, normal_sizes]).T
        y_normal = np.zeros(len(X_normal)) # Label all as 0 (not an anomaly)

        # --- Generate Anomalous Data ---
        # Create a small set of "abnormal" data for the model to learn from
        abnormal_hours = np.array([2, 3, 4, 22, 23]) # Late night/early morning
        abnormal_days = np.random.randint(0, 7, 5)
        abnormal_sizes = np.random.randint(2000, 5000, 5) # Unusually large files
        X_abnormal = np.vstack([abnormal_hours, abnormal_days, abnormal_sizes]).T
        y_abnormal = np.ones(len(X_abnormal)) # Label all as 1 (anomaly)

        # Combine the datasets
        X_train = np.concatenate([X_normal, X_abnormal])
        y_train = np.concatenate([y_normal, y_abnormal])
        
        # Create and train the Logistic Regression model
        model = LogisticRegression(random_state=42)
        model.fit(X_train, y_train)
        
        # Save the trained model to a file
        filename = f"model_{role}.joblib"
        joblib.dump(model, filename)
        print(f"✅ Model for role '{role}' trained and saved to '{filename}'.")

if __name__ == "__main__":
    train_and_save_models()