import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

def generate_synthetic_data(samples=1000):
    np.random.seed(42)
    
    # Features: Temp, Vibration, Pressure, Usage Hours
    temp = np.random.normal(70, 10, samples)
    vibration = np.random.normal(0.5, 0.2, samples)
    pressure = np.random.normal(100, 15, samples)
    usage_hours = np.random.uniform(0, 5000, samples)
    
    # Failure logic (synthetic)
    # High temp + high vibration increases failure probability
    failure_score = (temp - 70)/20 + (vibration - 0.5)/0.4 + (pressure - 100)/30 + (usage_hours/5000)
    failure_prob = 1 / (1 + np.exp(-failure_score))
    
    failure = (failure_prob > 0.7).astype(int)
    
    # RUL calculation: Inverse of failure prob with some noise
    rul = (1 - failure_prob) * 1000 + np.random.normal(0, 50, samples)
    rul[rul < 0] = 0
    
    df = pd.DataFrame({
        'temperature': temp,
        'vibration': vibration,
        'pressure': pressure,
        'usage_hours': usage_hours,
        'failure': failure,
        'rul': rul
    })
    
    return df

def train_models():
    print("Generating synthetic data...")
    df = generate_synthetic_data()
    
    X = df[['temperature', 'vibration', 'pressure', 'usage_hours']]
    y_fail = df['failure']
    y_rul = df['rul']
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train failure classifier
    print("Training failure classifier...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_scaled, y_fail)
    
    # Train RUL regressor
    print("Training RUL regressor...")
    reg = RandomForestRegressor(n_estimators=100, random_state=42)
    reg.fit(X_scaled, y_rul)
    
    # Save artifacts
    print("Saving models...")
    os.makedirs('mlmodel', exist_ok=True)
    joblib.dump(clf, 'mlmodel/failure_model.joblib')
    joblib.dump(reg, 'mlmodel/rul_model.joblib')
    joblib.dump(scaler, 'mlmodel/scaler.joblib')
    
    # Save sample CSV for admin upload testing
    df.drop(columns=['failure', 'rul']).head(50).to_csv('mlmodel/sample_sensor_data.csv', index=False)
    
    print("Success! Models and sample data saved.")

if __name__ == "__main__":
    train_models()
