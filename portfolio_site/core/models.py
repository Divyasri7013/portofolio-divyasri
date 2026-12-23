import os
from datetime import datetime

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from urllib.parse import quote


TECH_ICONS = {
    "python": "devicon-python-plain colored",
    "javascript": "devicon-javascript-plain colored",
    "html": "devicon-html5-plain colored",
    "css": "devicon-css3-plain colored",
    "react": "devicon-react-original colored",
    "django": "devicon-django-plain",
    "mongodb": "devicon-mongodb-plain colored",
    "mysql": "devicon-mysql-plain colored",
    "aws": "devicon-amazonwebservices-plain-wordmark colored",
    "git": "devicon-git-plain colored",
    "github": "devicon-github-original",
    "vs code": "devicon-vscode-plain colored",
}


class SiteProfile(models.Model):
    name = models.CharField(max_length=120, default="Your Name")
    roles = models.CharField(max_length=500, blank=True)
    role_title = models.CharField(max_length=160, default="Developer")
    intro = models.TextField(blank=True, default="I build thoughtful digital experiences and useful software.")
    about = models.TextField(blank=True)
    photo = models.ImageField(upload_to="profile/", blank=True)
    branch = models.CharField(max_length=160, blank=True)
    college = models.CharField(max_length=180, blank=True)
    university = models.CharField(max_length=180, blank=True, default="JNTU-GV")
    graduation_year = models.CharField(max_length=20, blank=True)
    cgpa = models.CharField("CGPA / Percentage", max_length=40, blank=True)
    languages = models.CharField(max_length=240, blank=True)
    career_goal = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    resume = models.FileField(upload_to="resume/", blank=True)

    class Meta:
        verbose_name = "site profile"
        verbose_name_plural = "site profile"

    def __str__(self):
        return self.name

    def first_name(self):
        return self.name.split()[0] if self.name.split() else "D"

    def roles_list(self):
        return [role.strip() for role in self.roles.split(",") if role.strip()]

    def role_first(self):
        words = self.role_title.split()
        return " ".join(words[:-1])

    def role_last(self):
        words = self.role_title.split()
        return words[-1] if words else ""

    def languages_list(self):
        return [language.strip() for language in self.languages.split(",") if language.strip()]

    @property
    def resume_updated(self):
        if not self.resume:
            return None
        try:
            modified = os.path.getmtime(self.resume.path)
        except (NotImplementedError, OSError, ValueError):
            return None
        return datetime.fromtimestamp(modified, tz=timezone.get_current_timezone())

    @property
    def has_resume(self):
        return self.resume_updated is not None


class EducationEntry(models.Model):
    degree = models.CharField(max_length=180)
    institute = models.CharField(max_length=180)
    score = models.CharField(max_length=80, blank=True)
    year = models.CharField(max_length=40, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.degree} - {self.institute}"


class Skill(models.Model):
    class Category(models.TextChoices):
        PROGRAMMING = "Programming Languages", "Programming Languages"
        FRONTEND = "Frontend Technologies", "Frontend Technologies"
        FRAMEWORKS = "Frameworks", "Frameworks"
        DATABASES = "Databases", "Databases"
        CLOUD = "Cloud Technologies", "Cloud Technologies"
        TOOLS = "Tools & Platforms", "Tools & Platforms"

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=32, choices=Category.choices)
    level = models.PositiveSmallIntegerField(
        default=75, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    icon = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return f"{self.name} ({self.category})"


class Project(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    description = models.TextField()
    tagline = models.CharField(max_length=240, blank=True)
    overview = models.TextField(blank=True)
    features = models.TextField(blank=True, help_text="One feature per line.")
    role = models.CharField(max_length=300, blank=True)
    tech_stack = models.CharField(max_length=300, blank=True, help_text="Separate technologies with commas.")
    date_label = models.CharField(max_length=40, blank=True)
    accent = models.CharField(max_length=7, default="#0a88a6")
    emoji = models.CharField(max_length=12, default="✦")
    image = models.ImageField(upload_to="projects/", blank=True)
    screenshot = models.ImageField(upload_to="projects/", blank=True)
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:170] or "project"
            candidate = base_slug
            suffix = 2
            query = type(self).objects.all()
            if self.pk:
                query = query.exclude(pk=self.pk)
            while query.filter(slug=candidate).exists():
                suffix_text = f"-{suffix}"
                candidate = f"{base_slug[:180 - len(suffix_text)]}{suffix_text}"
                suffix += 1
            self.slug = candidate
        return super().save(*args, **kwargs)

    def tech_list(self):
        return [technology.strip() for technology in self.tech_stack.split(",") if technology.strip()]

    def features_list(self):
        return [feature.strip() for feature in self.features.splitlines() if feature.strip()]

    def cover_url(self):
        image = self.screenshot or self.image
        if image:
            return image.url
        if self.live_url:
            return f"https://s.wordpress.com/mshots/v1/{quote(self.live_url, safe='')}?w=1000&h=650"
        return ""


class ProjectTech(models.Model):
    project = models.ForeignKey(Project, related_name="technologies", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    percent = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    note = models.CharField(max_length=240, blank=True)
    icon = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["-percent", "name"]

    def __str__(self):
        return f"{self.name} ({self.project.title})"

    def icon_class(self):
        return self.icon or TECH_ICONS.get(self.name.lower(), "")


class Certification(models.Model):
    class Status(models.TextChoices):
        COMPLETED = "Completed", "Completed"
        PARTICIPATED = "Participated", "Participated"

    title = models.CharField(max_length=180)
    issuer = models.CharField(max_length=160)
    year = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.COMPLETED)
    description = models.TextField(blank=True)
    credential_url = models.URLField(blank=True)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return self.title


class Internship(models.Model):
    role = models.CharField(max_length=160)
    company = models.CharField(max_length=160)
    period = models.CharField(max_length=80, blank=True)
    description = models.TextField(blank=True)
    responsibilities = models.TextField(blank=True, help_text="One responsibility per line.")
    tech_stack = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.role} at {self.company}"


class Achievement(models.Model):
    title = models.CharField(max_length=180)
    year = models.CharField(max_length=20, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return self.title


class Activity(models.Model):
    title = models.CharField(max_length=180)
    subtitle = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)
    link_url = models.URLField(blank=True)
    link_label = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name_plural = "Extra-curricular activities"

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    message = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"Message from {self.name}"