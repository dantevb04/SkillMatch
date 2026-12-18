import uuid

from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .affinity import calculate_job_affinity
from .catalogs import get_public_catalogs_payload, normalize_text, resolve_location
from .models import Application, CandidateProfile, Job, Notification, SavedJob
from .serializers import (
    ApplicationSerializer,
    ApplicationStatusSerializer,
    CandidateProfileSerializer,
    JobSerializer,
    NotificationSerializer,
    RegisterOnboardingSerializer,
    SavedJobSerializer,
)


def get_tokens_for_user(user):
    """Genera par de tokens JWT para el usuario."""
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def _user_job_context(request) -> dict:
    context = {"request": request}
    if request.user.is_authenticated and request.user.role == "candidate":
        # Only a non-withdrawn application blocks another application. A withdrawn
        # record remains in the candidate's history but does not block applying again.
        application_statuses = {}
        for job_id, application_status in (
            Application.objects.filter(
                candidate=request.user,
                status__in=("pending", "reviewed", "accepted", "rejected"),
            )
            .order_by("-applied_at")
            .values_list("job_id", "status")
        ):
            application_statuses.setdefault(job_id, application_status)
        context["applied_job_ids"] = set(application_statuses)
        context["application_status_by_job_id"] = application_statuses
        context["saved_job_ids"] = set(
            SavedJob.objects.filter(user=request.user).values_list("job_id", flat=True)
        )
    return context


class CatalogListView(APIView):
    """Expone los catálogos oficiales de ubicaciones, cargos, titulaciones, habilidades y preferencias."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response(get_public_catalogs_payload(), status=status.HTTP_200_OK)


class RegisterView(APIView):
    """Endpoint para registrar usuario + perfil completo desde el Onboarding."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterOnboardingSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = get_tokens_for_user(user)
            profile_data = None
            if hasattr(user, "profile"):
                profile_data = CandidateProfileSerializer(user.profile).data

            return Response(
                {
                    "message": "Registro completado con éxito.",
                    "tokens": tokens,
                    "user": {
                        "id": str(user.id),
                        "email": user.email,
                        "role": user.role,
                    },
                    "profile": profile_data,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Endpoint para inicio de sesión con correo electrónico y contraseña."""

    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        password = request.data.get("password", "")

        if not email or not password:
            return Response(
                {"error": "Ingresa tu correo electrónico y contraseña."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(request, username=email, password=password)
        if not user:
            return Response(
                {"error": "Credenciales incorrectas. Verifica tu correo o contraseña."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        tokens = get_tokens_for_user(user)
        profile_data = None
        if hasattr(user, "profile"):
            profile_data = CandidateProfileSerializer(user.profile).data

        return Response(
            {
                "message": "Inicio de sesión exitoso.",
                "tokens": tokens,
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "role": user.role,
                },
                "profile": profile_data,
            },
            status=status.HTTP_200_OK,
        )


class ProfileView(APIView):
    """Permite consultar y editar el perfil profesional del usuario autenticado."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if not hasattr(user, "profile"):
            return Response(
                {
                    "email": user.email,
                    "role": user.role,
                    "full_name": user.email.split("@")[0],
                    "position": "Reclutador / Empresa" if user.role == "recruiter" else "Desarrollador web",
                    "academic_degree": "estudiante_universitario",
                    "academic_degree_label": "Estudiante Universitario (En curso)",
                    "location": "Quito, Ecuador",
                    "experience": "student",
                    "job_interest": "active",
                    "remote": False,
                    "skills": [],
                    "preferred_jobs": [],
                    "preferred_locations": [],
                    "work_preferences": [],
                },
                status=status.HTTP_200_OK,
            )

        serializer = CandidateProfileSerializer(user.profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        existing_profile = getattr(user, "profile", None)

        if existing_profile:
            serializer = CandidateProfileSerializer(
                existing_profile,
                data=request.data,
                partial=True,
                context={"user": user},
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Si el usuario aún no tenía perfil, validar primero antes de crear
        serializer = CandidateProfileSerializer(
            data=request.data,
            context={"user": user},
        )
        if serializer.is_valid():
            profile = CandidateProfile.objects.create(
                user=user,
                **serializer.validated_data,
            )
            return Response(
                CandidateProfileSerializer(profile).data,
                status=status.HTTP_200_OK,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobListCreateView(APIView):
    """Lista las ofertas laborales con filtros combinados o permite publicar una nueva (Reclutadores)."""

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get(self, request):
        queryset = Job.objects.filter(is_active=True)

        category = request.query_params.get("category", "").strip()
        query = request.query_params.get("q", "").strip()
        location = request.query_params.get("location", "").strip()
        modality = request.query_params.get("modality", "").strip()
        job_type = request.query_params.get("job_type", "").strip()
        sort_by = request.query_params.get("sort", "default").strip()

        if category and normalize_text(category) != "todas":
            cat_norm = normalize_text(category)
            matching_ids = [
                job.id for job in queryset if normalize_text(job.category) == cat_norm
            ]
            queryset = queryset.filter(id__in=matching_ids)

        if job_type and normalize_text(job_type) not in ("todos", "todas"):
            jt_norm = normalize_text(job_type)
            matching_ids = [
                job.id for job in queryset if normalize_text(job.job_type) == jt_norm
            ]
            queryset = queryset.filter(id__in=matching_ids)

        if modality and normalize_text(modality) != "todas":
            mod_norm = normalize_text(modality)
            if mod_norm == "hibrido":
                queryset = queryset.filter(
                    Q(location__icontains="híbrido")
                    | Q(location__icontains="hibrido")
                    | Q(job_type__icontains="híbrido")
                    | Q(job_type__icontains="hibrido")
                )
            elif mod_norm == "remoto":
                queryset = queryset.filter(
                    Q(location__icontains="remoto") | Q(job_type__icontains="remoto")
                )
            elif mod_norm == "presencial":
                queryset = queryset.exclude(
                    Q(location__icontains="remoto")
                    | Q(location__icontains="híbrido")
                    | Q(location__icontains="hibrido")
                )

        if sort_by == "oldest":
            queryset = queryset.order_by("created_at")
        else:
            queryset = queryset.order_by("-created_at")

        jobs = list(queryset)

        if query:
            q_norm = normalize_text(query)
            jobs = [
                j
                for j in jobs
                if q_norm in normalize_text(j.title)
                or q_norm in normalize_text(j.company)
                or q_norm in normalize_text(j.description)
                or q_norm in normalize_text(j.category)
                or any(q_norm in normalize_text(s) for s in (j.skills or []))
            ]

        if location:
            loc_norm = normalize_text(location)
            loc_city_part = loc_norm.split(",")[0].strip()
            jobs = [
                j
                for j in jobs
                if loc_norm in normalize_text(j.location)
                or (loc_city_part and loc_city_part in normalize_text(j.location))
            ]

        context = _user_job_context(request)
        serializer = JobSerializer(jobs, many=True, context=context)
        data = serializer.data

        if sort_by == "high-match":
            data.sort(key=lambda item: item.get("matchScore", 0), reverse=True)
        elif sort_by == "low-match":
            data.sort(key=lambda item: item.get("matchScore", 0))

        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role != "recruiter":
            return Response(
                {"error": "Solo las cuentas de empresa o reclutador pueden publicar ofertas."},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data
        company_name = str(data.get("company", "")).strip()
        title = str(data.get("title", "")).strip()
        raw_location = str(data.get("location", "")).strip()
        description = str(data.get("description", "")).strip()

        if not company_name or not title or not raw_location or not description:
            return Response(
                {"error": "Los campos empresa, título, ubicación y descripción son obligatorios."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        resolved_loc = resolve_location(raw_location) or raw_location

        valid_colors = {choice[0] for choice in Job.COLOR_CHOICES}
        color = str(data.get("color", "lavender")).strip()
        if color not in valid_colors:
            color = "lavender"

        raw_skills = data.get("skills", [])
        if not isinstance(raw_skills, list):
            return Response(
                {"error": "El campo skills debe ser una lista de habilidades."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        skills = [str(s).strip() for s in raw_skills if str(s).strip()]

        initials = ("".join([word[0] for word in company_name.split()[:2]]).upper() or "EM")[:5]

        job = Job.objects.create(
            recruiter=request.user,
            company=company_name[:255],
            initials=initials,
            title=title[:255],
            category=str(data.get("category", "Tecnología")).strip()[:100] or "Tecnología",
            location=resolved_loc[:255],
            job_type=str(data.get("type", "Tiempo completo")).strip()[:100] or "Tiempo completo",
            color=color,
            description=description,
            salary=str(data.get("salary", "A convenir")).strip()[:100] or "A convenir",
            experience_level=str(data.get("experienceLevel", "Junior")).strip()[:100] or "Junior",
            skills=skills,
        )

        serializer = JobSerializer(job, context=_user_job_context(request))
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class JobDetailView(APIView):
    """Obtiene el detalle de una oferta laboral activa específica."""

    permission_classes = [AllowAny]

    def get(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id, is_active=True)
        except Job.DoesNotExist:
            return Response(
                {"error": "La oferta laboral no existe o ya no está disponible."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = JobSerializer(job, context=_user_job_context(request))
        return Response(serializer.data, status=status.HTTP_200_OK)


class ApplyJobView(APIView):
    """Registra una postulación de un candidato a una oferta específica evitando duplicados."""

    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo las cuentas de candidato pueden postularse a vacantes."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            with transaction.atomic():
                # Locking the offer serializes concurrent apply requests to that offer.
                # The partial unique constraint below remains the final database guard.
                job = Job.objects.select_for_update().get(id=job_id, is_active=True)
                existing = Application.objects.filter(
                    job=job,
                    candidate=request.user,
                ).exclude(status="withdrawn").first()
                if existing:
                    return Response(
                        {
                            "error": "Ya tienes una postulación activa a esta oferta.",
                            "already_applied": True,
                            "application": ApplicationSerializer(existing).data,
                        },
                        status=status.HTTP_409_CONFLICT,
                    )

                affinity = calculate_job_affinity(request.user, job)
                application = Application.objects.create(
                    job=job,
                    candidate=request.user,
                    match_score=affinity["score"],
                    status="pending",
                )
                if job.recruiter_id:
                    candidate_name = getattr(
                        getattr(request.user, "profile", None), "full_name", request.user.email
                    )
                    Notification.objects.get_or_create(
                        event_key=f"application-received:{application.pk}",
                        defaults={
                            "recipient_id": job.recruiter_id,
                            "related_application": application,
                            "event_type": "application_received",
                            "title": "Nueva postulación",
                            "message": f"{candidate_name} se postuló a «{job.title}».",
                            "link": "/empresas",
                        },
                    )
        except Job.DoesNotExist:
            return Response(
                {"error": "La oferta laboral no existe o ya no está disponible."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except IntegrityError:
            # Another request may have won the race before the offer lock was acquired.
            existing = Application.objects.filter(
                job_id=job_id,
                candidate=request.user,
            ).exclude(status="withdrawn").first()
            if not existing:
                raise
            return Response(
                {
                    "error": "Ya tienes una postulación activa a esta oferta.",
                    "already_applied": True,
                    "application": ApplicationSerializer(existing).data,
                },
                status=status.HTTP_409_CONFLICT,
            )

        serializer = ApplicationSerializer(application)
        return Response(
            {
                "message": "¡Postulación registrada con éxito!",
                "application": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class MyApplicationsView(APIView):
    """Devuelve exclusivamente las postulaciones del usuario autenticado (o recibidas por su empresa)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        status_filter = request.query_params.get("status", "").strip()
        valid_statuses = {choice[0] for choice in Application.STATUS_CHOICES}

        base_qs = Application.objects.select_related("job", "candidate__profile")
        if request.user.role == "recruiter":
            applications = base_qs.filter(job__recruiter=request.user).order_by(
                "-match_score", "-applied_at"
            )
        else:
            applications = base_qs.filter(
                candidate=request.user,
                hidden_from_candidate=False,
            ).order_by("-applied_at")

        if status_filter and status_filter != "all":
            if status_filter not in valid_statuses:
                return Response(
                    {"error": "Estado de postulación no válido."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            applications = applications.filter(status=status_filter)

        serializer = ApplicationSerializer(applications, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CandidateApplicationWithdrawView(APIView):
    """Permite al candidato retirar únicamente su propia postulación."""

    permission_classes = [IsAuthenticated]

    def post(self, request, application_id):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo una cuenta de candidato puede anular una postulación."},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():
            try:
                application = (
                    Application.objects.select_for_update(of=("self",))
                    .select_related("job", "candidate__profile")
                    .get(
                        id=application_id,
                        candidate=request.user,
                        hidden_from_candidate=False,
                    )
                )
            except Application.DoesNotExist:
                return Response(
                    {"error": "La postulación no existe en tu historial."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if application.status == "withdrawn":
                return Response(
                    {"error": "Esta postulación ya fue anulada."},
                    status=status.HTTP_409_CONFLICT,
                )

            application.status = "withdrawn"
            application.save(update_fields=["status"])
            if application.job.recruiter_id:
                Notification.objects.create(
                    recipient_id=application.job.recruiter_id,
                    related_application=application,
                    event_type="application_withdrawn",
                    event_key=f"application-withdrawn:{application.pk}:{uuid.uuid4().hex}",
                    title="Postulación anulada",
                    message=(
                        f"El candidato retiró su postulación para «{application.job.title}»."
                    ),
                    link="/empresas",
                )

        return Response(
            {
                "message": "Tu postulación fue anulada correctamente.",
                "application": ApplicationSerializer(application).data,
            },
            status=status.HTTP_200_OK,
        )


class CandidateApplicationHistoryView(APIView):
    """Oculta del historial del candidato una postulación sin borrarla para la empresa."""

    permission_classes = [IsAuthenticated]

    def delete(self, request, application_id):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo una cuenta de candidato puede modificar su historial."},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():
            try:
                application = Application.objects.select_for_update().get(
                    id=application_id,
                    candidate=request.user,
                    hidden_from_candidate=False,
                )
            except Application.DoesNotExist:
                return Response(
                    {"error": "La postulación no existe en tu historial."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if application.status != "withdrawn":
                return Response(
                    {"error": "Solo puedes eliminar del historial una postulación anulada."},
                    status=status.HTTP_409_CONFLICT,
                )
            application.hidden_from_candidate = True
            application.save(update_fields=["hidden_from_candidate"])
        return Response(
            {"message": "La postulación se eliminó de tu historial."},
            status=status.HTTP_200_OK,
        )


class ApplicationStatusUpdateView(APIView):
    """Permite únicamente al reclutador dueño de la vacante actualizar el estado de una postulación."""

    permission_classes = [IsAuthenticated]

    def patch(self, request, application_id):
        if request.user.role != "recruiter" and not request.user.is_staff:
            return Response(
                {"error": "No tienes permisos para modificar el estado de postulaciones."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            application = Application.objects.select_related("job", "candidate__profile").get(
                id=application_id
            )
        except Application.DoesNotExist:
            return Response(
                {"error": "La postulación solicitada no existe."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not request.user.is_staff and application.job.recruiter_id != request.user.id:
            return Response(
                {"error": "Solo puedes gestionar postulaciones de tus propias ofertas."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ApplicationStatusSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        next_status = serializer.validated_data["status"]
        if next_status == "withdrawn":
            return Response(
                {"error": "Solo el candidato puede anular su postulación."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            application = Application.objects.select_for_update().get(id=application_id)
            previous_status = application.status
            if previous_status == "withdrawn":
                return Response(
                    {"error": "Una postulación anulada no se puede reactivar."},
                    status=status.HTTP_409_CONFLICT,
                )
            if previous_status != next_status:
                application.status = next_status
                application.save(update_fields=["status"])
                Notification.objects.create(
                    recipient=application.candidate,
                    related_application=application,
                    event_type="application_status",
                    event_key=f"application-status:{application.pk}:{uuid.uuid4().hex}",
                    title="Actualización de tu postulación",
                    message=(
                        f"Tu postulación para «{application.job.title}» ahora está "
                        f"en estado «{application.get_status_display()}»."
                    ),
                    link="/postulaciones",
                )

        return Response(
            {
                "message": "Estado de postulación actualizado.",
                "application": ApplicationSerializer(application).data,
            },
            status=status.HTTP_200_OK,
        )


class SaveJobView(APIView):
    """Permite guardar o quitar un empleo guardado para el candidato autenticado."""

    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo las cuentas de candidato pueden guardar empleos."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            job = Job.objects.get(id=job_id, is_active=True)
        except Job.DoesNotExist:
            return Response(
                {"error": "La oferta laboral no existe o ya no está disponible."},
                status=status.HTTP_404_NOT_FOUND,
            )

        saved, created = SavedJob.objects.get_or_create(job=job, user=request.user)
        serializer = SavedJobSerializer(saved, context=_user_job_context(request))
        return Response(
            {
                "message": "Empleo guardado correctamente." if created else "Este empleo ya estaba guardado.",
                "created": created,
                "saved_job": serializer.data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request, job_id):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo las cuentas de candidato pueden gestionar empleos guardados."},
                status=status.HTTP_403_FORBIDDEN,
            )

        deleted_count, _ = SavedJob.objects.filter(job_id=job_id, user=request.user).delete()
        if deleted_count == 0:
            return Response(
                {"error": "El empleo no se encontraba en tu lista de guardados."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {"message": "Empleo eliminado de guardados."},
            status=status.HTTP_200_OK,
        )


class SavedJobsListView(APIView):
    """Lista exclusivamente los empleos guardados del candidato autenticado."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != "candidate":
            return Response(
                {"error": "Solo las cuentas de candidato disponen de empleos guardados."},
                status=status.HTTP_403_FORBIDDEN,
            )

        saved_qs = (
            SavedJob.objects.filter(user=request.user, job__is_active=True)
            .select_related("job")
            .order_by("-saved_at")
        )
        serializer = SavedJobSerializer(saved_qs, many=True, context=_user_job_context(request))
        return Response(serializer.data, status=status.HTTP_200_OK)


class NotificationsView(APIView):
    """Lista y elimina únicamente las notificaciones de la cuenta autenticada."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(recipient=request.user)
        unread_count = notifications.filter(is_read=False).count()
        serializer = NotificationSerializer(notifications, many=True)
        return Response(
            {"notifications": serializer.data, "unread_count": unread_count},
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        deleted_count, _ = Notification.objects.filter(recipient=request.user).delete()
        return Response(
            {"deleted_count": deleted_count, "unread_count": 0},
            status=status.HTTP_200_OK,
        )


class NotificationDetailView(APIView):
    """Marca como leída o elimina una notificación propia, nunca la de otra cuenta."""

    permission_classes = [IsAuthenticated]

    def _get_notification(self, request, notification_id):
        try:
            return Notification.objects.get(id=notification_id, recipient=request.user)
        except Notification.DoesNotExist:
            return None

    def patch(self, request, notification_id):
        notification = self._get_notification(request, notification_id)
        if notification is None:
            return Response({"error": "La notificación no existe."}, status=status.HTTP_404_NOT_FOUND)
        if request.data.get("is_read") is not True:
            return Response(
                {"error": "Solo puedes marcar una notificación como leída."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not notification.is_read:
            notification.is_read = True
            notification.save(update_fields=["is_read"])
        unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
        return Response(
            {"notification": NotificationSerializer(notification).data, "unread_count": unread_count},
            status=status.HTTP_200_OK,
        )

    def delete(self, request, notification_id):
        notification = self._get_notification(request, notification_id)
        if notification is None:
            return Response({"error": "La notificación no existe."}, status=status.HTTP_404_NOT_FOUND)
        notification.delete()
        unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
        return Response(
            {"message": "Notificación eliminada.", "unread_count": unread_count},
            status=status.HTTP_200_OK,
        )
