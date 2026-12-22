from django.urls import reverse
from django.db import IntegrityError, transaction
from unittest.mock import patch
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Application, CandidateProfile, Job, Notification, SavedJob, User


class SkillMatchAPITests(APITestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            email="empresa@skillmatch.test",
            password="Password123!",
            role="recruiter",
        )
        self.other_recruiter = User.objects.create_user(
            email="otra.empresa@skillmatch.test",
            password="Password123!",
            role="recruiter",
        )
        self.job_tech = Job.objects.create(
            recruiter=self.recruiter,
            company="AndesCloud Tech",
            initials="AC",
            title="Desarrollador Full Stack Python & Astro",
            category="Tecnología",
            location="Quito, Ecuador (Híbrido)",
            job_type="Tiempo completo",
            color="lavender",
            description="Desarrollo web con Python, Django REST, PostgreSQL y Astro.",
            salary="$1,500 - $2,000 / mes",
            experience_level="Junior / Intermedio",
            skills=["Python", "Django", "PostgreSQL", "Astro", "TypeScript"],
        )
        self.job_design = Job.objects.create(
            recruiter=self.recruiter,
            company="Estudio Chroma UX",
            initials="EC",
            title="Diseñador UX/UI de Productos Digitales",
            category="Diseño",
            location="Remoto (Ecuador)",
            job_type="Medio tiempo",
            color="peach",
            description="Prototipado en Figma y sistemas de diseño.",
            salary="$900 - $1,200 / mes",
            experience_level="Junior",
            skills=["Figma", "Diseño UX/UI", "Prototipado"],
        )
        self.job_pharmacy = Job.objects.create(
            recruiter=self.other_recruiter,
            company="BioSalud Diagnóstico",
            initials="BS",
            title="Auxiliar de Farmacia y Atención",
            category="Salud y Educación",
            location="Guayaquil, Ecuador (Presencial)",
            job_type="Tiempo completo",
            color="green",
            description="Dispensación farmacéutica e inventarios.",
            salary="$620 - $780 / mes",
            experience_level="Senior",
            skills=["Bioseguridad", "Inventarios", "Atención al Cliente"],
        )

    def _valid_candidate_payload(self, email="cand@skillmatch.test"):
        return {
            "email": email,
            "password": "Password123!",
            "role": "candidate",
            "full_name": "Ana Torres",
            "location": "Quito, Ecuador",
            "experience": "graduate",
            "academic_degree": "ing_ti",
            "position": "Desarrollador full stack",
            "job_interest": "active",
            "skills": ["Python", "Django", "PostgreSQL", "Astro"],
            "preferred_jobs": ["Desarrollador full stack", "Desarrollador backend"],
            "preferred_locations": ["Quito, Ecuador", "Remoto (Ecuador)"],
            "work_preferences": ["Tiempo completo", "Híbrido", "Remoto"],
            "remote": True,
        }

    def test_catalogs_endpoint_returns_valid_options(self):
        res = self.client.get(reverse("api-catalogs"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("locations", res.data)
        self.assertIn("positions", res.data)
        self.assertIn("academic_degrees", res.data)
        self.assertIn("skills", res.data)
        self.assertIn("work_preferences", res.data)

    def test_registration_rejects_arbitrary_invalid_data(self):
        # Ubicación inválida
        bad_loc = self._valid_candidate_payload("bad1@test.com")
        bad_loc["location"] = "el chongo"
        res = self.client.post(reverse("api-register"), bad_loc, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("location", res.data)

        # Cargo inválido
        bad_pos = self._valid_candidate_payload("bad2@test.com")
        bad_pos["position"] = "probador de agua"
        res = self.client.post(reverse("api-register"), bad_pos, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("position", res.data)

        # Titulación académica inválida
        bad_deg = self._valid_candidate_payload("bad3@test.com")
        bad_deg["academic_degree"] = "titulo_inventado"
        res = self.client.post(reverse("api-register"), bad_deg, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("academic_degree", res.data)

        # Preferencia laboral inválida
        bad_pref = self._valid_candidate_payload("bad4@test.com")
        bad_pref["preferred_jobs"] = ["nadador"]
        res = self.client.post(reverse("api-register"), bad_pref, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("preferred_jobs", res.data)

        # Habilidad inválida
        bad_skill = self._valid_candidate_payload("bad5@test.com")
        bad_skill["skills"] = ["habilidad_falsa"]
        res = self.client.post(reverse("api-register"), bad_skill, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("skills", res.data)

    def test_registration_success_and_profile_update_validation(self):
        payload = self._valid_candidate_payload()
        # Incluir duplicados con distinta capitalización para validar deduplicación
        payload["preferred_jobs"] = ["Desarrollador backend", "desarrollador backend"]
        res = self.client.post(reverse("api-register"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["profile"]["preferred_jobs"], ["Desarrollador backend"])
        self.assertEqual(res.data["profile"]["academic_degree"], "ing_ti")

        access = res.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # Actualizar perfil con dato inválido falla en backend
        bad_put = self.client.put(
            reverse("api-profile"),
            {"location": "Ciudad Inexistente"},
            format="json",
        )
        self.assertEqual(bad_put.status_code, status.HTTP_400_BAD_REQUEST)

        # Actualización válida persiste en BD
        good_put = self.client.put(
            reverse("api-profile"),
            {"location": "Sangolquí, Ecuador"},
            format="json",
        )
        self.assertEqual(good_put.status_code, status.HTTP_200_OK)
        self.assertEqual(good_put.data["location"], "Sangolquí, Ecuador")

    def test_affinity_scores_are_coherent_and_varied(self):
        res = self.client.post(reverse("api-register"), self._valid_candidate_payload(), format="json")
        access = res.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        jobs_res = self.client.get(reverse("api-jobs") + "?sort=high-match")
        self.assertEqual(jobs_res.status_code, status.HTTP_200_OK)
        scores = {item["title"]: item["matchScore"] for item in jobs_res.data}

        tech_score = scores[self.job_tech.title]
        design_score = scores[self.job_design.title]
        pharmacy_score = scores[self.job_pharmacy.title]

        self.assertGreater(tech_score, design_score)
        self.assertGreater(design_score, pharmacy_score)
        self.assertGreaterEqual(tech_score, 80)
        self.assertLessEqual(pharmacy_score, 40)

    def test_combined_job_filters_and_sorting(self):
        # Filtro por empresa + modalidad + tipo de empleo
        res = self.client.get(
            reverse("api-jobs") + "?q=AndesCloud&modality=Hibrido&job_type=Tiempo+completo"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["id"], str(self.job_tech.id))

        # Búsqueda sin tildes por categoría Diseño
        res_design = self.client.get(reverse("api-jobs") + "?q=Diseno&modality=Remoto")
        self.assertEqual(res_design.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_design.data), 1)
        self.assertEqual(res_design.data[0]["id"], str(self.job_design.id))

    def test_applications_lifecycle_duplicate_prevention_and_permissions(self):
        cand1_res = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("cand1@test.com"),
            format="json",
        )
        cand2_res = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("cand2@test.com"),
            format="json",
        )
        cand1_token = cand1_res.data["tokens"]["access"]
        cand2_token = cand2_res.data["tokens"]["access"]

        # Candidato 1 se postula
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand1_token}")
        apply_res = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(apply_res.status_code, status.HTTP_201_CREATED)
        app_id = apply_res.data["application"]["id"]
        self.assertEqual(apply_res.data["application"]["status"], "pending")
        self.assertEqual(apply_res.data["application"]["status_label"], "Postulado")

        # Prevenir postulación duplicada
        dup_res = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(dup_res.status_code, status.HTTP_409_CONFLICT)

        # Candidato 1 ve solo su postulación; Candidato 2 no ve la de Candidato 1
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand2_token}")
        c2_apps = self.client.get(reverse("api-applications"))
        self.assertEqual(c2_apps.status_code, status.HTTP_200_OK)
        self.assertEqual(len(c2_apps.data), 0)

        # Candidato no puede cambiar estado
        forb_cand = self.client.patch(
            reverse("api-application-status", args=[app_id]),
            {"status": "accepted"},
            format="json",
        )
        self.assertEqual(forb_cand.status_code, status.HTTP_403_FORBIDDEN)

        # Otro reclutador tampoco puede cambiar estado de vacante ajena
        login_other = self.client.post(
            reverse("api-login"),
            {"email": "otra.empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_other.data['tokens']['access']}")
        forb_other = self.client.patch(
            reverse("api-application-status", args=[app_id]),
            {"status": "reviewed"},
            format="json",
        )
        self.assertEqual(forb_other.status_code, status.HTTP_403_FORBIDDEN)

        # Reclutador dueño sí puede cambiar estado
        login_owner = self.client.post(
            reverse("api-login"),
            {"email": "empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_owner.data['tokens']['access']}")
        ok_status = self.client.patch(
            reverse("api-application-status", args=[app_id]),
            {"status": "accepted"},
            format="json",
        )
        self.assertEqual(ok_status.status_code, status.HTTP_200_OK)
        self.assertEqual(ok_status.data["application"]["status"], "accepted")
        self.assertEqual(ok_status.data["application"]["status_label"], "Seleccionado")

        # Candidato 1 filtra por estado "accepted" y lo ve actualizado
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand1_token}")
        filtered_apps = self.client.get(reverse("api-applications") + "?status=accepted")
        self.assertEqual(filtered_apps.status_code, status.HTTP_200_OK)
        self.assertEqual(len(filtered_apps.data), 1)
        self.assertEqual(filtered_apps.data[0]["status_label"], "Seleccionado")

    def test_withdrawal_is_historical_reapplication_is_new_and_hiding_is_personal(self):
        first_candidate = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("withdraw1@test.com"),
            format="json",
        )
        second_candidate = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("withdraw2@test.com"),
            format="json",
        )
        first_token = first_candidate.data["tokens"]["access"]
        second_token = second_candidate.data["tokens"]["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {first_token}")
        first_apply = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        application_id = first_apply.data["application"]["id"]
        self.assertEqual(first_apply.status_code, status.HTTP_201_CREATED)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {second_token}")
        second_apply = self.client.post(reverse("api-job-apply", args=[self.job_design.id]))
        second_application_id = second_apply.data["application"]["id"]
        self.assertEqual(second_apply.status_code, status.HTTP_201_CREATED)

        # Otra cuenta no puede cambiar el estado ni ocultar la primera candidatura.
        other_withdraw = self.client.post(
            reverse("api-application-withdraw", args=[application_id])
        )
        self.assertEqual(other_withdraw.status_code, status.HTTP_404_NOT_FOUND)
        other_hide = self.client.delete(
            reverse("api-application-history", args=[application_id])
        )
        self.assertEqual(other_hide.status_code, status.HTTP_404_NOT_FOUND)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {first_token}")
        hide_before_withdrawal = self.client.delete(
            reverse("api-application-history", args=[application_id])
        )
        self.assertEqual(hide_before_withdrawal.status_code, status.HTTP_409_CONFLICT)

        withdraw_res = self.client.post(
            reverse("api-application-withdraw", args=[application_id])
        )
        self.assertEqual(withdraw_res.status_code, status.HTTP_200_OK)
        self.assertEqual(withdraw_res.data["application"]["status"], "withdrawn")
        self.assertEqual(withdraw_res.data["application"]["status_label"], "Anulada")
        self.assertEqual(
            Application.objects.get(id=application_id).status,
            "withdrawn",
        )

        # No permite anular nuevamente una postulación ya anulada.
        repeat_withdraw = self.client.post(
            reverse("api-application-withdraw", args=[application_id])
        )
        self.assertEqual(repeat_withdraw.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            Notification.objects.filter(
                recipient=self.recruiter,
                related_application_id=application_id,
                event_type="application_withdrawn",
            ).count(),
            1,
        )

        visible_history = self.client.get(reverse("api-applications"))
        self.assertEqual(len(visible_history.data), 1)
        self.assertEqual(visible_history.data[0]["status"], "withdrawn")
        pending_history = self.client.get(reverse("api-applications") + "?status=pending")
        self.assertEqual(len(pending_history.data), 0)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.recruiter,
                related_application_id=application_id,
                event_type="application_withdrawn",
            ).exists()
        )
        jobs_res = self.client.get(reverse("api-jobs"))
        tech_job = next(row for row in jobs_res.data if row["id"] == str(self.job_tech.id))
        self.assertFalse(tech_job["hasApplied"])
        self.assertIsNone(tech_job["applicationStatus"])

        # A withdrawn application stays in history, while a new application gets a new row.
        reapply_res = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(reapply_res.status_code, status.HTTP_201_CREATED)
        reapplied_application_id = reapply_res.data["application"]["id"]
        self.assertNotEqual(reapplied_application_id, application_id)
        self.assertEqual(reapply_res.data["application"]["status"], "pending")
        duplicate_active = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(duplicate_active.status_code, status.HTTP_409_CONFLICT)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Application.objects.create(
                    job=self.job_tech,
                    candidate_id=first_candidate.data["user"]["id"],
                    status="pending",
                )

        full_history = self.client.get(reverse("api-applications"))
        self.assertEqual(
            {row["id"] for row in full_history.data},
            {application_id, reapplied_application_id},
        )
        withdrawn_history = self.client.get(reverse("api-applications") + "?status=withdrawn")
        self.assertEqual([row["id"] for row in withdrawn_history.data], [application_id])

        hidden_res = self.client.delete(
            reverse("api-application-history", args=[application_id])
        )
        self.assertEqual(hidden_res.status_code, status.HTTP_200_OK)
        remaining_history = self.client.get(reverse("api-applications"))
        self.assertEqual([row["id"] for row in remaining_history.data], [reapplied_application_id])

        # El registro de empresa y la oferta siguen presentes; la segunda cuenta no cambia.
        first_record = Application.objects.get(id=application_id)
        self.assertTrue(first_record.hidden_from_candidate)
        self.assertEqual(first_record.status, "withdrawn")
        self.assertTrue(Job.objects.filter(id=self.job_tech.id).exists())
        self.assertFalse(
            Application.objects.get(id=second_application_id).hidden_from_candidate
        )

        owner_login = self.client.post(
            reverse("api-login"),
            {"email": "empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {owner_login.data['tokens']['access']}"
        )
        company_apps = self.client.get(reverse("api-applications"))
        company_rows = {row["id"]: row for row in company_apps.data}
        self.assertEqual(company_rows[application_id]["status"], "withdrawn")
        self.assertEqual(company_rows[reapplied_application_id]["status"], "pending")
        reactivation = self.client.patch(
            reverse("api-application-status", args=[application_id]),
            {"status": "pending"},
            format="json",
        )
        self.assertEqual(reactivation.status_code, status.HTTP_409_CONFLICT)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {second_token}")
        second_history = self.client.get(reverse("api-applications"))
        self.assertEqual([row["id"] for row in second_history.data], [second_application_id])

    def test_hiding_withdrawn_record_does_not_interfere_with_another_application(self):
        candidate_res = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("independent@test.com"),
            format="json",
        )
        token = candidate_res.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        first_apply = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        second_apply = self.client.post(reverse("api-job-apply", args=[self.job_design.id]))
        self.assertEqual(first_apply.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_apply.status_code, status.HTTP_201_CREATED)
        first_id = first_apply.data["application"]["id"]
        second_id = second_apply.data["application"]["id"]

        # An active application cannot be hidden from the personal history.
        hide_res = self.client.delete(reverse("api-application-history", args=[first_id]))
        self.assertEqual(hide_res.status_code, status.HTTP_409_CONFLICT)

        withdraw_first = self.client.post(reverse("api-application-withdraw", args=[first_id]))
        self.assertEqual(withdraw_first.status_code, status.HTTP_200_OK)
        hide_res = self.client.delete(reverse("api-application-history", args=[first_id]))
        self.assertEqual(hide_res.status_code, status.HTTP_200_OK)

        # Once hidden, it can no longer be changed through the candidate history endpoint.
        withdraw_hidden = self.client.post(reverse("api-application-withdraw", args=[first_id]))
        self.assertEqual(withdraw_hidden.status_code, status.HTTP_404_NOT_FOUND)

        # La segunda postulación sigue visible y se puede anular normalmente.
        withdraw_second = self.client.post(reverse("api-application-withdraw", args=[second_id]))
        self.assertEqual(withdraw_second.status_code, status.HTTP_200_OK)
        self.assertEqual(withdraw_second.data["application"]["status"], "withdrawn")
        self.assertEqual(withdraw_second.data["application"]["status_label"], "Anulada")

        visible = self.client.get(reverse("api-applications"))
        self.assertEqual(len(visible.data), 1)
        self.assertEqual(visible.data[0]["id"], second_id)
        self.assertEqual(visible.data[0]["status"], "withdrawn")

    def test_ai_endpoint_requires_candidate_auth_and_a_server_api_key(self):
        unauthenticated = self.client.post(
            reverse("api-ai-chat"), {"message": "Recomiéndame vacantes"}, format="json"
        )
        self.assertEqual(unauthenticated.status_code, status.HTTP_401_UNAUTHORIZED)

        recruiter_login = self.client.post(
            reverse("api-login"),
            {"email": "empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {recruiter_login.data['tokens']['access']}"
        )
        recruiter_request = self.client.post(
            reverse("api-ai-chat"), {"message": "Ayúdame"}, format="json"
        )
        self.assertEqual(recruiter_request.status_code, status.HTTP_403_FORBIDDEN)

        candidate_login = self.client.post(
            reverse("api-register"), self._valid_candidate_payload("ai@test.com"), format="json"
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {candidate_login.data['tokens']['access']}"
        )
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            unconfigured = self.client.post(
                reverse("api-ai-chat"), {"message": "Recomiéndame vacantes"}, format="json"
            )
        self.assertEqual(unconfigured.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertIn("GEMINI_API_KEY", unconfigured.data["error"])

        oversized = self.client.post(
            reverse("api-ai-chat"), {"message": "x" * 2001}, format="json"
        )
        self.assertEqual(oversized.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ai_endpoint_gemini_success_and_fallback(self):
        candidate_login = self.client.post(
            reverse("api-register"), self._valid_candidate_payload("ai_ok@test.com"), format="json"
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {candidate_login.data['tokens']['access']}"
        )

        class FakeResponse:
            def __init__(self, status_code, payload):
                self.status_code = status_code
                self._payload = payload

            def json(self):
                return self._payload

            def raise_for_status(self):
                if self.status_code >= 400:
                    import httpx
                    raise httpx.HTTPStatusError("err", request=None, response=self)

        # Simulate primary model returning 503 and fallback model succeeding with 200
        responses = [
            FakeResponse(503, {"error": {"status": "UNAVAILABLE"}}),
            FakeResponse(200, {"candidates": [{"content": {"parts": [{"text": "Te recomiendo la vacante Full Stack."}]}}]}),
        ]
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key", "GEMINI_MODEL": "gemini-3.5-flash-lite"}):
            with patch("api.ai.httpx.post", side_effect=responses) as mock_post:
                ok_res = self.client.post(
                    reverse("api-ai-chat"),
                    {"message": "Recomiéndame vacantes", "action": "recommendations"},
                    format="json",
                )
        self.assertEqual(ok_res.status_code, status.HTTP_200_OK)
        self.assertEqual(ok_res.data["provider"], "Google Gemini")
        self.assertEqual(ok_res.data["model"], "gemini-3-flash-preview")
        self.assertIn("Full Stack", ok_res.data["answer"])
        self.assertEqual(mock_post.call_count, 2)

    def test_job_titles_drop_demo_prefix_when_saved(self):
        demo_job = Job.objects.create(
            recruiter=self.recruiter,
            company="SkillMatch",
            initials="SM",
            title="[Demo] Diseñador de [Demo] productos",
            category="Diseño",
            location="Remoto",
            job_type="Tiempo completo",
            description="Prueba de título sin prefijo.",
        )
        demo_job.refresh_from_db()
        self.assertEqual(demo_job.title, "Diseñador de productos")

    def test_saved_jobs_persistence_and_isolation(self):
        cand1_res = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("save1@test.com"),
            format="json",
        )
        cand2_res = self.client.post(
            reverse("api-register"),
            self._valid_candidate_payload("save2@test.com"),
            format="json",
        )
        cand1_token = cand1_res.data["tokens"]["access"]
        cand2_token = cand2_res.data["tokens"]["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand1_token}")
        save_res = self.client.post(reverse("api-job-save", args=[self.job_design.id]))
        self.assertEqual(save_res.status_code, status.HTTP_201_CREATED)

        # Guardar dos veces no duplica
        save_again = self.client.post(reverse("api-job-save", args=[self.job_design.id]))
        self.assertEqual(save_again.status_code, status.HTTP_200_OK)
        self.assertEqual(SavedJob.objects.filter(job=self.job_design).count(), 1)

        # Verificar flag isSaved en /api/jobs/
        jobs_res = self.client.get(reverse("api-jobs"))
        design_row = next(j for j in jobs_res.data if j["id"] == str(self.job_design.id))
        self.assertTrue(design_row["isSaved"])
        self.assertFalse(design_row["hasApplied"])

        # Usuario 2 no ve guardados de Usuario 1
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand2_token}")
        c2_saved = self.client.get(reverse("api-saved-jobs"))
        self.assertEqual(c2_saved.status_code, status.HTTP_200_OK)
        self.assertEqual(len(c2_saved.data), 0)

        # Usuario 1 quita empleo guardado
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {cand1_token}")
        del_res = self.client.delete(reverse("api-job-save", args=[self.job_design.id]))
        self.assertEqual(del_res.status_code, status.HTTP_200_OK)
        c1_saved_after = self.client.get(reverse("api-saved-jobs"))
        self.assertEqual(len(c1_saved_after.data), 0)

    def test_notifications_are_persistent_private_and_deduplicated(self):
        candidate_res = self.client.post(
            reverse("api-register"), self._valid_candidate_payload("notify@test.com"), format="json"
        )
        self.assertEqual(candidate_res.status_code, status.HTTP_201_CREATED)
        candidate_token = candidate_res.data["tokens"]["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {candidate_token}")
        apply_res = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(apply_res.status_code, status.HTTP_201_CREATED)
        application_id = apply_res.data["application"]["id"]

        duplicate_apply = self.client.post(reverse("api-job-apply", args=[self.job_tech.id]))
        self.assertEqual(duplicate_apply.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            Notification.objects.filter(recipient=self.recruiter, event_type="application_received").count(),
            1,
        )

        owner_login = self.client.post(
            reverse("api-login"),
            {"email": "empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        owner_token = owner_login.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {owner_token}")

        owner_list = self.client.get(reverse("api-notifications"))
        self.assertEqual(owner_list.status_code, status.HTTP_200_OK)
        self.assertEqual(owner_list.data["unread_count"], 1)
        self.assertEqual(len(owner_list.data["notifications"]), 1)
        recruiter_notification_id = owner_list.data["notifications"][0]["id"]

        other_login = self.client.post(
            reverse("api-login"),
            {"email": "otra.empresa@skillmatch.test", "password": "Password123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_login.data['tokens']['access']}")
        isolated_list = self.client.get(reverse("api-notifications"))
        self.assertEqual(isolated_list.data["notifications"], [])
        self.assertEqual(
            self.client.delete(
                reverse("api-notification-detail", args=[recruiter_notification_id])
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {owner_token}")
        status_res = self.client.patch(
            reverse("api-application-status", args=[application_id]),
            {"status": "reviewed"},
            format="json",
        )
        self.assertEqual(status_res.status_code, status.HTTP_200_OK)
        repeated_status = self.client.patch(
            reverse("api-application-status", args=[application_id]),
            {"status": "reviewed"},
            format="json",
        )
        self.assertEqual(repeated_status.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Notification.objects.filter(
                recipient_id=candidate_res.data["user"]["id"], event_type="application_status"
            ).count(),
            1,
        )

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {candidate_token}")
        candidate_list = self.client.get(reverse("api-notifications"))
        self.assertEqual(candidate_list.data["unread_count"], 1)
        candidate_notification_id = candidate_list.data["notifications"][0]["id"]
        read_res = self.client.patch(
            reverse("api-notification-detail", args=[candidate_notification_id]),
            {"is_read": True},
            format="json",
        )
        self.assertEqual(read_res.status_code, status.HTTP_200_OK)
        self.assertEqual(read_res.data["unread_count"], 0)

        # La lectura y la eliminación sobreviven a una nueva consulta.
        refreshed_candidate_list = self.client.get(reverse("api-notifications"))
        self.assertEqual(refreshed_candidate_list.data["unread_count"], 0)
        self.assertTrue(refreshed_candidate_list.data["notifications"][0]["is_read"])
        delete_one = self.client.delete(
            reverse("api-notification-detail", args=[candidate_notification_id])
        )
        self.assertEqual(delete_one.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(reverse("api-notifications")).data["notifications"], [])

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {owner_token}")
        delete_all = self.client.delete(reverse("api-notifications"))
        self.assertEqual(delete_all.status_code, status.HTTP_200_OK)
        self.assertEqual(delete_all.data["unread_count"], 0)
        self.assertEqual(self.client.get(reverse("api-notifications")).data["notifications"], [])

    def test_notifications_require_authentication(self):
        response = self.client.get(reverse("api-notifications"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
