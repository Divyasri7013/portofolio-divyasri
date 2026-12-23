import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from core.models import (
    Achievement,
    Activity,
    Certification,
    EducationEntry,
    Internship,
    Project,
    SiteProfile,
    Skill,
)


NAME = "Divyasri Pilla"


SiteProfile.objects.update_or_create(
    pk=1,
    defaults={
        "name": NAME,
        "role_title": "Full Stack Developer",
        "branch": "Computer Science Engineering",
        "college": "Sri Sivani Engineering College",
        "university": "JNTU-GV",
        "email": "divyasripilla7@gmail.com",
        "languages": "Telugu, English",
        "intro": "Computer Science Engineering student and aspiring Full Stack Developer building AI-powered, user-focused web applications.",
        "about": (
            "Computer Science Engineering student and aspiring Full Stack Developer with hands-on experience in Python, "
            "JavaScript, HTML, CSS, React, Django, MongoDB, MySQL, and AWS. Strong problem-solving and analytical skills "
            "with a keen interest in developing AI-powered and web-based applications. Passionate about learning new "
            "technologies, solving real-world problems, and building efficient, user-focused solutions."
        ),
        "career_goal": (
            "To grow as a Full Stack Developer building AI-powered, user-focused web applications that solve real-world "
            "problems, while continuously learning new technologies."
        ),
    },
)

for model in (EducationEntry, Skill, Project, Internship, Certification, Achievement, Activity):
    model.objects.all().delete()

EducationEntry.objects.bulk_create(
    [
        EducationEntry(degree="B.Tech (Computer Science Engineering)", institute="Sri Sivani Engineering College", score="", year="Present", order=0),
        EducationEntry(degree="Senior Secondary", institute="Vasavi Junior College", score="79%", year="2021 - 2023", order=1),
        EducationEntry(degree="Secondary", institute="SSC Board", score="98%", year="2021", order=2),
    ]
)

Skill.objects.bulk_create(
    [
        Skill(name="Python", category="Programming Languages", level=80),
        Skill(name="JavaScript", category="Programming Languages", level=75),
        Skill(name="HTML", category="Frontend Technologies", level=90),
        Skill(name="CSS", category="Frontend Technologies", level=85),
        Skill(name="React JS", category="Frameworks", level=65),
        Skill(name="Django", category="Frameworks", level=75),
        Skill(name="MongoDB", category="Databases", level=70),
        Skill(name="MySQL", category="Databases", level=70),
        Skill(name="AWS Cloud Computing", category="Cloud Technologies", level=55),
        Skill(name="Git", category="Tools & Platforms", level=75),
        Skill(name="GitHub", category="Tools & Platforms", level=80),
        Skill(name="VS Code", category="Tools & Platforms", level=90),
    ]
)

Project.objects.bulk_create(
    [
        Project(title="AI Smart Emergency Communication System", description="Developed an AI-powered platform for emergency communication and alert management.", tech_stack="Python, HTML, CSS, JavaScript, Django", date_label="Jun 2026", order=0),
        Project(title="AI Career Guidance", description="Developed an AI-powered platform for personalized career guidance and resume analysis.", tech_stack="HTML, CSS, JavaScript, Python, Gemini API", date_label="Sep 2026", order=1),
        Project(title="Spend Wise - Expense Tracker", description="Developed a full stack expense management application with responsive dashboard features.", tech_stack="HTML, CSS, JavaScript, MongoDB", date_label="Mar 2026", order=2),
        Project(title="Weather API Application", description="Built a real-time weather application using API integration and dynamic frontend updates.", tech_stack="HTML, CSS, JavaScript, Weather API", date_label="Jul 2025", order=3),
        Project(title="Memory Card Game", description="Developed an interactive browser-based memory game with responsive gameplay features.", tech_stack="HTML, CSS, JavaScript", date_label="Apr 2025", order=4),
        Project(title="Agriculture Information Website", description="Designed a responsive agriculture-focused information website with user-friendly interface.", tech_stack="HTML, CSS, JavaScript", date_label="Oct 2024", order=5),
    ]
)

Internship.objects.create(
    role="Python Full Stack Developer Intern",
    company="Datavalley",
    period="Present",
    description=(
        "Working on an AI Smart Emergency Communication System project. Contributing to frontend development, "
        "backend integration, and database connectivity."
    ),
)

Certification.objects.bulk_create(
    [
        Certification(title="Frontend Development Workshop", issuer="Brain O Vision", description="Completed."),
        Certification(title="Intensive Frontend Development Workshop", issuer="Zentro Bytes", description="Participated."),
        Certification(title="AWS Cloud Computing Workshop", issuer="AWS", description="Completed, with foundational knowledge in cloud technologies."),
    ]
)

Achievement.objects.bulk_create(
    [
        Achievement(title="Google One-Day Hackathon", description="Actively participated, focused on innovative problem-solving."),
        Achievement(title="3-Day Hackathon, Vijayawada", description="Earned participation certification."),
    ]
)

Activity.objects.create(
    title="Content Creator on Instagram",
    description=(
        "Sharing educational and technology-related content; managed audience engagement through short-form digital "
        "content and informative videos."
    ),
    link_url="https://instagram.com/divyasriinsights",
    link_label="@divyasriinsights",
)

print("Portfolio profile and sample content seeded successfully.")
