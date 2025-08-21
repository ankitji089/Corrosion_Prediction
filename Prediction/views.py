from django.shortcuts import render, HttpResponse
from datetime import datetime
from Prediction.models import Contact, SensorData
from django.contrib import messages
import os
from django.conf import settings
from Prediction.LSTM_Model.utils.pdf_parser import extract_predicted_rate_from_pdf
from Prediction.LSTM_Model.utils.generate_graph import generate_all_graphs

# Create your views here.
def get_latest_pdf_path():
    folder = r"D:\IOCL_Project\Corrosion_Prediction\static"
    files = [f for f in os.listdir(folder) if f.endswith(".pdf")]
    files.sort(reverse=True)
    return os.path.join(folder, files[0]) if files else None

def index(request):
    # Always fetch the latest row first
    latest_data = SensorData.objects.order_by('-timestamp').first()
    avg_corrosion_rate = None

    # Try to get prediction from DB or PDF
    if latest_data and latest_data.predicted_corrosion is not None:
        avg_corrosion_rate = latest_data.predicted_corrosion
    else:
        pdf_path = get_latest_pdf_path()
        try:
            avg_corrosion_rate = extract_predicted_rate_from_pdf(pdf_path) if pdf_path else None
            if avg_corrosion_rate is not None:
                if latest_data:  # update the existing row
                    latest_data.predicted_corrosion = avg_corrosion_rate
                    latest_data.save()
                else:  # create new row if DB empty
                    SensorData.objects.create(predicted_corrosion=avg_corrosion_rate)
        except Exception as e:
            print("PDF extraction error:", e)
            avg_corrosion_rate = None

    # Get latest PDF metadata for display
    pdf_dir = os.path.join(settings.BASE_DIR, 'static')
    if not os.path.exists(pdf_dir):
        os.makedirs(pdf_dir)

    pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]
    pdf_files.sort(key=lambda x: os.path.getmtime(os.path.join(pdf_dir, x)), reverse=True)
    latest_pdf = pdf_files[0] if pdf_files else None

    last_updated = (
        datetime.fromtimestamp(os.path.getmtime(os.path.join(pdf_dir, latest_pdf)))
        .strftime('%Y-%m-%d %H:%M:%S')
        if latest_pdf else None
    )

    return render(request, 'index.html', {
        "data": latest_data,
        "last_updated": last_updated,
        "avg_corrosion_rate": avg_corrosion_rate or "N/A"
    })


def graph(request):
    graph_paths = generate_all_graphs()
    return render(request,'graph.html', {'graphs': graph_paths})

def alerts(request):
    return render(request,'alerts.html')

def report(request):
    pdf_dir = os.path.join(settings.BASE_DIR, 'static')
    if not os.path.exists(pdf_dir):
        os.makedirs(pdf_dir)
    pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]
    if pdf_files:
        pdf_files.sort(key=lambda x: os.path.getmtime(os.path.join(pdf_dir, x)), reverse=True)
        latest_pdf = pdf_files[0]
        last_updated = datetime.fromtimestamp(
            os.path.getmtime(os.path.join(pdf_dir, latest_pdf))
        ).strftime('%Y-%m-%d %H:%M:%S')
    else:
        latest_pdf = None
        last_updated = None
    return render(request, 'reports.html', {
        'latest_pdf': latest_pdf,
        'last_updated': last_updated
    })

def contact(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        
        contact = Contact(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            email=email,
            subject=subject,
            date=datetime.today()
        )
        contact.save()
        messages.success(request, "Your message has been sent. Our team will contact you soon.")
    return render(request, "contact.html")