from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import PDFUpload
from .forms import PDFUploadForm
from .tasks import run_extraction_task
from django.contrib.auth.decorators import login_required
from celery.result import AsyncResult
from django.shortcuts import render, get_object_or_404
from .models import Fund, ExtractedField
import re
import json

@login_required
def pdf_upload_view(request):
    if request.method == 'POST':
        form = PDFUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_upload = form.save()
            task = run_extraction_task.delay(pdf_upload.id, "mayursk2000@gmail.com")
            return render(request, 'funds/progress.html', {'task_id': task.id})
    else:
        form = PDFUploadForm()
    return render(request, 'funds/upload.html', {'form': form})

# AJAX endpoint for progress
def task_status(request, task_id):
    result = AsyncResult(task_id)
    return JsonResponse({'state': result.state})

# Progress page view
def progress_page(request, task_id, fund_id=None):
    """Render progress page for a task"""
    # fund_id can be passed as query parameter for re-extraction
    fund_id = request.GET.get('fund_id') or fund_id
    
    return render(request, 'funds/progress.html', {
        'task_id': task_id,
        'fund_id': fund_id
    })

def fund_summary(request):
    return render(request, 'funds/fund_summary.html')

@login_required
def fund_summary_table(request):
    funds = Fund.objects.all()
    table_data = []
    for fund in funds:
        fields = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
        table_data.append({
            'id': fund.id,
            'name': fund.name,
            # Use fields.get(...) if not in model
            'sponsor': getattr(fund, 'sponsor', None) or fields.get('Sponsor', ''),
            'year': getattr(fund, 'inception_year', None) or fields.get('Inception Year', ''),
            'returns': fields.get('Total Return', ''),
            'yield': fields.get('Annualized Distribution Rate', ''),
            'nav': fields.get('Net Asset Value', ''),
            'fee': fields.get('Management Fee', ''),
            'liquidity': fields.get('Liquidity', ''),
            'sector': fields.get('Sector Allocation', ''),
        })
    return render(request, 'funds/fund_summary.html', {'funds': table_data})

def parse_allocation(field):
    allocations = {}
    if not field:
        return allocations
    # Try splitting by newline first, else by comma
    parts = field.split('\n') if '\n' in field else field.split(',')
    for p in parts:
        p = p.strip()
        if ':' in p:
            key, val = p.split(':', 1)
        elif '=' in p:
            key, val = p.split('=', 1)
        else:
            continue
        percent = ''.join([c for c in val if c.isdigit() or c == '.' or c == '-'])
        try:
            allocations[key.strip()] = float(percent)
        except:
            pass
    allocations.pop('Total', None)
    return allocations


def sort_and_label_allocation(allocation_dict):
    # Remove 'Total', convert to (key, value) list
    items = [(k, float(v)) for k, v in allocation_dict.items() if k.lower() != 'total']
    # Sort by value (descending)
    items.sort(key=lambda x: x[1], reverse=True)
    # Format: ["Software and Services: 21.8%", ...], [21.8, ...]
    labels = [f"{k}: {v:.1f}%" for k, v in items]
    data = [v for k, v in items]
    return labels, data

@login_required
def fund_details(request, fund_id):
    fund = get_object_or_404(Fund, id=fund_id)
    extracted = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
    # Get the most recent PDF upload for this fund
    pdf_upload = PDFUpload.objects.filter(fund=fund).order_by('-uploaded_at').first()
    
    # Main "cards"
    cards = [
        {"label": "Total Return", "value": extracted.get("Total Return", ""), "sub": "Since inception", "color": "success"},
        {"label": "Distribution Yield", "value": extracted.get("Annualized Distribution Rate", ""), "sub": "Annual target", "color": "primary"},
        {"label": "Total NAV", "value": extracted.get("Net Asset Value", ""), "sub": "Assets under management", "color": "dark"},
        {"label": "Management Fee", "value": extracted.get("Management Fee", ""), "sub": "Annual fee", "color": "secondary"},
    ]
    card_fieldnames = {"Total Return", "Annualized Distribution Rate", "Net Asset Value", "Management Fee"}
    extra_fields = [
        (k, v) for k, v in extracted.items() if k not in card_fieldnames
    ]

    # Parse and sort allocations with percent in label
    sector_alloc = parse_allocation(extracted.get("Sector Allocation", ""))
    asset_alloc = parse_allocation(extracted.get("Asset Allocation", ""))
    sector_labels, sector_data = sort_and_label_allocation(sector_alloc)
    asset_labels, asset_data = sort_and_label_allocation(asset_alloc)

    context = {
        'fund': fund,
        'cards': cards,
        'extra_fields': extra_fields,
        'extracted': extracted,
        'sector_labels_json': json.dumps(sector_labels),
        'sector_data_json': json.dumps(sector_data),
        'asset_labels_json': json.dumps(asset_labels),
        'asset_data_json': json.dumps(asset_data),
        'pdf_upload_id': pdf_upload.id if pdf_upload else None,
    }
    return render(request, 'funds/fund_details.html', context)

@login_required
def re_extract_fund(request, fund_id):
    """Re-run extraction for an existing fund"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    fund = get_object_or_404(Fund, id=fund_id)
    pdf_upload = PDFUpload.objects.filter(fund=fund).order_by('-uploaded_at').first()
    if not pdf_upload:
        return JsonResponse({'error': 'No PDF found for this fund'}, status=400)
    
    # Delete existing extracted fields before re-extraction
    ExtractedField.objects.filter(fund=fund).delete()
    
    task = run_extraction_task.delay(pdf_upload.id, "mayursk2000@gmail.com")
    return JsonResponse({
        'task_id': task.id, 
        'message': 'Re-extraction started',
        'fund_id': fund_id,
        'redirect_url': f'/funds/progress/{task.id}/?fund_id={fund_id}'
    })

@login_required
def delete_fund(request, fund_id):
    """Delete a fund and all associated data"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    fund = get_object_or_404(Fund, id=fund_id)
    fund_name = fund.name
    
    # Delete associated data
    ExtractedField.objects.filter(fund=fund).delete()
    PDFUpload.objects.filter(fund=fund).delete()
    fund.delete()
    
    return JsonResponse({
        'message': f'Fund {fund_name} deleted successfully',
        'redirect_url': '/funds/results/'
    })

def home(request):
    # Example: pass a few funds to the homepage fund comparison table
    funds = Fund.objects.all()[:4]  # show a few only for the preview
    # You might want to annotate funds with sponsor, year, yield, fund_type, etc.
    fund_list = []
    for fund in funds:
        fields = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
        fund_list.append({
            'id': fund.id,
            'name': fund.name,
            'sponsor': fund.sponsor or fields.get('Sponsor', ''),
            'year': fund.inception_year or fields.get('Inception Year', ''),
            'yield': fields.get('Annualized Distribution Rate', ''),
            'fund_type': fields.get('Fund Type', ''),  # Or whatever type field you want
        })
    return render(request, 'funds/home.html', {'funds': fund_list})

@login_required
def dashboard(request):
    """Dashboard view - overview of all funds and metrics"""
    total_funds = Fund.objects.count()
    total_nav = 0
    funds = Fund.objects.all()
    
    # Calculate aggregate metrics
    for fund in funds:
        fields = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
        nav_str = fields.get('Net Asset Value', '').replace('$', '').replace(',', '')
        try:
            total_nav += float(nav_str) if nav_str else 0
        except:
            pass
    
    context = {
        'total_funds': total_funds,
        'total_nav': f"${total_nav:,.0f}" if total_nav > 0 else "N/A",
        'recent_funds': funds[:5],
    }
    return render(request, 'funds/dashboard.html', context)

@login_required
def portfolio(request):
    """My Portfolio view - user's selected/favorite funds"""
    # For now, show all funds (can be filtered by user preferences later)
    funds = Fund.objects.all()
    fund_list = []
    for fund in funds:
        fields = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
        fund_list.append({
            'id': fund.id,
            'name': fund.name,
            'sponsor': getattr(fund, 'sponsor', None) or fields.get('Sponsor', ''),
            'year': getattr(fund, 'inception_year', None) or fields.get('Inception Year', ''),
            'returns': fields.get('Total Return', ''),
            'yield': fields.get('Annualized Distribution Rate', ''),
            'nav': fields.get('Net Asset Value', ''),
            'fee': fields.get('Management Fee', ''),
        })
    return render(request, 'funds/portfolio.html', {'funds': fund_list})

@login_required
def top_funds(request):
    """Aletheia Top Funds - ranked by performance metrics"""
    funds = Fund.objects.all()
    fund_list = []
    for fund in funds:
        fields = {ef.field_name: ef.value for ef in ExtractedField.objects.filter(fund=fund)}
        returns_str = fields.get('Total Return', '').replace('%', '')
        try:
            returns_val = float(returns_str) if returns_str else 0
        except:
            returns_val = 0
        
        fund_list.append({
            'id': fund.id,
            'name': fund.name,
            'sponsor': getattr(fund, 'sponsor', None) or fields.get('Sponsor', ''),
            'returns': fields.get('Total Return', ''),
            'returns_val': returns_val,  # For sorting
            'yield': fields.get('Annualized Distribution Rate', ''),
            'nav': fields.get('Net Asset Value', ''),
        })
    
    # Sort by returns (descending)
    fund_list.sort(key=lambda x: x['returns_val'], reverse=True)
    
    return render(request, 'funds/top_funds.html', {'funds': fund_list})

@login_required
def documents(request):
    """Documents view - list of uploaded PDFs"""
    pdf_uploads = PDFUpload.objects.all().order_by('-uploaded_at')
    uploads_list = []
    for upload in pdf_uploads:
        uploads_list.append({
            'id': upload.id,
            'filename': upload.pdf_file.name.split('/')[-1],
            'uploaded_at': upload.uploaded_at,
            'fund': upload.fund.name if upload.fund else 'Not processed',
            'fund_id': upload.fund.id if upload.fund else None,
        })
    return render(request, 'funds/documents.html', {'uploads': uploads_list})

@login_required
def clients(request):
    """Clients view - placeholder for client management"""
    # Placeholder - can be expanded with client models later
    return render(request, 'funds/clients.html', {})

@login_required
def settings(request):
    """Settings view - user and system settings"""
    return render(request, 'funds/settings.html', {})
