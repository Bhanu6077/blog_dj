from django.shortcuts import render
from django.http import HttpResponse

# Create your views here

def home(request):
    return render(request, "index.html")

def export_pdf(request):
    if request.method == "POST":
        return HttpResponse("PDF route working 🚀")
    return HttpResponse("Only POST allowed")

def export_docx(request):
    if request.method == "POST":
        return HttpResponse("DOCX route working 🚀")
    return HttpResponse("Only POST allowed")