from django.urls import path
from . import views

urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("user-login/", views.user_login, name="user_login"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("home/", views.home, name="home"),
    path("announcements/", views.announcement_list, name="announcement_list"),
    path("announcements/<int:pk>/", views.announcement_detail, name="announcement_detail"),
    path("add-announcement/", views.add_announcement, name="add_announcement"),
    path("announcements/<int:pk>/edit/", views.edit_announcement, name="edit_announcement"),
    path("announcements/<int:pk>/delete/", views.delete_announcement, name="delete_announcement"),
    path("departments/", views.department_list, name="department_list"),
    path("departments/add/", views.add_department, name="add_department"),
    path("department/<int:pk>/", views.department_announcements, name="department_announcements"),
    path("students/", views.student_list, name="student_list"),
    path("staff/", views.staff_list, name="staff_list"),
    path("profile/", views.profile, name="profile"),
]
