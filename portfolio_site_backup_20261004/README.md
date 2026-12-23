# Personal Portfolio

A Django-powered personal portfolio with admin-managed content and an accessible modal-based interface.

## Setup

From this directory, run these commands in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install django pillow
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python seed.py
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the portfolio and `http://127.0.0.1:8000/admin/` to manage its content. The first homepage request creates the single site profile, which is then editable in the admin.

## Admin content

The seed script creates the supplied portfolio content and can be rerun without duplicating those entries. It replaces education, skills, projects, internships, certifications, achievements, and activities each time; it does not delete contact messages.

In **Admin > Site Profile**, fill in the profile photo, resume PDF, LinkedIn URL, GitHub URL, graduation year, CGPA / Percentage, and university. The seeded university is JNTU-GV; edit it if needed. Add or update other profile details and entries in their respective admin sections. Contact form submissions appear in Contact messages.

Uploaded photos, project images, and resumes are stored in `media/`. The included settings are for local development; configure a secret key, allowed hosts, static files, and media storage before deployment.