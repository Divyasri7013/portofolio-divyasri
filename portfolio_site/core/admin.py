from django.contrib import admin

from .models import (
    Achievement,
    Activity,
    Certification,
    ContactMessage,
    EducationEntry,
    Internship,
    Project,
    ProjectTech,
    SiteProfile,
    Skill,
)


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Introduction", {"fields": ("name", "roles", "role_title", "intro", "about", "photo", "languages")} ),
        ("Education", {"fields": ("branch", "college", "university", "graduation_year", "cgpa")} ),
        ("More about you", {"fields": ("career_goal", "linkedin", "github", "instagram", "email", "resume")} ),
    )

    def has_add_permission(self, request):
        return not SiteProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.pk = 1
        super().save_model(request, obj, form, change)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "level")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(EducationEntry)
class EducationEntryAdmin(admin.ModelAdmin):
    list_display = ("degree", "institute", "score", "year", "order")
    list_display_links = ("degree",)
    ordering = ("order",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    class ProjectTechInline(admin.TabularInline):
        model = ProjectTech
        extra = 0

    list_display = ("title", "date_label", "order")
    search_fields = ("title", "description", "tech_stack")
    ordering = ("order", "-created")
    inlines = (ProjectTechInline,)


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "year")
    search_fields = ("title", "issuer")


@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ("role", "company", "period")
    search_fields = ("role", "company")


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "year")
    search_fields = ("title",)


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("title", "link_label")
    search_fields = ("title", "description")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created")
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "message", "created")

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False