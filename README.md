🧪 Corrosion Prediction & Monitoring System
A production-grade, ML-powered dashboard for predicting corrosion levels from live sensor data. Built with Django, LSTM models, and automated reporting workflows, this system empowers users with real-time insights, scheduled diagnostics, and downloadable PDF summaries.

🚀 Features
- Live Sensor Integration: Pulls real-time data for prediction and monitoring.
- LSTM-Based Prediction: Time-series model trained on numeric-only features for reliability and reproducibility.
- Automated PDF Reports: Timestamped summaries with input metadata, prediction results, and model diagnostics.
- User Triggers: Manual and scheduled workflows for report generation.
- Dashboard UI: Django-powered interface with Bootstrap styling for clarity and usability.
- Robust Error Handling: Self-aware backend with folder creation, validation checks, and logging.

🧠 Model Architecture
- Model Type: LSTM (Long Short-Term Memory)
- Input: Numeric features from live sensors or CSV uploads
- Output: Corrosion level predictions with confidence scores
- Format: Saved in .keras for future-proof deployment

📦 Tech Stack
| Layer | Tools & Frameworks | 
| Backend | Python, Django, Pandas, NumPy | 
| ML Model | TensorFlow/Keras (LSTM) | 
| Frontend | HTML, CSS, Bootstrap | 
| Reporting | ReportLab / FPDF for PDF generation | 
| Automation | Cron jobs / Celery (optional) | 
| Versioning | Git, GitHub | 




