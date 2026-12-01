from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Announcement, Department, UserProfile
from .forms import AnnouncementForm, DepartmentForm
from .models import AnnouncementView,Admin,Staff,Student


def role_of(user):
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return "STUDENT"

def welcome(request):
    return render(request, "welcome.html")

def register_view(request):
    departments = Department.objects.all()

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        phone = request.POST.get("phone", "").strip()
        department_id = request.POST.get("department")

        if not all([name, email, password, phone, department_id]):
            messages.error(request, "Please fill all fields.")
            return render(request, "register.html", {"departments": departments})

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, "register.html", {"departments": departments})

        if len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")
            return render(request, "register.html", {"departments": departments})

        department = get_object_or_404(Department, id=department_id)

        username = email.split("@")[0]
        base_username = username
        count = 1

        while User.objects.filter(username=username).exists():
            username = f"{base_username}{count}"
            count += 1

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=name
        )

        UserProfile.objects.create(
            user=user,
            role="STUDENT",
            phone=phone,
            department=department
        )

        messages.success(request, "Registration successful!")
        return redirect("user_login")

    return render(request, "register.html", {"departments": departments})

def user_login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        registered_user = User.objects.filter(email__iexact=email).first()

        if registered_user:
            user = authenticate(
                request,
                username=registered_user.username,
                password=password
            )

            if user:
                request.session["preverified_user_id"] = user.id
                return redirect("login")

        messages.error(request, "Invalid email or password.")

    return render(request, "user_login.html")



def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        # Fixed Admin / Staff / Student account authenticate
        fixed_user = authenticate(
            request,
            username=username,
            password=password
        )

        if fixed_user is not None:

            # Get Registered User ID from session
            registered_user_id = request.session.get(
                "preverified_user_id"
            )

            registered_user = User.objects.filter(
                id=registered_user_id
            ).first()

            if registered_user is None:
                messages.error(
                    request,
                    "First login with your registered email and password."
                )
                return redirect("user_login")

            # Select Role
            role_map = {
                "admin": "ADMIN",
                "staff": "STAFF",
                "student": "STUDENT",
            }

            selected_role = role_map.get(
                fixed_user.username.lower()
            )

            if not selected_role:
                messages.error(request, "Invalid role account.")
                return render(request, "login.html")

            # Update User Profile
            profile, created = UserProfile.objects.get_or_create(
                user=registered_user,
                defaults={"role": selected_role}
            )

            profile.role = selected_role
            profile.save()

            # Prepare Profile Data
            user_data = {
                "name": registered_user.first_name,
                "email": registered_user.email,
                "phone": profile.phone,
                "department": profile.department,
            }

            # Save data in Admin table
            if selected_role == "ADMIN":
                Admin.objects.update_or_create(
                    user=registered_user,
                    defaults=user_data
                )

            # Save data in Staff table
            elif selected_role == "STAFF":
                Staff.objects.update_or_create(
                    user=registered_user,
                    defaults=user_data
                )

            # Save data in Student table
            elif selected_role == "STUDENT":
                Student.objects.update_or_create(
                    user=registered_user,
                    defaults=user_data
                )

            # Clear session
            request.session.pop("preverified_user_id", None)

            # Login Registered User
            login(
                request,
                registered_user,
                backend="django.contrib.auth.backends.ModelBackend"
            )

            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")




@login_required
def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect("welcome")
    

@login_required
def dashboard(request):
    role = role_of(request.user)
    if role == "STUDENT":
        return redirect("home")
    context = {
        "total_announcements": Announcement.objects.count(),
        "total_departments": Department.objects.count(),
        "total_students": UserProfile.objects.filter(role="STUDENT").count(),
        "recent": Announcement.objects.select_related("department")[:5],
        "role": role,
    }
    return render(request, "dashboard.html", context)

@login_required
def home(request):
    announcements = Announcement.objects.select_related("department")[:4]
    return render(request, "home.html", {"announcements": announcements})

@login_required
def announcement_list(request):
    items = Announcement.objects.select_related("department", "created_by")

    query = request.GET.get("q", "").strip()
    department_id = request.GET.get("department", "")

    if query:
        items = items.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    if department_id:
        items = items.filter(department_id=department_id)

    return render(request, "announcement_list.html", {
        "announcements": items,
        "departments": Department.objects.all(),
        "query": query,
        "selected_department": department_id,
        "role": role_of(request.user),
    })


@login_required
def announcement_detail(request, pk):
    item = get_object_or_404(
        Announcement.objects.select_related(
            "department", "created_by"
        ),
        pk=pk
    )

    # Student announcement पाहिल्यास view record तयार होईल
    if role_of(request.user) == "STUDENT":
        AnnouncementView.objects.get_or_create(
            announcement=item,
            student=request.user
        )

    # Total views
    view_count = item.views.count()

    # Students who viewed announcement
    viewed_students = User.objects.filter(
        announcement_views__announcement=item
    ).distinct()

    return render(
        request,
        "announcement_detail.html",
        {
            "item": item,
            "view_count": view_count,
            "viewed_students": viewed_students,
            "role": role_of(request.user),
        }
    )


@login_required
def add_announcement(request):
    if role_of(request.user) == "STUDENT":
        messages.error(request, "Only Admin or Staff can post announcements.")
        return redirect("announcement_list")
    form = AnnouncementForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.created_by = request.user
        item.save()
        messages.success(request, "Announcement posted successfully.")
        return redirect("announcement_list")
    return render(request, "announcement_form.html", {"form": form, "page_title": "Add Announcement"})


@login_required
def edit_announcement(request, pk):
    role = role_of(request.user)

    if role not in ["ADMIN", "STAFF"]:
        messages.error(request, "You cannot edit announcements.")
        return redirect("announcement_list")

    item = get_object_or_404(Announcement, pk=pk)

    # Staff can edit only their own announcements
    if role == "STAFF" and item.created_by != request.user:
        messages.error(request, "You can edit only your own announcements.")
        return redirect("announcement_list")

    form = AnnouncementForm(
        request.POST or None,
        request.FILES or None,
        instance=item
    )

    if request.method == "POST" and form.is_valid():
        updated_item = form.save(commit=False)
        updated_item.created_by = item.created_by
        updated_item.save()
        form.save_m2m()

        messages.success(request, "Announcement updated successfully.")
        return redirect("announcement_list")

    return render(request, "announcement_form.html", {
        "form": form,
        "page_title": "Edit Announcement"
    })


@login_required
def delete_announcement(request, pk):
    role = role_of(request.user)

    if role not in ["ADMIN", "STAFF"]:
        messages.error(request, "You cannot delete announcements.")
        return redirect("announcement_list")

    item = get_object_or_404(Announcement, pk=pk)

    # Staff can delete only their own announcements
    if role == "STAFF" and item.created_by != request.user:
        messages.error(request, "You can delete only your own announcements.")
        return redirect("announcement_list")

    if request.method == "POST":
        item.delete()
        messages.success(request, "Announcement deleted successfully.")

    return redirect("announcement_list")




@login_required
def department_list(request):
    return render(request, "department_list.html", {"departments": Department.objects.all()})

@login_required
def add_department(request):
    if role_of(request.user) != "ADMIN":
        messages.error(request, "Only Admin can add departments.")
        return redirect("department_list")
    form = DepartmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Department added.")
        return redirect("department_list")
    return render(request, "department_form.html", {"form": form})

@login_required
def department_announcements(request, pk):
    department = get_object_or_404(Department, pk=pk)
    items = Announcement.objects.filter(department=department).select_related("department")
    return render(request, "department_announcements.html", {"department": department, "announcements": items})

@login_required
def student_list(request):
    if role_of(request.user) == "STUDENT":
        return redirect("home")
    students = UserProfile.objects.filter(role="STUDENT").select_related("user", "department")
    return render(request, "student_list.html", {"students": students})

@login_required
def staff_list(request):
    if role_of(request.user) != "ADMIN":
        return redirect("dashboard")

    staff_members = UserProfile.objects.filter(
        role="STAFF"
    ).select_related("user", "department")

    return render(request, "staff_list.html", {
        "staff_members": staff_members
    })   


@login_required
def profile(request):

    profile_obj = get_object_or_404(
        UserProfile.objects.select_related("user", "department"),
        user=request.user
    )

    # Get complete profile information
    user_data = {
        "name": request.user.first_name or request.user.username,
        "email": request.user.email,
        "phone": profile_obj.phone,
        "department": profile_obj.department,
    }

    # Save Admin Profile
    if profile_obj.role == "ADMIN":
        Admin.objects.update_or_create(
            user=request.user,
            defaults=user_data
        )

    # Save Staff Profile
    elif profile_obj.role == "STAFF":
        Staff.objects.update_or_create(
            user=request.user,
            defaults=user_data
        )

    # Save Student Profile
    elif profile_obj.role == "STUDENT":
        Student.objects.update_or_create(
            user=request.user,
            defaults=user_data
        )

    return render(request, "profile.html", {
        "profile_obj": profile_obj,
        "user": request.user,
        "role": profile_obj.role,
    })



