import os
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from tensorflow.keras.models import load_model
from fpdf import FPDF
import django

# === Django setup ===
import sys
# Add the Django project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Corrosion_Prediction.settings')
# Initialize Django
django.setup()


from Prediction.models import SensorData  # Replace with your app name

# === Paths ===
MODEL_DIR = "D:/IOCL_Project/Corrosion_Prediction/Prediction/LSTM_Model/model"
STATIC_DIR = "D:/IOCL_Project/Corrosion_Prediction/static"
os.makedirs(STATIC_DIR, exist_ok=True)

# === Load model and scalers ===
model_filename = "lstm_model_20250820_1423.keras"
input_scaler_filename = "scaler_20250820_1423.save"
output_scaler_filename = "output_scaler_20250820_1423.save"

model_path = os.path.join(MODEL_DIR, model_filename)
input_scaler_path = os.path.join(MODEL_DIR, input_scaler_filename)
output_scaler_path = os.path.join(MODEL_DIR, output_scaler_filename)

model = load_model(model_path)
input_scaler = joblib.load(input_scaler_path)
output_scaler = joblib.load(output_scaler_path)

# === Fetch latest sensor data from DB ===
latest_entry = SensorData.objects.latest('timestamp')

# Map DB fields to model feature names
input_data = {
    'Temperature (Â°C)': latest_entry.temperature,
    'Humidity (%)': latest_entry.humidity,
    'pH': latest_entry.ph,
    'SOx / H2S levels (ppm)': latest_entry.sox_h2s,
    'Flow Rate (mÂ³/h)': latest_entry.flow_rate,
    'Material Type': int(latest_entry.material_type),  # Make sure numeric encoding matches training
    'Coating Status': int(latest_entry.coating)        # Make sure numeric encoding matches training
}

df_input = pd.DataFrame([input_data])

# === Scale & reshape for LSTM ===
X_scaled = input_scaler.transform(df_input)
X_lstm = X_scaled.reshape((1, 1, 7))  # (samples, timesteps, features)

# === Predict corrosion rate ===
y_scaled = model.predict(X_lstm)
y_pred = output_scaler.inverse_transform(y_scaled)
corrosion_rate = float(y_pred[0][0])

# === Generate PDF report ===
timestamp = datetime.now().strftime("%Y%m%d_%H%M")
pdf_path = os.path.join(STATIC_DIR, f"corrosion_report_{timestamp}.pdf")

pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

# Title and Timestamp
pdf.cell(200, 10, txt="Corrosion Prediction Report", ln=True, align='C')
pdf.ln(10)
pdf.cell(200, 10, txt=f"Report Timestamp: {timestamp}", ln=True)

# Input Summary
pdf.ln(5)
pdf.cell(200, 10, txt="Input Parameters:", ln=True)
for key, value in input_data.items():
    pdf.cell(200, 10, txt=f"{key}: {value}", ln=True)

# Prediction
pdf.ln(10)
pdf.set_font("Arial", 'B', size=12)
pdf.cell(200, 10, txt=f"Predicted Corrosion Rate: {corrosion_rate:.4f} mm/year", ln=True)

# Model Metadata
pdf.ln(10)
pdf.set_font("Arial", size=12)
pdf.cell(200, 10, txt="Model Metadata:", ln=True)
pdf.cell(200, 10, txt=f"Model File: {model_filename}", ln=True)
pdf.cell(200, 10, txt=f"Input Scaler: {input_scaler_filename}", ln=True)
pdf.cell(200, 10, txt=f"Output Scaler: {output_scaler_filename}", ln=True)

# Save PDF
pdf.output(pdf_path)
print(f"✅ Report saved to: {pdf_path}")
