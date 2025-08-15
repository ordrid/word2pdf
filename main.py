import os
import subprocess
from fastapi import FastAPI
from fastapi.responses import FileResponse
import pandas as pd
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
template_path = os.path.join(BASE_DIR, 'pow-template.docx')
logo_path = os.path.join(BASE_DIR, 'logo.jpg')

OUTPUT_DIR = os.path.join(BASE_DIR, 'generated_reports')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_template(path):
    from docx import Document
    doc = Document(path)
    core = doc.core_properties
    core.title = None
    core.subject = None
    core.creator = None
    core.keywords = None
    core.description = None
    doc.save(path)

def generate_docx_pdf():
    # Clean template once (optional)
    clean_template(template_path)

    todos_df = pd.DataFrame({
        'title': [
            'Purchase domain name',
            'Set up web hosting plan',
            'Install and configure WordPress',
            'Integrate payment gateway'
        ],
        'description': [
            'Register a .com domain for the new company website',
            'Buy a reliable web hosting service with SSL included',
            'Install WordPress and apply the chosen theme',
            'Set up PayPal and credit card payment options'
        ],
        'notes': [
            'Check availability of preferred domain before purchase',
            'Consider hosting provider with 99.9% uptime guarantee',
            'Install essential plugins: SEO, security, and backup',
            'Test transactions in sandbox mode before going live'
        ]
    })

    doc = DocxTemplate(template_path)
    logo = InlineImage(doc, logo_path, width=Mm(30))

    project_info = {
        'project_name': 'E-Commerce Website Launch',
        'project_deadline': '2025-11-30',
        'person_in_charge': 'Maria Santos',
        'dedicated_budget': 250000.00,
        'todos': todos_df.to_dict(orient='records'),
        'logo': logo
    }

    doc.render(project_info)

    # Save DOCX
    docx_path = os.path.join(OUTPUT_DIR, 'output.docx')
    pdf_path = os.path.join(OUTPUT_DIR, 'output.pdf')

    doc.save(docx_path)

    # Convert DOCX to PDF using LibreOffice, output goes to OUTPUT_DIR
    subprocess.run([
        'soffice', '--headless', '--convert-to', 'pdf', docx_path, '--outdir', OUTPUT_DIR
    ], check=True)

    if not os.path.exists(pdf_path):
        raise RuntimeError(f"PDF not found at expected path: {pdf_path}")

    return pdf_path

@app.get("/generate-report", response_class=FileResponse)
async def generate_report():
    pdf_file_path = generate_docx_pdf()
    return FileResponse(
        pdf_file_path,
        media_type='application/pdf',
        filename='report.pdf',
        # optional: to force download in browsers
        # headers={"Content-Disposition": 'attachment; filename="report.pdf"'}
    )

