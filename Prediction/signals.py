from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import SensorData
import os
import pandas as pd
import joblib
from tensorflow.keras.models import load_model
from fpdf import FPDF
from datetime import datetime

# === Paths ===
MODEL_DIR = "D:/IOCL_Project/Corrosion_Prediction/Prediction/LSTM_Model/model"
STATIC_DIR = "D:/IOCL_Project/Corrosion_Prediction/static"
os.makedirs(STATIC_DIR, exist_ok=True)

# === Load model and scalers once ===
model_filename = "lstm_model_20250820_1423.keras"
input_scaler_filename = "scaler_20250820_1423.save"
output_scaler_filename = "output_scaler_20250820_1423.save"

model_path = os.path.join(MODEL_DIR, model_filename)
input_scaler_path = os.path.join(MODEL_DIR, input_scaler_filename)
output_scaler_path = os.path.join(MODEL_DIR, output_scaler_filename)

model = load_model(model_path)
input_scaler = joblib.load(input_scaler_path)
output_scaler = joblib.load(output_scaler_path)

# === Signal handler ===
@receiver(post_save, sender=SensorData)
def generate_pdf_report(sender, instance, created, **kwargs):
    if created:  # Only when a new sensor entry is created
        # Prepare input data for LSTM
        input_data = {
            'Temperature (Â°C)': instance.temperature,
            'Humidity (%)': instance.humidity,
            'pH': instance.ph,
            'SOx / H2S levels (ppm)': instance.sox_h2s,
            'Flow Rate (mÂ³/h)': instance.flow_rate,
            'Material Type': int(instance.material_type),  # make sure encoding matches training
            'Coating Status': int(instance.coating)        # make sure encoding matches training
        }
        
        df_input = pd.DataFrame([input_data])
        X_scaled = input_scaler.transform(df_input)
        X_lstm = X_scaled.reshape((1, 1, 7))
        
        # Predict corrosion
        y_scaled = model.predict(X_lstm)
        y_pred = output_scaler.inverse_transform(y_scaled)
        corrosion_rate = float(y_pred[0][0])
        
        # Generate PDF
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = os.path.join(STATIC_DIR, f"corrosion_report_{timestamp}.pdf")
        
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Corrosion Prediction Report", ln=True, align='C')
        pdf.ln(10)
        pdf.cell(200, 10, txt=f"Report Timestamp: {timestamp}", ln=True)
        
        pdf.ln(5)
        pdf.cell(200, 10, txt="Input Parameters:", ln=True)
        for key, value in input_data.items():
            pdf.cell(200, 10, txt=f"{key}: {value}", ln=True)
        
        pdf.ln(10)
        pdf.set_font("Arial", 'B', size=12)
        pdf.cell(200, 10, txt=f"Predicted Corrosion Rate: {corrosion_rate:.4f} mm/year", ln=True)
        
        pdf.ln(10)
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Model Metadata:", ln=True)
        pdf.cell(200, 10, txt=f"Model File: {model_filename}", ln=True)
        pdf.cell(200, 10, txt=f"Input Scaler: {input_scaler_filename}", ln=True)
        pdf.cell(200, 10, txt=f"Output Scaler: {output_scaler_filename}", ln=True)
        
        pdf.output(pdf_path)
        print(f"✅ Report automatically generated: {pdf_path}")
