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
    path('employer/applications/<int:id>/status/',views.update_application_status,name='update_application_status'),
    path('employer/jobs/<int:id>/applicants/', views.job_applicants, name='job_applicants'),
    path('employer/applications/<int:id>/status/', views.update_application_status,name='update_application_status'),
    path('employer/applications/<int:id>/schedule-interview/',views.schedule_interview,name='schedule_interview'),
    path('candidate/interviews/',views.candidate_interviews,name='candidate_interviews'),
    path('candidate/my-applications/',views.my_applications,name='my_applications'),
    path('profile/', views.my_profile, name='my_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('employer/company/', views.company_profile, name='company_profile'),
    path('employer/company/edit/', views.edit_company, name='edit_company'),
   path('employer/company/delete/', views.delete_company, name='delete_company'),
]
