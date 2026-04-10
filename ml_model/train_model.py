import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, r2_score, mean_absolute_error
import joblib
import os

# Ensure directory exists
os.makedirs('ml_model', exist_ok=True)
os.makedirs('data', exist_ok=True)

def generate_complex_data(n_samples=10000):
    np.random.seed(42)
    # Base features
    temp = np.random.normal(75, 12, n_samples)
    vibration = np.random.normal(0.6, 0.3, n_samples)
    pressure = np.random.normal(110, 20, n_samples)
    hours = np.random.uniform(500, 8000, n_samples)
    
    # Interaction terms and non-linear effects
    # e.g., high pressure + high temp is much more dangerous than either alone
    stress_factor = (temp/100 * 0.2) + (vibration * 0.3) + (pressure/200 * 0.1) + (hours/10000 * 0.2)
    interaction = (temp > 85).astype(int) * (pressure > 130).astype(int) * 0.2
    
    final_score = stress_factor + interaction + np.random.normal(0, 0.05, n_samples)
    
    # Failure classification (threshold based on complex score)
    failure = (final_score > 0.65).astype(int)
    
    # RUL calculation: exponentially decaying health
    # RUL is 0 if failure occurred, else it's a function of remaining health
    rul_base = 10000 * np.exp(-1.5 * final_score)
    rul = np.maximum(0, rul_base + np.random.normal(0, 100, n_samples))
    n_failed = np.sum(failure)
    if n_failed > 0:
        rul[failure == 1] = np.random.uniform(0, 200, n_failed) # Near zero if failed
    
    df = pd.DataFrame({
        'temperature': temp,
        'vibration': vibration,
        'pressure': pressure,
        'hours': hours,
        'failure': failure,
        'rul': rul
    })
    return df

def train_and_verify():
    print("--- TITANIUM AI // ANALYTICS_UPLINK ---")
    print("Generating High-Fidelity Synthetic Dataset (10,000 samples)...")
    df = generate_complex_data()
    df.to_csv('data/sample_sensor_data.csv', index=False)
    
    X = df[['temperature', 'vibration', 'pressure', 'hours']]
    y_fail = df['failure']
    y_rul = df['rul']
    
    X_train, X_test, y_fail_train, y_fail_test, y_rul_train, y_rul_test = train_test_split(
        X, y_fail, y_rul, test_size=0.2, random_state=42
    )
    
    # Regression split needs separate handling in some setups, but here we just use the same split indices
    
    # 1. Train Failure Classifier
    print("Training High-Accuracy Failure Classifier [RandomForest]...")
    clf = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42)
    clf.fit(X_train, y_fail_train)
    
    # Verify Classifier
    y_fail_pred = clf.predict(X_test)
    acc = accuracy_score(y_fail_test, y_fail_pred)
    print(f"Verified Classifier Accuracy: {acc*100:.2f}%")
    joblib.dump(clf, 'ml_model/failure_model.pkl')
    
    # 2. Train RUL Regressor
    print("Training Precision RUL Regressor [RandomForest]...")
    reg = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=42)
    reg.fit(X_train, y_rul_train)
    
    # Verify Regressor
    y_rul_pred = reg.predict(X_test)
    r2 = r2_score(y_rul_test, y_rul_pred)
    mae = mean_absolute_error(y_rul_test, y_rul_pred)
    print(f"Verified RUL R2 Score: {r2:.4f}")
    print(f"Verified RUL MAE: {mae:.2f} hours")
    joblib.dump(reg, 'ml_model/rul_model.pkl')
    
    print("--- UPLINK_CORE_STABLE // MODELS_READY ---")

if __name__ == "__main__":
    train_and_verify()
