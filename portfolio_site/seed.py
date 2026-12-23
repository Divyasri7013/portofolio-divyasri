import os
import shutil
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.conf import settings
from django.utils.text import slugify
from core.models import Achievement, Activity, Certification, EducationEntry, Internship, Project, ProjectTech, SiteProfile, Skill, TECH_ICONS

NAME = "Divyasri Pilla"
LINKEDIN_URL = "https://www.linkedin.com/in/divya-sri-pilla-651664315"
GITHUB_URL = "https://github.com/Divyasri7013"
INSTAGRAM_URL = "https://instagram.com/divyasriinsights"
REACT_PROJECTS_DETECTED = []  # Managed by scripts/detect_react.py; do not add guesses here.
REACT_PROJECTS_EXTRA = []  # Add exact project titles here if the detector misses React.
REACT_PROJECTS = list(dict.fromkeys(REACT_PROJECTS_DETECTED + REACT_PROJECTS_EXTRA))

PROJECTS = [
    {
        "title": "AI Smart Emergency Communication System", "date": "Jun 2026", "url": "https://emergency-r77c.vercel.app/", "emoji": "🚨",
        "tagline": "Smart emergency alerts, live maps and role-based response, even offline.",
        "overview": "An AI-powered emergency communication platform for citizens, hospitals and response teams, built for alert management and faster response coordination. Users report an emergency in seconds with automatic GPS location, admins monitor alerts on a live severity-coded map, and the app keeps working offline and syncs when the connection returns.",
        "features": ["Offline-first with automatic sync", "Live map with color-coded severity markers", "Role-based access for User and Admin with data isolation", "Instant alert submission with GPS capture", "Analytics dashboards for response teams", "Real-time status notifications"],
        "role": "Full Stack Developer, completed as part of my Datavalley internship (frontend, backend integration, database connectivity)",
        "tech": [("Python", 30, "Implemented application logic and backend workflows."), ("Django", 25, "Connected server-rendered features and application routes."), ("JavaScript", 20, "Built interactive client-side behavior."), ("HTML", 15, "Structured accessible page content."), ("CSS", 10, "Styled responsive interface components.")],
    },
    {
        "title": "AI Career Guidance", "date": "Sep 2026", "url": "https://ai-carrer-ashen.vercel.app/", "emoji": "🎯",
        "tagline": "Personalized career roadmaps and resume feedback powered by AI.",
        "overview": "An AI-powered platform for personalized career guidance and resume analysis that helps students plan their career paths. Users enter their education, skills, experience level, goal and target role to get a practical career plan, or upload a PDF resume to receive role-specific feedback. It also includes a prompt-engineering guide.",
        "features": ["AI Career Coach that generates personalized guidance", "AI Resume Analyzer for PDF resumes with target role and experience level", "Prompt Engineering mini guide (bad prompt vs better prompt)", "Clean student-friendly UI with progress indicator"],
        "role": "Full Stack Developer",
        "tech": [("Python", 30, "Handled application-side data and server workflows."), ("JavaScript", 28, "Powered the interactive career and resume flows."), ("Gemini API", 17, "Connected AI-generated guidance to user inputs."), ("HTML", 13, "Structured the user-facing experience."), ("CSS", 12, "Applied responsive visual styling.")],
    },
    {
        "title": "Spend Wise - Expense Tracker", "date": "Mar 2026", "url": "https://expense-tracker-ochre-beta-94.vercel.app/", "emoji": "💰",
        "tagline": "Track income and expenses and see exactly where your money goes.",
        "overview": "A responsive expense management application with dashboard features for tracking income, expenses, budgets and transactions. Add income and expense transactions with categories, set a monthly budget with over-budget alerts, explore doughnut and bar analytics, filter reports and export everything to CSV, with dark and light themes.",
        "features": ["Dashboard with income, expenses, balance and savings", "Smart monthly budget alerts", "Analytics with doughnut and bar charts", "Reports with category and type filters", "One-click CSV export", "Dark and light mode"],
        "role": "Full Stack Developer",
        "tech": [("JavaScript", 40, "Implemented transaction interactions and dashboard behavior."), ("HTML", 20, "Organized dashboard and report structure."), ("CSS", 20, "Styled responsive layouts and theme variations."), ("MongoDB", 20, "Stored and retrieved expense records.")],
    },
    {
        "title": "Weather API Application", "date": "Jul 2025", "url": "https://weather-api-smoky-three.vercel.app/", "emoji": "🌦️",
        "tagline": "Live weather for any city, one click away.",
        "overview": "A real-time weather application with API integration, dynamic updates and a responsive user interface, with an emoji-style display and a Celsius/Fahrenheit toggle.",
        "features": ["Real-time data via Weather API", "Emoji weather display", "Celsius and Fahrenheit toggle", "Dynamic frontend updates without page reload"],
        "role": "Frontend Developer",
        "tech": [("JavaScript", 45, "Updated the interface with live weather results."), ("Weather API", 20, "Provided current weather data for selected cities."), ("HTML", 20, "Structured the weather interface."), ("CSS", 15, "Kept the application usable across screen sizes.")],
    },
    {
        "title": "Memory Card Game", "date": "Apr 2025", "url": "https://memory-card-game-xi.vercel.app/", "emoji": "🃏",
        "tagline": "Flip, match and win, a responsive memory challenge.",
        "overview": "An interactive browser-based memory game with responsive gameplay and JavaScript-based logic, featuring match and attempt counters, restart, dark mode, a music toggle and a win celebration.",
        "features": ["Matches and attempts counters", "Restart anytime", "Dark mode", "Music toggle", "Win celebration screen", "Responsive gameplay"],
        "role": "Frontend Developer",
        "tech": [("JavaScript", 50, "Managed card state, matching rules and game controls."), ("CSS", 30, "Designed the game board and interaction states."), ("HTML", 20, "Marked up the game interface.")],
    },
    {
        "title": "Agriculture Information Website", "date": "Oct 2024", "url": "https://agriculture-dun.vercel.app/", "emoji": "🌾",
        "tagline": "A modern farming website about smart and sustainable agriculture.",
        "overview": "A responsive agriculture-focused website that provides useful information through a clean and user-friendly interface, covering services, smart-farming resources, products, sustainability practices, a company timeline, impact numbers, a farmer testimonial, a sign-in modal and a contact form.",
        "features": ["Sections for services, resources, products and sustainability", "Timeline of milestones from 2018 to 2025", "Image-rich responsive layout", "Sign-in modal and contact form", "Impact statistics"],
        "role": "Frontend Developer",
        "tech": [("HTML", 40, "Structured the agriculture information sections."), ("CSS", 40, "Styled the responsive image-rich layout."), ("JavaScript", 20, "Powered the modal, form and interactive elements.")],
    },
]

SKILLS = [
    ("Python", "Programming Languages", 80, "devicon-python-plain colored"),
    ("JavaScript", "Programming Languages", 75, "devicon-javascript-plain colored"),
    ("HTML", "Frontend Technologies", 90, "devicon-html5-plain colored"),
    ("CSS", "Frontend Technologies", 85, "devicon-css3-plain colored"),
    ("React JS", "Frameworks", 65, "devicon-react-original colored"),
    ("Django", "Frameworks", 75, "devicon-django-plain"),
    ("MongoDB", "Databases", 70, "devicon-mongodb-plain colored"),
    ("MySQL", "Databases", 70, "devicon-mysql-plain colored"),
    ("AWS Cloud Computing", "Cloud Technologies", 55, "devicon-amazonwebservices-plain-wordmark colored"),
    ("Git", "Tools & Platforms", 75, "devicon-git-plain colored"),
    ("GitHub", "Tools & Platforms", 80, "devicon-github-original"),
    ("VS Code", "Tools & Platforms", 90, "devicon-vscode-plain colored"),
]


def find_seed_asset(stem, extensions):
    folder = settings.BASE_DIR / "seed_assets"
    return next((folder / f"{stem}.{ext}" for ext in extensions if (folder / f"{stem}.{ext}").is_file()), None)


def attach_asset(profile, source, relative_name, field_name):
    if source is None:
        return False
    destination = settings.MEDIA_ROOT / relative_name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    setattr(profile, field_name, relative_name.replace("\\", "/"))
    return True


def react_techs(technologies):
    remaining = 70
    total = sum(percent for _, percent, _ in technologies)
    scaled = [round(percent * remaining / total) for _, percent, _ in technologies]
    scaled[-1] += remaining - sum(scaled)
    return [(name, percent, note) for (name, _, note), percent in zip(technologies, scaled)] + [("React", 30, "Built the interface with reusable React components.")]


profile, _ = SiteProfile.objects.update_or_create(pk=1, defaults={
    "name": NAME,
    "roles": "Full Stack Developer, Python & Django Developer, AI-Powered Web App Builder, CSE Student",
    "role_title": "Full Stack Developer", "branch": "Computer Science Engineering",
    "college": "Sri Sivani Engineering College", "university": "JNTU-GV", "graduation_year": "",
    "cgpa": "8.7 CGPA", "email": "divyasripilla7@gmail.com", "linkedin": LINKEDIN_URL,
    "github": GITHUB_URL, "instagram": INSTAGRAM_URL, "languages": "Telugu, English",
    "intro": "Computer Science Engineering student and aspiring Full Stack Developer building AI-powered, user-focused web applications.",
    "about": "Computer Science Engineering student and aspiring Full Stack Developer with hands-on experience in Python, JavaScript, HTML, CSS, React, Django, MongoDB, MySQL, and AWS. Experienced in developing responsive web applications and AI-powered solutions, with practical exposure to frontend development, backend integration, database connectivity, and API integration. Strong problem-solving skills with a passion for learning new technologies and building efficient, user-focused solutions.",
    "career_goal": "To grow as a Full Stack Developer building AI-powered, user-focused web applications that solve real-world problems, while continuously learning new technologies.",
})
photo = find_seed_asset("profile", ("jpg", "jpeg", "png", "webp"))
resume = find_seed_asset("resume", ("pdf",))
photo_attached = attach_asset(profile, photo, f"profile/profile{photo.suffix.lower()}" if photo else "", "photo")
resume_attached = attach_asset(profile, resume, "resume/resume.pdf", "resume")
if photo_attached or resume_attached:
    profile.save()

for model in (EducationEntry, Skill, Project, Internship, Certification, Achievement, Activity):
    model.objects.all().delete()
EducationEntry.objects.bulk_create([
    EducationEntry(degree="B.Tech (Computer Science Engineering)", institute="Sri Sivani Engineering College", score="8.7 CGPA", year="Present", order=0),
    EducationEntry(degree="Senior Secondary", institute="Vasavi Junior College", score="79%", year="2021 - 2023", order=1),
    EducationEntry(degree="Secondary", institute="SSC Board", score="98%", year="2021", order=2),
])
Skill.objects.bulk_create([Skill(name=name, category=category, level=level, icon=icon) for name, category, level, icon in SKILLS])

for index, item in enumerate(PROJECTS):
    techs = react_techs(item["tech"]) if item["title"] in REACT_PROJECTS else item["tech"]
    project = Project.objects.create(
        title=item["title"], slug=slugify(item["title"]), tagline=item["tagline"], overview=item["overview"], description=item["overview"],
        features="\n".join(item["features"]), role=item["role"], tech_stack=", ".join(name for name, _, _ in techs),
        date_label=item["date"], live_url=item["url"], github_url="", emoji=item["emoji"],
        accent=("#0a88a6", "#cf8b55", "#40bde0", "#066f89", "#cf8b55", "#0a88a6")[index], order=index,
    )
    for name, percent, note in techs:
        ProjectTech.objects.create(project=project, name=name, percent=percent, note=note, icon=TECH_ICONS.get(name.lower(), ""))

Internship.objects.create(
    role="Python Full Stack Developer Intern", company="Datavalley", period="Present",
    description="Gaining practical experience in frontend development, backend integration and database connectivity.",
    responsibilities="Working as a Python Full Stack Developer Intern, gaining practical experience in frontend development, backend integration and database connectivity.\nSuccessfully completed the AI Smart Emergency Communication System project as part of the internship, an AI-powered platform for emergency communication and alert management.\nWorked with Python, Django, JavaScript, HTML, CSS and database technologies to implement and integrate application features.",
    tech_stack="Python, Django, JavaScript, HTML, CSS",
)
Certification.objects.bulk_create([
    Certification(title="Frontend Development Workshop", issuer="Brain O Vision", status="Completed"),
    Certification(title="Intensive Frontend Development Workshop", issuer="Zentro Bytes", status="Participated"),
    Certification(title="AWS Cloud Computing Workshop", issuer="AWS", status="Completed", description="Foundational knowledge in cloud technologies"),
])
Achievement.objects.bulk_create([
    Achievement(title="Google One-Day Hackathon", description="Actively participated, focused on innovative problem-solving."),
    Achievement(title="3-Day Hackathon, Vijayawada", description="Earned a participation certification."),
])
Activity.objects.create(
    title="Content Creator on Instagram", subtitle="@divyasriinsights",
    description="Sharing educational and technology-related content and managing audience engagement through short-form digital content and informative videos.",
    link_url=INSTAGRAM_URL, link_label="Follow",
)
print(f"Seeded {len(PROJECTS)} projects, {len(SKILLS)} skills and {len(REACT_PROJECTS)} React project(s).")
print(f"Profile photo {'attached' if photo_attached else 'not found'}; resume {'attached' if resume_attached else 'not found'}.")
