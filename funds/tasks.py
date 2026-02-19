from celery import shared_task
from .ml_extractor import extract_fields_from_pdf
from .models import PDFUpload, Fund, ExtractedField
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def run_extraction_task(pdf_upload_id, admin_email):
    pdf_upload = PDFUpload.objects.get(id=pdf_upload_id)
    extracted = extract_fields_from_pdf(pdf_upload.pdf_file.path)
    # Extract or create fund by fund name from ML
    fund_name_val = extracted.get("Fund Name", {})
    fund_name = (
        fund_name_val.get("answer")
        if isinstance(fund_name_val, dict) and "answer" in fund_name_val
        else fund_name_val
    )
    if not fund_name:
        fund_name = "Unknown Fund"
    fund, _ = Fund.objects.get_or_create(name=fund_name)
    pdf_upload.fund = fund
    pdf_upload.save()
    for field_name, value in extracted.items():
        # Use value["answer"] if it's a dict, else just value
        val = value.get("answer") if isinstance(value, dict) and "answer" in value else value
        # Update existing field or create new one (for re-extraction support)
        ExtractedField.objects.update_or_create(
            fund=fund,
            field_name=field_name,
            defaults={'value': val}
        )
    # Email notification (only if email is configured)
    if admin_email and settings.DEFAULT_FROM_EMAIL:
        try:
            send_mail(
                subject="Extraction Complete",
                message=f"Extraction complete for {fund_name}.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[admin_email]
            )
        except Exception as e:
            print(f"Failed to send email: {e}")
    return True
