import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime

# Define mappings for categorical values
material_map = {'Alloy': 0, 'Mild Steel': 1, 'Stainless Steel': 2}
coating_map = {'Protected': 0, 'Unprotected': 1}

def preprocess_data(df):
    """
    Preprocess input DataFrame:
    - Map categorical values to numeric codes
    - Scale all features
    - Return scaled numpy array
    """
    # Map categorical columns
    df['MaterialType'] = df['MaterialType'].map(material_map)
    df['CoatingStatus'] = df['CoatingStatus'].map(coating_map)

    # Ensure correct column order
    expected_cols = ['Temperature', 'Humidity', 'pH', 'SOx', 'FlowRate', 'MaterialType', 'CoatingStatus']
    df = df[expected_cols]

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)

    # Save scaler for future use
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    scaler_path = f"scaler_{timestamp}.save"
    joblib.dump(scaler, scaler_path)
    print(f"✅ Scaler saved to {scaler_path}")

    return X_scaled

def load_and_preprocess(csv_path):
    """
    Load CSV and preprocess it
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"❌ File not found: {csv_path}")

    df = pd.read_csv(csv_path)
    return preprocess_data(df)

if __name__ == "__main__":
    # Example usage
    input_csv = "sensor_data.csv"
    X_scaled = load_and_preprocess(input_csv)
    print("✅ Preprocessing complete. Scaled shape:", X_scaled.shape)