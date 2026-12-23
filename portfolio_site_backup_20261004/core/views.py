from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactMessageForm
from .models import (
    Achievement,
    Activity,
    Certification,
    EducationEntry,
    Internship,
    Project,
    SiteProfile,
    Skill,
)


def index(request):
    profile, _ = SiteProfile.objects.get_or_create(pk=1)
    form = ContactMessageForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for reaching out. Your message has been sent.")
        else:
            messages.error(request, "Please check your details and try sending your message again.")
        return redirect("/#contact")

    skills = Skill.objects.all()
    skill_groups = {
        category: skills.filter(category=category)
        for category, _ in Skill.Category.choices
    }
    context = {
        "profile": profile,
        "educations": EducationEntry.objects.all(),
        "skills": skills,
        "skill_groups": skill_groups,
        "projects": Project.objects.all(),
        "certifications": Certification.objects.all(),
        "internships": Internship.objects.all(),
        "achievements": Achievement.objects.all(),
        "activities": Activity.objects.all(),
        "form": form,
    }
    return render(request, "index.html", context)