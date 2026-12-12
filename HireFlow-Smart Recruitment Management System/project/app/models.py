from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('employer', 'Employer'),
        ('candidate', 'Candidate'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(max_length=20, blank=True)

    profile_image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Company(models.Model):
    employer = models.OneToOneField(
        UserProfile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'employer'}
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='companies/', blank=True, null=True)
    location = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Job(models.Model):

    JOB_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='jobs'
    )

    title = models.CharField(max_length=150)
    description = models.TextField()
    requirements = models.TextField()
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    location = models.CharField(max_length=150)

    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)

    deadline = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Application(models.Model):

    APPLICANT_STATUS = [
    ('pending', 'Pending'),
    ('shortlisted', 'Shortlisted'),
    ('interview', 'Interview'),
    ('selected', 'Selected'),
    ('rejected', 'Rejected'),
]
    job=models.ForeignKey(Job, on_delete=models.CASCADE)
    candidate=models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    resume=models.FileField( upload_to="resumes/")
    cover_letter=models.TextField(blank=True)
    status=models.CharField(max_length=20,choices=APPLICANT_STATUS,default='pending')
    applied_at=models.DateTimeField( auto_now_add=True)
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['job', 'candidate'],
                name='unique_candidate_job_application'
            )
        ]
    @property
    def status_choices(self):
            return self.APPLICANT_STATUS

    def __str__(self):
        return f"{self.candidate.user.username} - {self.job.title}"

class Interview(models.Model):
    INTERVIEW_TYPE = [
         ('online', 'Online'),
         ('onsite', 'Onsite'),
         ]
    application=models.ForeignKey(Application,on_delete=models.CASCADE, related_name='interviews')
    interview_date=models.DateTimeField()
    interview_type=models.CharField(choices=INTERVIEW_TYPE,max_length=10)
    meeting_link=models.URLField(blank=True)
    location=models.CharField(max_length=150,blank=True)
    notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.application.candidate.user.username} - {self.interview_type}"



    