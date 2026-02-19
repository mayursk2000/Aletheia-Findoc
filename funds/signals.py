from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import PDFUpload
from .tasks import run_extraction_task

@receiver(post_save, sender=PDFUpload)
def run_extraction_on_pdf_upload(sender, instance, created, **kwargs):
    if created:
        # Use Celery task for async processing to avoid rate limits and blocking
        admin_email = "mayursk2000@gmail.com"
        run_extraction_task.delay(instance.id, admin_email)
