import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from Prediction.models import SensorData
from django.conf import settings

GRAPH_DIR = os.path.join(settings.BASE_DIR, "static", "Graphs")

def generate_all_graphs():
    # Ensure graph directory exists
    if not os.path.exists(GRAPH_DIR):
        os.makedirs(GRAPH_DIR)

    # Fetch all sensor data
    data = list(SensorData.objects.all().values())
    if not data:
        return []  # no graphs if no data

    df = pd.DataFrame(data)

    saved_graphs = []

    # 1. Temperature vs Corrosion
    if "temperature" in df and "predicted_corrosion" in df:
        plt.figure()
        plt.scatter(df["temperature"], df["predicted_corrosion"], c="red")
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("Temperature vs Corrosion Rate")
        path = os.path.join(GRAPH_DIR, "temp_vs_corrosion.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/temp_vs_corrosion.png")

    # 2. Humidity vs Corrosion
    if "humidity" in df:
        plt.figure()
        plt.scatter(df["humidity"], df["predicted_corrosion"], c="blue")
        plt.xlabel("Humidity (%)")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("Humidity vs Corrosion Rate")
        path = os.path.join(GRAPH_DIR, "humidity_vs_corrosion.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/humidity_vs_corrosion.png")

    # 3. pH vs Corrosion
    if "ph" in df:
        plt.figure()
        plt.scatter(df["ph"], df["predicted_corrosion"], c="green")
        plt.xlabel("pH")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("pH vs Corrosion Rate")
        path = os.path.join(GRAPH_DIR, "ph_vs_corrosion.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/ph_vs_corrosion.png")

    # 4. SOx & H2S vs Corrosion
    if "sox_h2s" in df:
        plt.figure()
        plt.scatter(df["sox_h2s"], df["predicted_corrosion"], c="purple")
        plt.xlabel("SOx & H2S (ppm)")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("SOx & H2S vs Corrosion Rate")
        path = os.path.join(GRAPH_DIR, "sox_vs_corrosion.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/sox_vs_corrosion.png")

    # 5. Flow Rate vs Corrosion
    if "flow_rate" in df:
        plt.figure()
        plt.scatter(df["flow_rate"], df["predicted_corrosion"], c="orange")
        plt.xlabel("Flow Rate (L/min)")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("Flow Rate vs Corrosion Rate")
        path = os.path.join(GRAPH_DIR, "flow_vs_corrosion.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/flow_vs_corrosion.png")

    # 6. Comparison graph (Actual vs Predicted)
    if "id" in df:
        plt.figure()
        plt.plot(df["id"], df["predicted_corrosion"], marker="o", label="Predicted")
        plt.xlabel("Record ID")
        plt.ylabel("Corrosion Rate (mm/year)")
        plt.title("Corrosion Rate Comparison")
        plt.legend()
        path = os.path.join(GRAPH_DIR, "comparison.png")
        plt.savefig(path)
        plt.close()
        saved_graphs.append("Graphs/comparison.png")

    return saved_graphs
