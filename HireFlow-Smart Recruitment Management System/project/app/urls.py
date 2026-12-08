from django.urls import path
from . import views


urlpatterns = [
    path('',views.home,name='home'),
    path('register/',views.register,name='register'),
    path('login/',views.user_login,name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('candidate/dashboard/', views.candidate_dashboard, name='candidate_dashboard'),
    path('employer/dashboard/', views.employer_dashboard, name='employer_dashboard'),
    path('employer/company/create/', views.create_company, name='create_company'),
    path('employer/jobs/create/', views.create_job, name='create_job'),
    path('candidate/jobs/', views.job_list, name='job_list'),
    path('candidate/jobs/<int:id>/', views.job_detail, name='job_detail'),
    path('candidate/jobs/<int:id>/apply/', views.apply_job, name='apply_job'),
    path('employer/jobs/', views.manage_jobs, name='manage_jobs'),
    path('employer/jobs/<int:id>/edit/', views.edit_job, name='edit_job'),
    path('employer/jobs/<int:id>/delete/', views.delete_job, name='delete_job'),
]
