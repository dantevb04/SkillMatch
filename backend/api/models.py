import re
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class UserManager(BaseUserManager):
    """Gestor personalizado para usar el correo electrónico como identificador único."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("El correo electrónico es obligatorio.")
        email = self.normalize_email(email)
        extra_fields.setdefault("username", email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "recruiter")
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Usuario base del sistema con soporte para Candidatos y Reclutadores."""

    ROLE_CHOICES = (
        ("candidate", "Candidato"),
        ("recruiter", "Reclutador / Empresa"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField("Correo electrónico", unique=True)
    role = models.CharField("Rol", max_length=20, choices=ROLE_CHOICES, default="candidate")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"


class CandidateProfile(models.Model):
    """Perfil profesional del candidato sincronizado con el Onboarding y Mi Perfil."""

    EXPERIENCE_CHOICES = (
        ("student", "Estudiante"),
        ("graduate", "Recién graduado"),
        ("worker", "Trabajador con experiencia"),
    )

    INTEREST_CHOICES = (
        ("active", "Buscando empleo activamente"),
        ("maybe", "Abierto a nuevas oportunidades"),
        ("no", "No disponible por ahora"),
    )

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile", primary_key=True
    )
    full_name = models.CharField("Nombre y apellido", max_length=255)
    position = models.CharField("Cargo o titulación", max_length=255)
    academic_degree = models.CharField(
        "Titulación académica",
        max_length=80,
        default="estudiante_universitario",
        blank=True,
    )
    location = models.CharField("Ubicación", max_length=255)
    experience = models.CharField(
        "Nivel de experiencia", max_length=30, choices=EXPERIENCE_CHOICES, default="student"
    )
    job_interest = models.CharField(
        "Estado de búsqueda", max_length=30, choices=INTEREST_CHOICES, default="active"
    )
    remote = models.BooleanField("Interés en teletrabajo", default=False)
    skills = models.JSONField("Habilidades del candidato", default=list, blank=True)
    preferred_jobs = models.JSONField("Cargos preferidos", default=list, blank=True)
    preferred_locations = models.JSONField("Ubicaciones preferidas", default=list, blank=True)
    work_preferences = models.JSONField("Preferencias laborales", default=list, blank=True)
    updated_at = models.DateTimeField("Última actualización", auto_now=True)

    class Meta:
        verbose_name = "Perfil de Candidato"
        verbose_name_plural = "Perfiles de Candidatos"

    def __str__(self):
        return f"{self.full_name} - {self.position}"


class Job(models.Model):
    """Oferta laboral publicada por una empresa o reclutador."""

    COLOR_CHOICES = (
        ("lavender", "Lavanda"),
        ("peach", "Durazno"),
        ("blue", "Azul"),
        ("green", "Verde"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recruiter = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="published_jobs", null=True, blank=True
    )
    company = models.CharField("Nombre de la empresa", max_length=255)
    initials = models.CharField("Iniciales de la empresa", max_length=5)
    title = models.CharField("Título del puesto", max_length=255)
    category = models.CharField("Categoría", max_length=100)
    location = models.CharField("Ubicación", max_length=255)
    job_type = models.CharField("Tipo de jornada", max_length=100, default="Tiempo completo")
    color = models.CharField("Color corporativo", max_length=20, choices=COLOR_CHOICES, default="lavender")
    description = models.TextField("Descripción del puesto")
    salary = models.CharField("Salario estimado", max_length=100, blank=True)
    experience_level = models.CharField("Nivel requerido", max_length=100, default="Junior")
    skills = models.JSONField("Habilidades requeridas", default=list, blank=True)
    is_active = models.BooleanField("Oferta activa", default=True)
    created_at = models.DateTimeField("Fecha de publicación", auto_now_add=True)

    class Meta:
        verbose_name = "Oferta de Empleo"
        verbose_name_plural = "Ofertas de Empleo"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} en {self.company}"

    def save(self, *args, **kwargs):
        self.title = re.sub(r"\s*\[demo\]\s*", " ", self.title, flags=re.IGNORECASE).strip()
        super().save(*args, **kwargs)


class Application(models.Model):
    """Postulación sencilla de un candidato a una oferta laboral."""

    STATUS_CHOICES = (
        ("pending", "Postulado"),
        ("reviewed", "En revisión"),
        ("accepted", "Seleccionado"),
        ("rejected", "Rechazado"),
        ("withdrawn", "Anulada"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    match_score = models.PositiveIntegerField("Porcentaje de afinidad", default=0)
    status = models.CharField("Estado", max_length=20, choices=STATUS_CHOICES, default="pending")
    hidden_from_candidate = models.BooleanField("Oculta del historial del candidato", default=False)
    applied_at = models.DateTimeField("Fecha de postulación", auto_now_add=True)

    class Meta:
        verbose_name = "Postulación"
        verbose_name_plural = "Postulaciones"
        constraints = [
            models.UniqueConstraint(
                fields=("job", "candidate"),
                condition=~models.Q(status="withdrawn"),
                name="one_active_application_per_candidate_job",
            )
        ]
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.candidate.email} -> {self.job.title} ({self.match_score}%)"


class SavedJob(models.Model):
    """Oferta laboral guardada por un candidato para revisarla posteriormente."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="saved_by")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_jobs")
    saved_at = models.DateTimeField("Fecha de guardado", auto_now_add=True)

    class Meta:
        verbose_name = "Empleo Guardado"
        verbose_name_plural = "Empleos Guardados"
        unique_together = ("job", "user")
        ordering = ["-saved_at"]

    def __str__(self):
        return f"{self.user.email} guardó {self.job.title}"


class Notification(models.Model):
    """Notificación persistente asociada a un evento real de una postulación."""

    EVENT_CHOICES = (
        ("application_received", "Nueva postulación"),
        ("application_status", "Cambio de estado"),
        ("application_withdrawn", "Postulación anulada"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    related_application = models.ForeignKey(
        Application,
        on_delete=models.SET_NULL,
        related_name="notifications",
        null=True,
        blank=True,
    )
    event_type = models.CharField(max_length=32, choices=EVENT_CHOICES)
    # Evita repetir avisos de postulación; las transiciones usan claves únicas por evento.
    event_key = models.CharField(max_length=200, unique=True)
    title = models.CharField(max_length=160)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["recipient", "is_read", "-created_at"])]

    def __str__(self):
        return f"{self.title} — {self.recipient.email}"
