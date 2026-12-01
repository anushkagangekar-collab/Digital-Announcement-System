from django.contrib import admin
from .models import Department, UserProfile, Announcement

admin.site.register(Department)
admin.site.register(UserProfile)
admin.site.register(Announcement)
