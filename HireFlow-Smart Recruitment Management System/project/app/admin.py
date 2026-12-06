from django.contrib import admin
from . models import UserProfile,Company,Job,Application,Interview
# Register your models here.

admin.site.register(UserProfile)
admin.site.register(Company)
admin.site.register(Job)
admin.site.register(Application)
admin.site.register(Interview)
