# Personal Portfolio

A Django-powered personal portfolio with admin-managed content and an accessible modal-based interface.

## Setup

From this directory, run these commands in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py createsuperuser --noinput
python seed.py
python manage.py check
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the portfolio and `http://127.0.0.1:8000/admin/` to manage its content. The seed script creates the single site profile; update it from the admin after signing in.

The ignored `.env` contains the generated local admin password; sign in as `admin` and change it after the first login. Add a profile image and `resume.pdf` to `seed_assets/`, then rerun `python seed.py` to attach them. `scripts/detect_react.py` checks the six live project sites and updates the detected React project list; use `REACT_PROJECTS_EXTRA` in `seed.py` only when adding a manually verified project.

Run `python manage.py setup_email` to configure Gmail SMTP interactively with an App Password, or `python manage.py test_email` to test an existing configuration. Without SMTP credentials, contact messages are saved and email is sent through Django's console backend.

## Admin content

The seed script creates the supplied portfolio content and can be rerun without duplicating those entries. It replaces education, skills, projects, internships, certifications, achievements, and activities each time; it does not delete contact messages.

In **Admin > Site Profile**, fill in the profile photo, resume PDF, LinkedIn URL, GitHub URL, graduation year, CGPA / Percentage, and university. The seeded university is JNTU-GV; edit it if needed. Add or update other profile details and entries in their respective admin sections. Contact form submissions appear in Contact messages.

Uploaded photos, project images, and resumes are stored in `media/`. Do not commit `.env`, `db.sqlite3`, or uploaded media.

## Verification

Run the local regression checks with `python manage.py test core`. The smoke tests verify that live project links use each project name and model URL, that visible link text is never a raw URL, and that an uploaded resume is served as `application/pdf`.

Run `python scripts/check_live_projects.py` to report the HTTP status of every configured live project. Network errors are reported as unavailable and do not fail the command.

### Resume and project checklist

- [ ] Resume banner appears below the unchanged nine-card grid; hero button, navigation item, and footer link open the resume popup.
- [ ] Resume popup shows its filename and modification date, renders every PDF page with PDF.js, and supports zoom, download, open-in-new-tab, fullscreen, and Escape-to-close.
- [ ] PDF.js and PDF rendering failures fall back to the browser PDF viewer and friendly open/download actions; missing resumes show “Resume coming soon” and hide other resume actions.
- [ ] Quick Profile and About show View Resume and Download actions only when a resume is uploaded; footer links contain project names rather than URLs.
- [ ] Project cards and detail views open live projects by name in a new tab, retain separate detail actions, and show no raw URL labels.
- [ ] Skill project chips open details and include a secondary live-site link; matching experience project names link to their live sites.
- [ ] Modal navigation includes ten sections, with Resume between Career Goal and Contact.