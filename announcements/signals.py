from django.db.models.signals import post_migrate
from django.dispatch import receiver

@receiver(post_migrate)
def create_demo_data(sender, **kwargs):
    if sender.name != "announcements":
        return

    from django.contrib.auth.models import User
    from .models import Department, UserProfile, Announcement
    from django.utils import timezone
    from datetime import timedelta

    department_names = [
        "Computer Applications", "Science", "Commerce",
        "Arts", "Sports", "Library", "Exam Cell"
    ]
    departments = {}
    for name in department_names:
        departments[name], _ = Department.objects.get_or_create(name=name)

    accounts = [
        ("admin", "Admin@123", "ADMIN", "Computer Applications"),
        ("staff", "Staff@123", "STAFF", "Computer Applications"),
        ("student", "Student@123", "STUDENT", "Computer Applications"),
    ]
    users = {}
    for username, password, role, dept in accounts:
        user, created = User.objects.get_or_create(username=username, defaults={
            "first_name": username.title(),
            "email": f"{username}@example.com",
        })
        if created:
            user.set_password(password)
            user.save()
        UserProfile.objects.update_or_create(
            user=user,
            defaults={"role": role, "department": departments[dept]}
        )
        users[username] = user

    samples = [
        ("College Exam Schedule", "The college examination schedule has been published. Please check the notice board for subject-wise details.", "Exam Cell", "High", 1),
        ("Annual Sports Day", "Annual Sports Day will be conducted on the college ground. Interested students should register with the Sports Department.", "Sports", "Medium", 3),
        ("Library Timing Extended", "Library hours have been extended for students preparing for examinations.", "Library", "Low", 2),
        ("Workshop on Web Development", "A practical workshop on modern web development will be held in Seminar Hall at 10:00 AM.", "Computer Applications", "High", 0),
        ("Project Submission Guidelines", "Students should submit their project report and source code to the department.", "Computer Applications", "Medium", 4),
    ]
    for title, description, dept, priority, days_ago in samples:
        if not Announcement.objects.filter(title=title).exists():
            Announcement.objects.create(
                title=title,
                description=description,
                department=departments[dept],
                priority=priority,
                created_by=users["staff"],
                created_at=timezone.now() - timedelta(days=days_ago),
            )
