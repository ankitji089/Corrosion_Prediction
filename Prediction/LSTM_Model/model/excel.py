import os
import pandas as pd
import joblib
import tensorflow as tf
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# === Paths ===
BASE_DIR = "D:/IOCL_Project/Corrosion_Prediction"
STATIC_DIR = os.path.join(BASE_DIR, "static")
MODEL_DIR = os.path.join(BASE_DIR, "Prediction", "LSTM_Model", "model")
EXCEL_PATH = os.path.join(STATIC_DIR, "Corrosion_data.xlsx")

# === Load Excel Data ===
df = pd.read_excel(EXCEL_PATH)

features = ["Temperature (Â°C)", "Humidity (%)", "pH", 
            "SOx / H2S levels (ppm)", "Flow Rate (mÂ³/h)", 
            "Material Type", "Coating Status"]
numeric_data = df[features].values

# === Load Model & Scalers ===
model = tf.keras.models.load_model(os.path.join(MODEL_DIR, "lstm_model_20250820_1423.keras"))
input_scaler = joblib.load(os.path.join(MODEL_DIR, "scaler_20250820_1423.save"))
output_scaler = joblib.load(os.path.join(MODEL_DIR, "output_scaler_20250820_1423.save"))

# === Preprocess & Predict ===
scaled_input = input_scaler.transform(numeric_data)

# Reshape: (samples, timesteps, features)
reshaped_input = scaled_input.reshape((scaled_input.shape[0], 1, scaled_input.shape[1]))

# Predict
predictions = model.predict(reshaped_input)

# Inverse scale to original Corrosion Rate values
final_output = output_scaler.inverse_transform(predictions)

# === Save PDF Report ===
timestamp = datetime.now().strftime("%Y%m%d_%H%M")
filename = f"corrosion_report_{timestamp}.pdf"
pdf_path = os.path.join(STATIC_DIR, filename)

c = canvas.Canvas(pdf_path, pagesize=A4)
c.setFont("Helvetica", 12)
c.drawString(50, 800, f"Corrosion Prediction Report — {timestamp}")
c.drawString(50, 780, f"Source File: Corrosion_data.xlsx")
c.drawString(50, 760, "Predicted Values:")

y = 740
for i, val in enumerate(final_output.flatten(), start=1):
    c.drawString(70, y, f"{i}. {val:.4f}")
    y -= 20
    if y < 50:
        c.showPage()
        y = 800

c.save()
print(f"✅ Report saved to: {pdf_path}")