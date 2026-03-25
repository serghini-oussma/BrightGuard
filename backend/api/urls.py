from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('predict/', views.predict_view, name='predict'),
    path('export/', views.export_pdf_view, name='export_pdf'),
    path('analysis/<str:analysis_id>/', views.get_analysis_view, name='get_analysis'),
]
