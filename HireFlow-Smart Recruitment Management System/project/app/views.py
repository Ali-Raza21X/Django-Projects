from django.shortcuts import render,redirect
from .models import UserProfile,Company
from .forms import RegisterForm,LoginForm,CompanyForm,JobForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required


def home(request):
    return render (request,'home.html')

def register(request):
    if request.method=="POST":
        form=RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form=RegisterForm()
    return render(request,'registration/register.html',{'form':form})

def user_login(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)

            messages.success(request, 'Login successful!')
            profile = user.userprofile

            if profile.role == 'candidate':
                return redirect('candidate_dashboard')

            elif profile.role == 'employer':
                return redirect('employer_dashboard')

        else:
            messages.error(request, 'Invalid username or password!')

    else:
        form = LoginForm(request)

    return render(request,'registration/login.html', {'form':form})

@login_required
def candidate_dashboard(request):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    return render(request, 'candidate/dashboard.html')

@login_required
def employer_dashboard(request):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    return render(request, 'employer/dashboard.html')

def user_logout(request):
    auth_logout=(request)
    messages.success(request,'You have logged out successfully.')
    return redirect('login')


@login_required
def create_company(request):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES)

        if form.is_valid():
            company = form.save(commit=False)
            company.employer = request.user.userprofile
            company.save()
            return redirect('employer_dashboard')
    else:
        form = CompanyForm()

    return render(request, 'employer/company_form.html', {'form': form})

@login_required
def create_job(request):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    company = Company.objects.filter(
        employer=request.user.userprofile
    ).first()

    if not company:
        messages.error(request, 'Create your company profile first.')
        return redirect('create_company')

    if request.method == 'POST':
        form = JobForm(request.POST)

        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('employer_dashboard')
    else:
        form = JobForm()

    return render(request, 'employer/job_form.html', {'form': form})

@login_required
def job_list(request):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    jobs = Job.objects.filter(is_active=True).order_by('-created_at')

    return render(request, 'candidate/job_list.html', {'jobs': jobs})