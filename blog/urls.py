from django.urls import path
from . import views


urlpatterns = [
    path('',views.home),
    path('export-pdf/', views.export_pdf),
    path('export-docx/', views.export_docx),
]