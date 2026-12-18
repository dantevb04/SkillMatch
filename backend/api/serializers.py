from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from .affinity import calculate_job_affinity
from .catalogs import (
    DEGREE_BY_VALUE,
    normalize_text,
    resolve_academic_degree,
    resolve_location,
    resolve_position,
    resolve_skill,
    resolve_work_preference,
)
from .models import Application, CandidateProfile, Job, Notification, SavedJob, User


def _validate_catalog_list(
    items,
    resolver,
    field_label: str,
    max_items: int,
    sort_result: bool = True,
) -> list[str]:
    """Valida, normaliza y elimina duplicados de una lista contra un catálogo oficial."""
    if items is None:
        return []
    if not isinstance(items, list):
        raise serializers.ValidationError(f"{field_label} debe ser una lista válida.")

    canonical: list[str] = []
    seen_norm: set[str] = set()

    for raw in items:
        text = str(raw).strip()
        if not text:
            continue
        resolved = resolver(text)
        if not resolved:
            raise serializers.ValidationError(
                f"La opción '{text}' en {field_label} no pertenece al catálogo válido del sistema."
            )
        norm = normalize_text(resolved)
        if norm not in seen_norm:
            seen_norm.add(norm)
            canonical.append(resolved)

    if len(canonical) > max_items:
        raise serializers.ValidationError(
            f"Solo puedes seleccionar hasta {max_items} opciones en {field_label}."
        )

    if sort_result:
        canonical.sort(key=normalize_text)
    return canonical


class CandidateProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    academic_degree_label = serializers.SerializerMethodField()

    class Meta:
        model = CandidateProfile
        fields = [
            "email",
            "role",
            "full_name",
            "position",
            "academic_degree",
            "academic_degree_label",
            "location",
            "experience",
            "job_interest",
            "remote",
            "skills",
            "preferred_jobs",
            "preferred_locations",
            "work_preferences",
            "updated_at",
        ]

    def get_academic_degree_label(self, obj):
        entry = DEGREE_BY_VALUE.get(obj.academic_degree or "")
        return entry["label"] if entry else (obj.academic_degree or "No especificado")

    def validate_full_name(self, value):
        cleaned = str(value).strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Ingresa tu nombre y apellido completo.")
        return cleaned

    def validate_location(self, value):
        resolved = resolve_location(value)
        if not resolved:
            raise serializers.ValidationError(
                "Selecciona una ubicación válida de la lista disponible."
            )
        return resolved

    def validate_position(self, value):
        user = getattr(self.instance, "user", None) or self.context.get("user")
        if user and user.role == "recruiter":
            return str(value).strip() or "Reclutador / Empresa"
        resolved = resolve_position(value)
        if not resolved:
            raise serializers.ValidationError(
                "Selecciona un cargo o profesión válida de la lista sugerida."
            )
        return resolved

    def validate_academic_degree(self, value):
        resolved = resolve_academic_degree(value)
        if not resolved:
            raise serializers.ValidationError(
                "Selecciona una titulación académica válida de la lista."
            )
        return resolved

    def validate_skills(self, value):
        return _validate_catalog_list(value, resolve_skill, "habilidades", max_items=12)

    def validate_preferred_jobs(self, value):
        return _validate_catalog_list(value, resolve_position, "cargos preferidos", max_items=5)

    def validate_preferred_locations(self, value):
        return _validate_catalog_list(value, resolve_location, "ubicaciones preferidas", max_items=5)

    def validate_work_preferences(self, value):
        return _validate_catalog_list(
            value, resolve_work_preference, "preferencias laborales", max_items=6
        )


class RegisterOnboardingSerializer(serializers.Serializer):
    """Serializador transaccional para crear Usuario + Perfil validado en un solo paso."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, default="candidate")

    full_name = serializers.CharField(max_length=255)
    position = serializers.CharField(max_length=255, required=False, allow_blank=True)
    academic_degree = serializers.CharField(max_length=80, required=False, allow_blank=True)
    location = serializers.CharField(max_length=255)
    experience = serializers.ChoiceField(
        choices=CandidateProfile.EXPERIENCE_CHOICES, default="student"
    )
    job_interest = serializers.ChoiceField(
        choices=CandidateProfile.INTEREST_CHOICES, default="active"
    )
    remote = serializers.BooleanField(default=False)
    skills = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )
    preferred_jobs = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )
    preferred_locations = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )
    work_preferences = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Este correo electrónico ya está registrado.")
        return value.lower().strip()

    def validate_full_name(self, value):
        cleaned = str(value).strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Ingresa tu nombre y apellido o razón social.")
        return cleaned

    def validate_location(self, value):
        resolved = resolve_location(value)
        if not resolved:
            raise serializers.ValidationError(
                "Selecciona una ubicación válida del catálogo disponible."
            )
        return resolved

    def validate_skills(self, value):
        return _validate_catalog_list(value, resolve_skill, "habilidades", max_items=12)

    def validate_preferred_jobs(self, value):
        return _validate_catalog_list(value, resolve_position, "cargos preferidos", max_items=5)

    def validate_preferred_locations(self, value):
        return _validate_catalog_list(value, resolve_location, "ubicaciones preferidas", max_items=5)

    def validate_work_preferences(self, value):
        return _validate_catalog_list(
            value, resolve_work_preference, "preferencias laborales", max_items=6
        )

    def validate(self, attrs):
        role = attrs.get("role", "candidate")
        if role == "candidate":
            raw_position = attrs.get("position", "")
            resolved_position = resolve_position(raw_position)
            if not resolved_position:
                raise serializers.ValidationError(
                    {"position": "Selecciona un cargo o profesión válida de la lista sugerida."}
                )
            attrs["position"] = resolved_position

            raw_degree = attrs.get("academic_degree", "")
            resolved_degree = resolve_academic_degree(raw_degree)
            if not resolved_degree:
                raise serializers.ValidationError(
                    {"academic_degree": "Selecciona una titulación académica válida de la lista."}
                )
            attrs["academic_degree"] = resolved_degree
        else:
            attrs["position"] = attrs.get("position") or "Reclutador / Empresa"
            attrs["academic_degree"] = "grado_general"
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        email = validated_data.pop("email")
        role = validated_data.pop("role", "candidate")

        with transaction.atomic():
            user = User.objects.create_user(email=email, password=password, role=role)
            CandidateProfile.objects.create(
                user=user,
                full_name=validated_data.get("full_name", "Usuario SkillMatch"),
                position=validated_data.get("position", "Desarrollador web"),
                academic_degree=validated_data.get("academic_degree", "estudiante_universitario"),
                location=validated_data.get("location", "Quito, Ecuador"),
                experience=validated_data.get("experience", "student"),
                job_interest=validated_data.get("job_interest", "active"),
                remote=validated_data.get("remote", False),
                skills=validated_data.get("skills", []),
                preferred_jobs=validated_data.get("preferred_jobs", []),
                preferred_locations=validated_data.get("preferred_locations", []),
                work_preferences=validated_data.get("work_preferences", []),
            )

        return user


class JobSerializer(serializers.ModelSerializer):
    """Serializa las ofertas laborales exactamente con la estructura que espera Astro."""

    type = serializers.CharField(source="job_type")
    postedDate = serializers.SerializerMethodField()
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    experienceLevel = serializers.CharField(source="experience_level")
    matchScore = serializers.SerializerMethodField()
    matchLevel = serializers.SerializerMethodField()
    matchReasons = serializers.SerializerMethodField()
    missingRequirements = serializers.SerializerMethodField()
    hasApplied = serializers.SerializerMethodField()
    applicationStatus = serializers.SerializerMethodField()
    isSaved = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = [
            "id",
            "company",
            "initials",
            "title",
            "category",
            "location",
            "type",
            "color",
            "description",
            "salary",
            "postedDate",
            "createdAt",
            "experienceLevel",
            "skills",
            "matchScore",
            "matchLevel",
            "matchReasons",
            "missingRequirements",
            "hasApplied",
            "applicationStatus",
            "isSaved",
        ]

    def _get_affinity(self, obj):
        cache_key = f"_affinity_{obj.pk}"
        if not hasattr(self, cache_key):
            request = self.context.get("request")
            user = request.user if request else None
            setattr(self, cache_key, calculate_job_affinity(user, obj))
        return getattr(self, cache_key)

    def get_postedDate(self, obj):
        diff = timezone.now() - obj.created_at
        if diff.days <= 0:
            return "Hoy"
        if diff.days == 1:
            return "Hace 1 día"
        return f"Hace {diff.days} días"

    def get_matchScore(self, obj):
        return self._get_affinity(obj)["score"]

    def get_matchLevel(self, obj):
        return self._get_affinity(obj)["level"]

    def get_matchReasons(self, obj):
        return self._get_affinity(obj)["reasons"]

    def get_missingRequirements(self, obj):
        return self._get_affinity(obj)["missing_requirements"]

    def get_hasApplied(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        applied_job_ids = self.context.get("applied_job_ids")
        if applied_job_ids is not None:
            return obj.id in applied_job_ids
        return Application.objects.filter(job=obj, candidate=request.user).exclude(
            status="withdrawn"
        ).exists()

    def get_applicationStatus(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated or request.user.role != "candidate":
            return None
        application_statuses = self.context.get("application_status_by_job_id")
        if application_statuses is not None:
            return application_statuses.get(obj.id)
        application = (
            Application.objects.filter(job=obj, candidate=request.user)
            .exclude(status="withdrawn")
            .only("status")
            .first()
        )
        return application.status if application else None

    def get_isSaved(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        saved_job_ids = self.context.get("saved_job_ids")
        if saved_job_ids is not None:
            return obj.id in saved_job_ids
        return SavedJob.objects.filter(job=obj, user=request.user).exists()


class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    company = serializers.CharField(source="job.company", read_only=True)
    job_location = serializers.CharField(source="job.location", read_only=True)
    job_category = serializers.CharField(source="job.category", read_only=True)
    job_type = serializers.CharField(source="job.job_type", read_only=True)
    job_salary = serializers.CharField(source="job.salary", read_only=True)
    job_experience_level = serializers.CharField(source="job.experience_level", read_only=True)
    job_skills = serializers.JSONField(source="job.skills", read_only=True)
    job_description = serializers.CharField(source="job.description", read_only=True)
    job_initials = serializers.CharField(source="job.initials", read_only=True)
    job_color = serializers.CharField(source="job.color", read_only=True)
    job_is_active = serializers.BooleanField(source="job.is_active", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    candidate_name = serializers.SerializerMethodField()
    candidate_email = serializers.EmailField(source="candidate.email", read_only=True)
    candidate_position = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            "id",
            "job",
            "job_title",
            "company",
            "job_location",
            "job_category",
            "job_type",
            "job_salary",
            "job_experience_level",
            "job_skills",
            "job_description",
            "job_initials",
            "job_color",
            "job_is_active",
            "candidate_name",
            "candidate_email",
            "candidate_position",
            "match_score",
            "status",
            "status_label",
            "applied_at",
        ]
        read_only_fields = ["match_score", "status", "applied_at"]

    def get_candidate_name(self, obj):
        if hasattr(obj.candidate, "profile"):
            return obj.candidate.profile.full_name
        return obj.candidate.email

    def get_candidate_position(self, obj):
        if hasattr(obj.candidate, "profile"):
            return obj.candidate.profile.position
        return "Candidato"


class ApplicationStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Application.STATUS_CHOICES)


class SavedJobSerializer(serializers.ModelSerializer):
    job = JobSerializer(read_only=True)

    class Meta:
        model = SavedJob
        fields = ["id", "saved_at", "job"]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "event_type", "title", "message", "link", "is_read", "created_at"]
        read_only_fields = fields
