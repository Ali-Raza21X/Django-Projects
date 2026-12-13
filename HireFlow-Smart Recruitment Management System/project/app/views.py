from django.shortcuts import render,redirect,get_object_or_404
from .models import UserProfile,Company,Application,Job,Interview
from .forms import RegisterForm,LoginForm,CompanyForm,JobForm,ApplicationForm,InterviewForm,UserUpdateForm,ProfileUpdateForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone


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
    auth_logout(request)
    messages.success(request, 'You have logged out successfully.')
    return redirect('login')



@login_required
def candidate_dashboard(request):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    applications = Application.objects.filter(
        candidate=request.user.userprofile
    )

    context = {
        'total_applications': applications.count(),
        'pending_applications': applications.filter(status='pending').count(),
        'shortlisted_applications': applications.filter(status='shortlisted').count(),
        'total_interviews': Interview.objects.filter(
            application__candidate=request.user.userprofile
        ).count(),
    }

    return render(request, 'candidate/dashboard.html', context)
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    return render(request, 'candidate/dashboard.html')

@login_required
def employer_dashboard(request):
    if request.user.userprofile.role != 'employer':
        return redirect('login')

    company = Company.objects.filter(
        employer=request.user.userprofile
    ).first()

    jobs = Job.objects.filter(company=company) if company else Job.objects.none()

    total_jobs = jobs.count()
    active_jobs = jobs.filter(is_active=True).count()

    applications = Application.objects.filter(job__company=company) if company else Application.objects.none()

    total_applications = applications.count()
    shortlisted = applications.filter(status='shortlisted').count()

    context = {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'total_applications': total_applications,
        'shortlisted': shortlisted,
    }

    return render(request, 'employer/dashboard.html', context)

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

    search = request.GET.get('search', '')
    job_type = request.GET.get('job_type', '')
    location = request.GET.get('location', '')

    if search:
        jobs = jobs.filter(title__icontains=search)

    if job_type:
        jobs = jobs.filter(job_type=job_type)

    if location:
        jobs = jobs.filter(location__icontains=location)

    return render(request, 'candidate/job_list.html', {
        'jobs': jobs,
        'search': search,
        'selected_type': job_type,
        'location': location,
        'job_types': Job.JOB_TYPES,
    })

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

# (done this part apply_job 90% by ai)
@login_required
def apply_job(request, id):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    job = get_object_or_404(Job, id=id)

    # Check job status
    if not job.is_active:
        messages.error(request, 'This job is no longer accepting applications.')
        return redirect('job_detail', id=job.id)

    # Check application deadline
    if job.deadline < timezone.localdate():
        messages.error(request, 'Application deadline has passed.')
        return redirect('job_detail', id=job.id)

    # Prevent duplicate applications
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
    ).select_related('candidate__user').order_by('-applied_at')

    status = request.GET.get('status', '')

    if status:
        applications = applications.filter(status=status)

    return render(request, 'employer/job_applicants.html', {
        'job': job,
        'applications': applications,
        'selected_status': status,
        'status_choices': Application.APPLICANT_STATUS,
    })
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

@login_required
def my_applications(request):
    if request.user.userprofile.role != 'candidate':
        return redirect('login')

    applications = Application.objects.filter(
        candidate=request.user.userprofile
    ).select_related(
        'job',
        'job__company'
    ).order_by('-applied_at')

    return render(request, 'candidate/my_applications.html', {
        'applications': applications
    })


@login_required
def my_profile(request):
    profile = request.user.userprofile

    return render(request, 'profile/my_profile.html', {
        'profile': profile
    })


@login_required
def edit_profile(request):
    profile = request.user.userprofile

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('my_profile')

    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'profile/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile
    })


@login_required
def company_profile(request):
    profile = request.user.userprofile

    if profile.role != 'employer':
        messages.error(request, 'Access denied.')
        return redirect('home')

    try:
        company = Company.objects.get(employer=profile)
    except Company.DoesNotExist:
        messages.info(request, 'Please create your company profile first.')
        return redirect('create_company')

    return render(request, 'employer/company_profile.html', {
        'company': company
    })

@login_required
def edit_company(request):
    profile = request.user.userprofile

    if profile.role != 'employer':
        messages.error(request, 'Access denied.')
        return redirect('home')

    try:
        company = Company.objects.get(employer=profile)
    except Company.DoesNotExist:
        messages.error(request, 'Please create your company profile first.')
        return redirect('create_company')

    if request.method == 'POST':
        form = CompanyForm(
            request.POST,
            request.FILES,
            instance=company
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Company profile updated successfully.')
            return redirect('company_profile')

    else:
        form = CompanyForm(instance=company)

    return render(request, 'employer/company_form.html', {
        'form': form,
        'edit_mode': True
    })
@login_required
def delete_company(request):
    profile = request.user.userprofile

    if profile.role != 'employer':
        messages.error(request, 'Access denied.')
        return redirect('home')

    try:
        company = Company.objects.get(employer=profile)
    except Company.DoesNotExist:
        messages.error(request, 'Company profile not found.')
        return redirect('employer_dashboard')

    if request.method == 'POST':
        company.delete()
        messages.success(request, 'Company profile and its associated data have been deleted.')
        return redirect('employer_dashboard')

    return render(request, 'employer/delete_company.html', {
        'company': company
    })
