from django.db import migrations, models
from django.utils.text import slugify


def populate_project_slugs(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    used_slugs = set()
    for project in Project.objects.order_by("pk"):
        base_slug = slugify(project.title)[:170] or f"project-{project.pk}"
        candidate = base_slug
        suffix = 2
        while candidate in used_slugs:
            suffix_text = f"-{suffix}"
            candidate = f"{base_slug[:180 - len(suffix_text)]}{suffix_text}"
            suffix += 1
        used_slugs.add(candidate)
        Project.objects.filter(pk=project.pk).update(slug=candidate)


def clear_project_slugs(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.update(slug=None)


class Migration(migrations.Migration):
    dependencies = [("core", "0003_activity_subtitle_certification_status_and_more")]

    operations = [
        migrations.AddField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, max_length=180, null=True, unique=True),
        ),
        migrations.RunPython(populate_project_slugs, clear_project_slugs),
        migrations.AlterField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, max_length=180, unique=True),
        ),
    ]