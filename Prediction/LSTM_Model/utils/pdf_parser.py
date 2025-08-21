import fitz  # PyMuPDF
import re

def extract_predicted_rate_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()

    match = re.search(r"Predicted Corrosion Rate:\s*([\d.]+)", text)
    return float(match.group(1)) if match else None