import pandas as pd
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime

# === CONFIG ===
TIMESTEPS = 1
FEATURES = 7
EPOCHS = 50
BATCH_SIZE = 32
MODEL_DIR = "D:/IOCL_Project/Corrosion_Prediction/Prediction/LSTM_Model/model"
os.makedirs(MODEL_DIR, exist_ok=True)

material_map = {'Alloy': 0, 'Mild Steel': 1, 'Stainless Steel': 2}
coating_map = {'Protected': 0, 'Unprotected': 1}
expected_cols = ['Temperature (Â°C)', 'Humidity (%)', 'pH',
                 'SOx / H2S levels (ppm)', 'Flow Rate (mÂ³/h)',
                 'Material Type', 'Coating Status']

def load_data(csv_path):
    df = pd.read_excel(csv_path)
    df['Material Type'] = df['Material Type'].map(material_map)
    df['Coating Status'] = df['Coating Status'].map(coating_map)

    X = df[expected_cols]
    y = df['Corrosion Rate (mm/year)']

    # === Scale inputs ===
    input_scaler = StandardScaler()
    X_scaled = input_scaler.fit_transform(X)

    # === Scale target ===
    output_scaler = StandardScaler()
    y_scaled = output_scaler.fit_transform(y.values.reshape(-1, 1))

    # === Save scalers ===
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    input_scaler_path = os.path.join(MODEL_DIR, f"scaler_{timestamp}.save")
    output_scaler_path = os.path.join(MODEL_DIR, f"output_scaler_{timestamp}.save")
    joblib.dump(input_scaler, input_scaler_path)
    joblib.dump(output_scaler, output_scaler_path)
    print(f"✅ Input scaler saved to {input_scaler_path}")
    print(f"✅ Output scaler saved to {output_scaler_path}")

    return X_scaled, y_scaled, timestamp

def reshape_for_lstm(X):
    return X.reshape((X.shape[0], TIMESTEPS, FEATURES))

def build_model():
    model = Sequential()
    model.add(LSTM(64, input_shape=(TIMESTEPS, FEATURES), return_sequences=False))
    model.add(Dropout(0.2))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(1))
    model.compile(optimizer='adam', loss='mse')
    return model

def train_and_save(X, y, timestamp):
    X_lstm = reshape_for_lstm(X)
    X_train, X_val, y_train, y_val = train_test_split(X_lstm, y, test_size=0.2, random_state=42)

    model = build_model()
    early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

    history = model.fit(X_train, y_train,
                        validation_data=(X_val, y_val),
                        epochs=EPOCHS,
                        batch_size=BATCH_SIZE,
                        callbacks=[early_stop],
                        verbose=1)

    model_path = os.path.join(MODEL_DIR, f"lstm_model_{timestamp}.keras")
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")

    return model, history

if __name__ == "__main__":
    csv_path = "D:/IOCL_Project/Corrosion_Prediction/Prediction/LSTM_Model/data/Timestamp_Dataset.xlsx"
    X, y, timestamp = load_data(csv_path)
    model, history = train_and_save(X, y, timestamp)