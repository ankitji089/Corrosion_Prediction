from django.contrib import admin
from django.urls import path
from Prediction import views
from django.urls import path

admin.site.site_header = "Prediction Admin"
admin.site.site_title = "Prediction Admin Portal"
admin.site.index_title = "Welcome to Corrosion Prediction"

urlpatterns = [
    path("",views.index,name='Home'),
    path("graph/",views.graph,name='graph'),
    path("alerts/",views.alerts,name='alerts'),
    path("report/",views.report,name='report'),  
    path("contact/",views.contact,name='contact'),
]