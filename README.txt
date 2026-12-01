DIGITAL ANNOUNCEMENT SYSTEM - DJANGO PROJECT

REQUIREMENTS
- Python 3.10 or newer
- VS Code

RUN IN VS CODE
1. Extract this ZIP file.
2. Open the extracted "digital_announcement_system" folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:
      python -m venv venv
5. Activate it on Windows:
      venv\Scripts\activate
6. Install Django:
      pip install -r requirements.txt
7. Create the database:
      python manage.py migrate
8. Start the website:
      python manage.py runserver
9. Open this address in your browser:
      http://127.0.0.1:8000/

DEMO LOGIN ACCOUNTS
Admin:
  Username: admin
  Password: Admin@123

Staff:
  Username: staff
  Password: Staff@123

Student:
  Username: student
  Password: Student@123

Demo accounts, departments and sample announcements are created automatically
when you run migrations. You do NOT need createsuperuser.

FEATURES
- Login and logout
- Role-based dashboard
- Admin dashboard
- Add, edit and delete announcements
- Department list and department-wise announcements
- Student list
- Student home page
- Profile page
- Search announcements
- SQLite database

NOTE
This is a college project/demo application. Change the demo passwords and add
production security settings before deploying it publicly.
