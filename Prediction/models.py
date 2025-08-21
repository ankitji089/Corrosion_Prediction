from django.db import models

class Contact(models.Model):
    first_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    email = models.EmailField()
    subject = models.TextField()
    date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}" 
    

class SensorData(models.Model):
    temperature = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)
    ph = models.FloatField(null=True, blank=True)
    sox_h2s = models.FloatField(null=True, blank=True)
    flow_rate = models.FloatField(null=True, blank=True) 
    material_type = models.CharField(max_length=100, null=True, blank=True)
    coating = models.CharField(max_length=100, null=True, blank=True)
    predicted_corrosion = models.FloatField(null=True, blank=True) 
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SensorData at {self.timestamp}"