from django.db import models
from django.contrib.auth.models import User

class Fund(models.Model):
    name = models.CharField(max_length=255)
    sponsor = models.CharField(max_length=255)
    inception_year = models.CharField(max_length=4)
    # Add more fields as needed

    def __str__(self):
        return self.name

class PDFUpload(models.Model):
    fund = models.ForeignKey(Fund, on_delete=models.CASCADE, null=True, blank=True)
    pdf_file = models.FileField(upload_to='pdfs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class ExtractedField(models.Model):
    fund = models.ForeignKey(Fund, on_delete=models.CASCADE)
    field_name = models.CharField(max_length=255)
    value = models.TextField()
    confirmed = models.BooleanField(default=False)
    confirmed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    last_edited = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.fund.name} - {self.field_name}"
