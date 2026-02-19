from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='funds/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    path('upload/', views.pdf_upload_view, name='pdf_upload'),
    path('task-status/<str:task_id>/', views.task_status, name='task_status'),
    path('progress/<str:task_id>/', views.progress_page, name='progress_page'),
    path('results/', views.fund_summary_table, name='fund_summary_table'),
    path('fund/<int:fund_id>/', views.fund_details, name='fund_details'),
    path('fund/<int:fund_id>/re-extract/', views.re_extract_fund, name='re_extract_fund'),
    path('fund/<int:fund_id>/delete/', views.delete_fund, name='delete_fund'),
    path('fund-summary/', views.fund_summary, name='fund_summary'),
    # Navigation pages
    path('dashboard/', views.dashboard, name='dashboard'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('top-funds/', views.top_funds, name='top_funds'),
    path('documents/', views.documents, name='documents'),
    path('clients/', views.clients, name='clients'),
    path('settings/', views.settings, name='settings'),
    path('', views.home, name='home'),
]

