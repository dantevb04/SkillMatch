from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, CandidateProfile, Job, Application, SavedJob


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "role", "is_staff", "date_joined")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("email",)
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Información de Rol", {"fields": ("role",)}),
        ("Permisos", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "role", "password1", "password2"),
            },
        ),
    )


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "location", "experience", "job_interest", "remote", "updated_at")
    list_filter = ("experience", "job_interest", "remote")
    search_fields = ("full_name", "position", "location", "user__email")


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "category", "location", "job_type", "salary", "is_active", "created_at")
    list_filter = ("category", "job_type", "is_active")
    search_fields = ("title", "company", "description", "location")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("candidate", "job", "match_score", "status", "applied_at")
    list_filter = ("status", "applied_at")
    search_fields = ("candidate__email", "job__title", "job__company")


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ("user", "job", "saved_at")
    list_filter = ("saved_at",)
    search_fields = ("user__email", "job__title", "job__company")