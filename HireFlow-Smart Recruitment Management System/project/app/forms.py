from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile,Company,Job,Application,Interview
from django.contrib.auth.forms import AuthenticationForm


class RegisterForm(UserCreationForm):
    email=forms.EmailField()
    role=forms.ChoiceField(choices=UserProfile.ROLE_CHOICES)
    class Meta:
     model = User
     fields = ['username', 'email', 'role', 'password1', 'password2']
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

        return user

class LoginForm(AuthenticationForm):
    pass

class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'description', 'website', 'logo', 'location']

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title',
            'description',
            'requirements',
            'job_type',
            'location',
            'salary_min',
            'salary_max',
            'deadline',
        ]
        widgets = {
            'deadline': forms.DateInput(attrs={
                'type': 'date'
            })
        }

class ApplicationForm(forms.ModelForm):

    class Meta:
        model = Application
        fields = ['resume', 'cover_letter']


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = [
            'interview_date',
            'interview_type',
            'meeting_link',
            'location',
            'notes',
        ]

        widgets = {
            'interview_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }



class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'profile_image']
