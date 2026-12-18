from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .ai import CandidateAIChatView
from .views import (
    ApplicationStatusUpdateView,
    CandidateApplicationHistoryView,
    CandidateApplicationWithdrawView,
    ApplyJobView,
    CatalogListView,
    JobDetailView,
    JobListCreateView,
    LoginView,
    MyApplicationsView,
    NotificationDetailView,
    NotificationsView,
    ProfileView,
    RegisterView,
    SaveJobView,
    SavedJobsListView,
)

urlpatterns = [
    # Catálogos oficiales
    path("catalogs/", CatalogListView.as_view(), name="api-catalogs"),

    # Autenticación
    path("auth/register/", RegisterView.as_view(), name="api-register"),
    path("auth/login/", LoginView.as_view(), name="api-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Perfil profesional
    path("profile/", ProfileView.as_view(), name="api-profile"),
    path("ai/chat/", CandidateAIChatView.as_view(), name="api-ai-chat"),

    # Ofertas de empleo
    path("jobs/", JobListCreateView.as_view(), name="api-jobs"),
    path("jobs/<uuid:job_id>/", JobDetailView.as_view(), name="api-job-detail"),
    path("jobs/<uuid:job_id>/apply/", ApplyJobView.as_view(), name="api-job-apply"),
    path("jobs/<uuid:job_id>/save/", SaveJobView.as_view(), name="api-job-save"),

    # Postulaciones y empleos guardados
    path("applications/", MyApplicationsView.as_view(), name="api-applications"),
    path(
        "applications/<uuid:application_id>/withdraw/",
        CandidateApplicationWithdrawView.as_view(),
        name="api-application-withdraw",
    ),
    path(
        "applications/<uuid:application_id>/history/",
        CandidateApplicationHistoryView.as_view(),
        name="api-application-history",
    ),
    path("notifications/", NotificationsView.as_view(), name="api-notifications"),
    path(
        "notifications/<uuid:notification_id>/",
        NotificationDetailView.as_view(),
        name="api-notification-detail",
    ),
    path(
        "applications/<uuid:application_id>/status/",
        ApplicationStatusUpdateView.as_view(),
        name="api-application-status",
    ),
    path("saved-jobs/", SavedJobsListView.as_view(), name="api-saved-jobs"),
]
