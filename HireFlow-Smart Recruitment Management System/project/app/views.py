from django.shortcuts import render,redirect,get_object_or_404
from .models import UserProfile,Company,Application,Job,Interview
from .forms import RegisterForm,LoginForm,CompanyForm,JobForm,ApplicationForm,InterviewForm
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

def user_logout(request):
    auth_logout=(request)
    messages.success(request,'You have logged out successfully.')
    return redirect('login')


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

@login_required
def job_detail(request, id):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    job = get_object_or_404(
        Job,
        id=id,
        is_active=True
    )

    application_exists = Application.objects.filter(
        job=job,
        candidate=request.user.userprofile
    ).exists()

    return render(request, 'candidate/job_detail.html', {
        'job': job,
        'application_exists': application_exists
    })


@login_required
def apply_job(request, id):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    job = get_object_or_404(
        Job,
        id=id,
        is_active=True
    )

    if Application.objects.filter(
        job=job,
        candidate=request.user.userprofile
    ).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', id=job.id)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)

        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.candidate = request.user.userprofile
            application.save()

            messages.success(request, 'Your application was submitted successfully!')
            return redirect('job_list')
    else:
        form = ApplicationForm()

    return render(request, 'candidate/apply_job.html', {
        'form': form,
        'job': job
    })


@login_required
def manage_jobs(request):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    company = Company.objects.filter(
        employer=request.user.userprofile
    ).first()

    if not company:
        messages.warning(request, 'Please create your company profile first.')
        return redirect('create_company')

    jobs = Job.objects.filter(
        company=company
    ).order_by('-created_at')

    return render(request, 'employer/manage_jobs.html', {
        'jobs': jobs
    })


@login_required
def edit_job(request, id):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    job = get_object_or_404(
        Job,
        id=id,
        company__employer=request.user.userprofile
    )

    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('manage_jobs')
    else:
        form = JobForm(instance=job)

    return render(request, 'employer/job_form.html', {
        'form': form,
        'edit_mode': True
    })


@login_required
def delete_job(request, id):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    job = get_object_or_404(
        Job,
        id=id,
        company__employer=request.user.userprofile
    )

    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('manage_jobs')

    return render(request, 'employer/delete_job.html', {
        'job': job
    })


@login_required
def update_application_status(request, id):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    application = get_object_or_404(
        Application,
        id=id,
        job__company__employer=request.user.userprofile
    )

    if request.method == 'POST':
        new_status = request.POST.get('status')

        valid_statuses = dict(Application.APPLICANT_STATUS)

        if new_status in valid_statuses:
            application.status = new_status
            application.save()
            messages.success(request, 'Application status updated!')
        else:
            messages.error(request, 'Invalid application status.')

    return redirect('job_applicants', id=application.job.id)


@login_required
def job_applicants(request, id):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    job = get_object_or_404(
        Job,
        id=id,
        company__employer=request.user.userprofile
    )

    applications = Application.objects.filter(
        job=job
    ).select_related(
        'candidate__user'
    ).order_by('-applied_at')

    return render(request, 'employer/job_applicants.html', {
        'job': job,
        'applications': applications
    })

@login_required
def schedule_interview(request, id):

    if request.user.userprofile.role != 'employer':
        return redirect('login')

    application = get_object_or_404(
        Application,
        id=id,
        job__company__employer=request.user.userprofile
    )

    if request.method == 'POST':
        form = InterviewForm(request.POST)

        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()

            application.status = 'interview'
            application.save()

            messages.success(request, 'Interview scheduled successfully!')
            return redirect('job_applicants', id=application.job.id)
    else:
        form = InterviewForm()

    return render(request, 'employer/schedule_interview.html', {
        'form': form,
        'application': application
    })

@login_required
def candidate_interviews(request):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    interviews = Interview.objects.filter(
        application__candidate=request.user.userprofile
    ).select_related(
        'application__job',
        'application__job__company'
    ).order_by('interview_date')

    return render(request, 'candidate/interviews.html', {
        'interviews': interviews
    })

