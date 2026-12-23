from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class SiteProfile(models.Model):
    name = models.CharField(max_length=120, default="Your Name")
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
    email = models.EmailField(blank=True)
    resume = models.FileField(upload_to="resume/", blank=True)

    class Meta:
        verbose_name = "site profile"
        verbose_name_plural = "site profile"

    def __str__(self):
        return self.name

    def role_first(self):
        words = self.role_title.split()
        return " ".join(words[:-1])

    def role_last(self):
        words = self.role_title.split()
        return words[-1] if words else ""

    def languages_list(self):
        return [language.strip() for language in self.languages.split(",") if language.strip()]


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

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return f"{self.name} ({self.category})"


class Project(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField()
    tech_stack = models.CharField(max_length=300, blank=True, help_text="Separate technologies with commas.")
    date_label = models.CharField(max_length=40, blank=True)
    image = models.ImageField(upload_to="projects/", blank=True)
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.title

    def tech_list(self):
        return [technology.strip() for technology in self.tech_stack.split(",") if technology.strip()]


class Certification(models.Model):
    title = models.CharField(max_length=180)
    issuer = models.CharField(max_length=160)
    year = models.CharField(max_length=20, blank=True)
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