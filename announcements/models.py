from django.db import models
from django.contrib.auth.models import User

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("STAFF", "Staff"),
        ("STUDENT", "Student"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="STUDENT")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Announcement(models.Model):
    PRIORITY_CHOICES = [
        ("High", "High"),
        ("Medium", "Medium"),
        ("Low", "Low"),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="announcements")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="Medium")
    attachment = models.FileField(upload_to="announcements/", blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="posted_announcements")
    created_at = models.DateTimeField(auto_now_add=True)
    event_date = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class AnnouncementView(models.Model):

    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        related_name="views"
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="announcement_views"
    )

    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('announcement', 'student')

    def __str__(self):
        return f"{self.student.username} - {self.announcement.title}"


class Admin(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name="admin_details"
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL,
        null=True, blank=True
    )

    def __str__(self):
        return self.name


class Staff(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name="staff_details"
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL,
        null=True, blank=True
    )

    def __str__(self):
        return self.name


class Student(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name="student_details"
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL,
        null=True, blank=True
    )

    def __str__(self):
        return self.name
