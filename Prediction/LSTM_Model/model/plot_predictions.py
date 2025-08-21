import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model

# === Load model and scaler ===
model = load_model('Prediction/LSTM_Model/model/corrosion_model.keras')
scaler = joblib.load('Prediction/LSTM_Model/model/scaler.save')

# === Load test data ===
df = pd.read_excel('Prediction/LSTM_Model/data/Timestamp_Dataset.xlsx')  # Use your actual data file
values = df[['Corrosion Rate (mm/year)']].values

# === Scale and reshape ===
scaled = scaler.transform(values)
X = []
time_steps = 10  # same as used during training
for i in range(time_steps, len(scaled)):
    X.append(scaled[i-time_steps:i])
X = np.array(X)

# === Predict ===
y_pred_scaled = model.predict(X)
y_pred = scaler.inverse_transform(y_pred_scaled)

# === Actual values (aligned with prediction range) ===
y_actual = values[time_steps:]

# === Plot ===
plt.figure(figsize=(10, 6))
plt.plot(y_actual, label='Actual', color='blue')
plt.plot(y_pred, label='Predicted', color='orange', linestyle='--')
plt.title('Actual vs Predicted Corrosion Rate')
plt.xlabel('Time Step')
plt.ylabel('Corrosion Rate (mm/year)')
plt.legend()
plt.grid(True)
plt.tight_layout()

# === Save to static folder ===
plt.savefig('Prediction/static/model/actual_vs_predicted.png')
print("✅ Plot saved to: Corrosion_Prediction/static/model/actual_vs_predicted.png")