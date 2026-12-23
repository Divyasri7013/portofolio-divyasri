import logging
import time

from django.conf import settings
from django.core.mail import EmailMessage
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import render
from django.core.validators import validate_email
from django.templatetags.static import static
from django.views.decorators.http import require_POST

from .forms import ContactMessageForm
from .models import (
    Achievement,
    Activity,
    Certification,
    EducationEntry,
    Internship,
    Project,
    ProjectTech,
    SiteProfile,
    Skill,
    TECH_ICONS,
)

logger = logging.getLogger(__name__)


def _log_email_failure(action, error):
    error_message = str(error)
    if settings.EMAIL_HOST_PASSWORD:
        error_message = error_message.replace(settings.EMAIL_HOST_PASSWORD, "[redacted]")
    safe_error = RuntimeError(error_message)
    logger.exception(
        "%s failed (%s): %s",
        action,
        type(error).__name__,
        error_message,
        exc_info=(RuntimeError, safe_error, error.__traceback__),
    )


def index(request):
    profile, _ = SiteProfile.objects.get_or_create(pk=1)
    name_parts = profile.name.split()
    form = ContactMessageForm()
    skills = Skill.objects.all()
    internships = list(Internship.objects.all())
    internship_cards = [
        {
            "internship": internship,
            "highlights": [
                line.strip()
                for line in internship.description.replace("\r\n", "\n").splitlines()
                if line.strip()
            ] + [
                line.strip()
                for line in internship.responsibilities.splitlines()
                if line.strip()
            ],
            "technologies": [
                {
                    "name": technology.strip(),
                    "icon": TECH_ICONS.get(technology.strip().lower(), ""),
                }
                for technology in internship.tech_stack.split(",")
                if technology.strip()
            ],
        }
        for internship in internships
    ]
    education_journey = EducationEntry.objects.order_by("year", "id")
    about_paragraphs = [paragraph.strip() for paragraph in profile.about.replace("\r\n", "\n").split("\n\n") if paragraph.strip()]
    projects = list(Project.objects.prefetch_related("technologies"))
    aliases = {"react js": "react", "aws cloud computing": "aws", "javascript": "javascript"}

    def canonical(value):
        normalized = " ".join(value.lower().replace("-", " ").split())
        return aliases.get(normalized, normalized)

    for skill in skills:
        icon_key = aliases.get(skill.name.strip().lower(), skill.name.strip().lower())
        skill.icon_class = skill.icon.strip() or TECH_ICONS.get(
            skill.name.strip().lower(), ""
        )
        skill.tool_icon_class = skill.icon.strip() or TECH_ICONS.get(icon_key, "")
        skill.icon_light = any(
            icon_name in f"{skill.name} {skill.tool_icon_class}".lower()
            for icon_name in ("django", "github", "flask")
        )
        skill.used_in = [
            project for project in projects
            if canonical(skill.name) in {
                canonical(tech.name) for tech in project.technologies.all()
            } | {canonical(tech) for tech in project.tech_list()}
        ]
    skill_category_count = len({skill.category for skill in skills if skill.category})
    skill_groups = {
        category: skills.filter(category=category)
        for category, _ in Skill.Category.choices
    }
    palette_sections = [
        {"label": label, "key": key}
        for key, label in (
            ("education", "Education"), ("skills", "Skills"), ("projects", "Projects"),
            ("internships", "Internships"), ("certifications", "Certifications"),
            ("achievements", "Achievements"), ("activities", "Extra-Curricular"),
            ("goal", "Career Goal"), ("resume", "Resume"), ("contact", "Contact"),
            ("profile", "Quick Profile"), ("about", "About"),
        )
    ]
    palette_links = [
        {"label": label, "url": value}
        for label, value in (
            ("LinkedIn", profile.linkedin), ("GitHub", profile.github),
            ("Instagram", profile.instagram), ("Email", f"mailto:{profile.email}" if profile.email else ""),
        )
        if value
    ]
    palette_actions = [{"label": "Toggle theme", "action": "theme"}, {"label": "Share portfolio", "action": "share"}]
    if profile.email:
        palette_actions.append({"label": "Copy email", "action": "copy-email", "value": profile.email})
    if profile.has_resume:
        palette_actions.append({"label": "Download resume", "action": "download-resume", "value": profile.resume.url})
    context = {
        "profile": profile,
        "profile_given_names": " ".join(name_parts[:-1]) if len(name_parts) > 1 else profile.name,
        "profile_last_name": name_parts[-1] if name_parts else "",
        "about_paragraphs": about_paragraphs,
        "education_journey": education_journey,
        "workshop_count": Certification.objects.filter(title__icontains="workshop").count(),
        "educations": EducationEntry.objects.all(),
        "skills": skills,
        "skill_groups": skill_groups,
        "skill_category_count": skill_category_count,
        "projects": projects,
        "internships": internships,
        "internship_cards": internship_cards,
        "certifications": Certification.objects.all(),
        "achievements": Achievement.objects.all(),
        "activities": Activity.objects.all(),
        "form": form,
        "canonical_url": request.build_absolute_uri(request.path),
        "og_image_url": request.build_absolute_uri(static("img/og-default.jpg")),
        "palette_data": {
            "profile_name": profile.name,
            "sections": palette_sections,
            "projects": [
                {"label": project.title, "id": project.id, "slug": project.slug, "url": project.live_url}
                for project in projects
            ],
            "links": palette_links,
            "actions": palette_actions,
        },
    }
    return render(request, "index.html", context)


@require_POST
def contact(request):
    form = ContactMessageForm(request.POST)
    now = time.time()
    previous = request.session.get("last_contact_at", 0)
    if now - previous < 30:
        return JsonResponse({"ok": False, "message": "Please wait a moment before sending another message."}, status=429)
    if not form.is_valid():
        return JsonResponse({"ok": False, "message": "Please check your details and try again.", "errors": form.errors.get_json_data()}, status=400)
    if form.cleaned_data.get("website"):
        return JsonResponse({"ok": False, "message": "Message could not be sent."}, status=400)

    message = form.save()
    request.session["last_contact_at"] = now
    owner_email_sent = False
    visitor_name = message.name.replace("\r", "").replace("\n", "")
    visitor_email = message.email.replace("\r", "").replace("\n", "").strip()
    profile_email = SiteProfile.objects.filter(pk=1).values_list("email", flat=True).first()
    receiver = next(
        (
            candidate.strip()
            for candidate in (settings.CONTACT_RECEIVER_EMAIL, profile_email, settings.EMAIL_HOST_USER)
            if candidate and candidate.strip()
        ),
        "",
    )

    try:
        if settings.EMAIL_BACKEND != "django.core.mail.backends.smtp.EmailBackend":
            raise RuntimeError("The active email backend is not SMTP; restart the server after configuring Gmail.")
        if not receiver:
            raise ValueError("No owner email is configured in CONTACT_RECEIVER_EMAIL, SiteProfile.email, or EMAIL_HOST_USER.")
        sent_count = EmailMessage(
            subject=f"New portfolio message from {visitor_name}",
            body=message.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[receiver],
            reply_to=[visitor_email],
        ).send(fail_silently=False)
        if sent_count < 1:
            raise RuntimeError("The email backend reported that no owner notification was sent.")
        owner_email_sent = True
    except Exception as error:
        _log_email_failure("Portfolio owner notification email", error)

    try:
        validate_email(visitor_email)
    except ValidationError as error:
        _log_email_failure("Visitor auto-reply skipped because the email address is invalid", error)
    else:
        try:
            if settings.EMAIL_BACKEND != "django.core.mail.backends.smtp.EmailBackend":
                raise RuntimeError("The active email backend is not SMTP; restart the server after configuring Gmail.")
            sent_count = EmailMessage(
                subject="Thanks for reaching out",
                body="Thanks for reaching out, I'll get back to you soon.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[visitor_email],
            ).send(fail_silently=False)
            if sent_count < 1:
                raise RuntimeError("The email backend reported that no visitor auto-reply was sent.")
        except Exception as error:
            _log_email_failure("Portfolio visitor auto-reply email", error)

    response_message = (
        "Your message was sent successfully."
        if owner_email_sent
        else "Your message was saved, but I could not email it. I will still see it in my dashboard."
    )
    return JsonResponse({"ok": True, "email_sent": owner_email_sent, "message": response_message})