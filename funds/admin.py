from django.contrib import admin
from django import forms
from .models import Fund, PDFUpload, ExtractedField

class PDFUploadForm(forms.ModelForm):
    class Meta:
        model = PDFUpload
        fields = ['pdf_file']  # Only the PDF file field is shown to user

@admin.register(Fund)
class FundAdmin(admin.ModelAdmin):
    list_display = ('name', 'sponsor', 'inception_year')
    search_fields = ('name', 'sponsor')

@admin.register(PDFUpload)
class PDFUploadAdmin(admin.ModelAdmin):
    form = PDFUploadForm
    list_display = ('fund', 'pdf_file', 'uploaded_at')
    list_filter = ('uploaded_at',)

@admin.register(ExtractedField)
class ExtractedFieldAdmin(admin.ModelAdmin):
    list_display = ('fund', 'field_name', 'value', 'confirmed', 'last_edited')
    list_filter = ('confirmed', 'field_name', 'last_edited')
    search_fields = ('fund__name', 'field_name', 'value')
