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
    
]
