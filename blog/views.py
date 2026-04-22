from django.shortcuts import render
from django.http import FileResponse, HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from docx import Document
from docx.shared import Inches
from PIL import Image as PILImage, ImageDraw
import os

# ensure temp folder
os.makedirs("temp", exist_ok=True)


def home(request):
    return render(request, "index.html")


# ---- HERO IMAGE PROCESS ----
def process_hero_image(input_path, output_path):
    img = PILImage.open(input_path).convert("RGB")

    width, height = img.size
    target_ratio = 16 / 6
    new_height = int(width / target_ratio)

    if new_height < height:
        top = (height - new_height) // 2
        bottom = top + new_height
        img = img.crop((0, top, width, bottom))
    else:
        new_width = int(height * target_ratio)
        left = (width - new_width) // 2
        right = left + new_width
        img = img.crop((left, 0, right, height))

    img = img.resize((1000, 375))

    radius = 30
    mask = PILImage.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), img.size], radius=radius, fill=255)

    img.putalpha(mask)

    bg = PILImage.new("RGB", img.size, (255, 255, 255))
    bg.paste(img, mask=img.split()[3])

    bg.save(output_path)
    return output_path


# -------- PDF --------
def export_pdf(request):
    if request.method == "POST":

        title = request.POST.get("title")
        desc = request.POST.get("description")
        hero = request.FILES.get("hero")

        doc = SimpleDocTemplate("blog.pdf")
        elements = []

        title_style = ParagraphStyle(name='Title', fontSize=26)
        content_style = ParagraphStyle(name='Content', fontSize=12)

        if hero:
            original = f"temp/{hero.name}"
            processed = f"temp/pro_{hero.name}"

            with open(original, "wb+") as f:
                for chunk in hero.chunks():
                    f.write(chunk)

            process_hero_image(original, processed)

            elements.append(Image(processed, width=500, height=190))
            elements.append(Spacer(1, 20))

        elements.append(Paragraph(title, title_style))
        elements.append(Paragraph(desc, content_style))

        doc.build(elements)

        return FileResponse(open("blog.pdf", "rb"), as_attachment=True)

    return HttpResponse("Only POST allowed")


# -------- DOCX --------
def export_docx(request):
    if request.method == "POST":

        doc = Document()

        title = request.POST.get("title")
        desc = request.POST.get("description")
        hero = request.FILES.get("hero")

        if hero:
            original = f"temp/{hero.name}"
            processed = f"temp/pro_{hero.name}"

            with open(original, "wb+") as f:
                for chunk in hero.chunks():
                    f.write(chunk)

            process_hero_image(original, processed)

            doc.add_picture(processed, width=Inches(6))

        doc.add_heading(title, 0)
        doc.add_paragraph(desc)

        doc.save("blog.docx")

        return FileResponse(open("blog.docx", "rb"), as_attachment=True)

    return HttpResponse("Only POST allowed")