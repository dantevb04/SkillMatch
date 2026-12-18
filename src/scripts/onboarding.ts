/* =========================================
   SKILLMATCH - SISTEMA DE INCORPORACIÓN
   Conectado a Django REST Framework + PostgreSQL
========================================= */

import { registerUserAPI, extractApiError } from "../services/api";
import {
  FALLBACK_CATALOGS,
  loadCatalogs,
  normalizeText,
  populateAcademicDegreeSelect,
  type SkillMatchCatalogs,
} from "./catalogs";
import {
  createStrictMultiCombobox,
  createStrictSingleCombobox,
  type StrictMultiCombobox,
  type StrictSingleCombobox,
} from "./autocomplete";

async function initOnboarding() {
  const form = document.querySelector<HTMLFormElement>("#onboarding-form");
  if (!form) return;

  if (form.dataset.initialized === "true") return;
  form.dataset.initialized = "true";

  const steps = Array.from(form.querySelectorAll<HTMLElement>(".step"));

  const progressBar = document.querySelector<HTMLElement>("#progress-bar");
  const stepLabel = document.querySelector<HTMLElement>("#step-label");
  const progressPercent = document.querySelector<HTMLElement>("#progress-percent");

  const nextButton = document.querySelector<HTMLButtonElement>("#next-button");
  const backButton = document.querySelector<HTMLButtonElement>("#back-button");
  const actions = document.querySelector<HTMLElement>("#step-actions");
  const errorMessage = document.querySelector<HTMLElement>("#form-error");

  const firstNameInput = document.querySelector<HTMLInputElement>("#first-name");
  const emailInput = document.querySelector<HTMLInputElement>("#register-email");
  const passwordInput = document.querySelector<HTMLInputElement>("#register-password");
  const locationInput = document.querySelector<HTMLInputElement>("#location");
  const degreeSelect = document.querySelector<HTMLSelectElement>("#academic-degree");
  const positionInput = document.querySelector<HTMLInputElement>("#position");

  const jobInput = document.querySelector<HTMLInputElement>("#job-input");
  const placeInput = document.querySelector<HTMLInputElement>("#place-input");
  const skillInput = document.querySelector<HTMLInputElement>("#skill-input");

  const addJobBtn = document.querySelector<HTMLButtonElement>("#add-job");
  const addPlaceBtn = document.querySelector<HTMLButtonElement>("#add-place");
  const addSkillBtn = document.querySelector<HTMLButtonElement>("#add-skill");

  const jobTags = document.querySelector<HTMLElement>("#job-tags");
  const placeTags = document.querySelector<HTMLElement>("#place-tags");
  const skillTags = document.querySelector<HTMLElement>("#skill-tags");
  const workPrefsGrid = document.querySelector<HTMLElement>("#work-prefs-grid");

  const remoteInput = document.querySelector<HTMLInputElement>("#remote");

  const photoInput = document.querySelector<HTMLInputElement>("#photo-input");
  const photoImage = document.querySelector<HTMLImageElement>("#photo-image");
  const photoPlaceholder = document.querySelector<HTMLElement>("#photo-placeholder");

  const previewName = document.querySelector<HTMLElement>("#preview-name");
  const previewDescription = document.querySelector<HTMLElement>("#preview-description");

  let currentStep = 1;
  let experience = "student";
  let photoUrl: string | null = null;
  let catalogs: SkillMatchCatalogs = FALLBACK_CATALOGS;
  const selectedWorkPrefs = new Set<string>();

  const totalSteps = 5;

  function showError(message: string) {
    if (!errorMessage) return;
    errorMessage.textContent = message;
    errorMessage.style.display = message ? "block" : "";
  }

  function toLocationOptions(cats: SkillMatchCatalogs) {
    return cats.locations.map((loc) => ({
      value: loc.value,
      label: loc.label,
      meta: loc.is_remote ? "Remoto" : loc.province,
    }));
  }

  function toPositionOptions(cats: SkillMatchCatalogs) {
    return cats.positions.map((pos) => ({
      value: pos.value,
      label: pos.value,
      meta: pos.category,
    }));
  }

  function toSkillOptions(cats: SkillMatchCatalogs) {
    return cats.skills.map((skill) => ({
      value: skill,
      label: skill,
    }));
  }

  // Inicializar selectores estrictos con catálogo base y luego actualizar con API si responde
  populateAcademicDegreeSelect(degreeSelect, catalogs.academic_degrees);

  const locationCombobox: StrictSingleCombobox | null = createStrictSingleCombobox({
    input: locationInput,
    options: toLocationOptions(catalogs),
    emptyMessage: "No encontramos esa ubicación. Selecciona una ciudad, provincia o modalidad remota válida.",
    onChange: () => showError(""),
  });

  const positionCombobox: StrictSingleCombobox | null = createStrictSingleCombobox({
    input: positionInput,
    options: toPositionOptions(catalogs),
    emptyMessage: "No encontramos ese cargo. Elige una profesión u oficio de la lista.",
    onChange: () => {
      showError("");
      updateDynamicPreview();
    },
  });

  const preferredJobsCombobox: StrictMultiCombobox | null = createStrictMultiCombobox({
    input: jobInput,
    addButton: addJobBtn,
    tagsContainer: jobTags,
    options: toPositionOptions(catalogs),
    maxItems: 5,
    emptyMessage: "Sin cargos disponibles que coincidan con tu búsqueda.",
    onError: showError,
  });

  const preferredPlacesCombobox: StrictMultiCombobox | null = createStrictMultiCombobox({
    input: placeInput,
    addButton: addPlaceBtn,
    tagsContainer: placeTags,
    options: toLocationOptions(catalogs),
    maxItems: 5,
    emptyMessage: "Sin ubicaciones disponibles que coincidan.",
    onError: showError,
  });

  const skillsCombobox: StrictMultiCombobox | null = createStrictMultiCombobox({
    input: skillInput,
    addButton: addSkillBtn,
    tagsContainer: skillTags,
    options: toSkillOptions(catalogs),
    maxItems: 12,
    emptyMessage: "No hay habilidades disponibles con ese término.",
    onError: showError,
  });

  function renderWorkPreferences() {
    if (!workPrefsGrid) return;
    workPrefsGrid.replaceChildren();

    const ordered = [...catalogs.work_preferences];
    ordered.forEach((pref) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const isSelected = selectedWorkPrefs.has(pref);
      btn.className = `work-pref-pill${isSelected ? " selected" : ""}`;
      btn.setAttribute("aria-pressed", String(isSelected));
      btn.textContent = isSelected ? `✓ ${pref}` : pref;

      btn.addEventListener("click", () => {
        if (selectedWorkPrefs.has(pref)) {
          selectedWorkPrefs.delete(pref);
          if (normalizeText(pref) === "remoto" && remoteInput) {
            remoteInput.checked = false;
          }
        } else {
          if (selectedWorkPrefs.size >= 6) {
            showError("Puedes seleccionar hasta 6 preferencias laborales.");
            return;
          }
          selectedWorkPrefs.add(pref);
          if (normalizeText(pref) === "remoto" && remoteInput) {
            remoteInput.checked = true;
          }
        }
        showError("");
        renderWorkPreferences();
      });

      workPrefsGrid.appendChild(btn);
    });
  }

  remoteInput?.addEventListener("change", () => {
    const remoteOption = catalogs.work_preferences.find((w) => normalizeText(w) === "remoto");
    if (!remoteOption) return;
    if (remoteInput.checked) {
      if (selectedWorkPrefs.size < 6) selectedWorkPrefs.add(remoteOption);
    } else {
      selectedWorkPrefs.delete(remoteOption);
    }
    renderWorkPreferences();
  });

  renderWorkPreferences();

  // Sincronizar con /api/catalogs/
  loadCatalogs().then((loaded) => {
    catalogs = loaded;
    const prevDegree = degreeSelect?.value || "";
    populateAcademicDegreeSelect(degreeSelect, catalogs.academic_degrees, prevDegree);
    locationCombobox?.updateOptions(toLocationOptions(catalogs));
    positionCombobox?.updateOptions(toPositionOptions(catalogs));
    preferredJobsCombobox?.updateOptions(toPositionOptions(catalogs));
    preferredPlacesCombobox?.updateOptions(toLocationOptions(catalogs));
    skillsCombobox?.updateOptions(toSkillOptions(catalogs));
    renderWorkPreferences();
  });

  // =====================================
  // ACTUALIZAR VISTA PREVIA DINÁMICA
  // =====================================

  function updateDynamicPreview() {
    const fullName = firstNameInput?.value.trim() || "Tu Nombre";
    const currentPosition =
      positionCombobox?.getValue() || positionInput?.value.trim() || "Tu cargo profesional";

    if (previewName) previewName.textContent = fullName;
    if (previewDescription) previewDescription.textContent = currentPosition;

    if (photoPlaceholder && !photoInput?.files?.length) {
      const initials =
        fullName
          .split(/\s+/)
          .filter(Boolean)
          .map((n) => n[0])
          .join("")
          .toUpperCase()
          .slice(0, 2) || "S";
      photoPlaceholder.textContent = initials;
    }
  }

  firstNameInput?.addEventListener("input", updateDynamicPreview);

  // =====================================
  // MOSTRAR PASOS
  // =====================================

  function showStep(step: number) {
    currentStep = step;

    steps.forEach((element) => {
      const stepNum = Number(element.dataset.step);
      const isActive = stepNum === step;
      element.classList.toggle("active", isActive);
      element.hidden = !isActive;
    });

    const isCompleted = step > totalSteps;
    const percent = isCompleted
      ? 100
      : Math.min(Math.round((step / totalSteps) * 100), 100);

    if (progressBar) progressBar.style.width = `${percent}%`;

    if (stepLabel) {
      stepLabel.textContent = isCompleted
        ? "Proceso completado"
        : `Paso ${step} de ${totalSteps}`;
    }

    if (progressPercent) {
      progressPercent.textContent = `${percent}%`;
    }

    if (backButton) {
      backButton.hidden = step === 1 || isCompleted;
    }

    if (nextButton) {
      nextButton.hidden = isCompleted;
      nextButton.disabled = false;
      if (!isCompleted) {
        nextButton.textContent = step === totalSteps ? "Finalizar" : "Continuar";
      }
    }

    if (actions) {
      actions.hidden = isCompleted;
    }

    if (step === totalSteps) {
      updateDynamicPreview();
    }

    showError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // =====================================
  // VALIDAR PASOS
  // =====================================

  function validateStep(): boolean {
    showError("");

    if (currentStep === 1) {
      if (!firstNameInput?.value.trim()) {
        showError("Escribe tu nombre y apellido para continuar.");
        firstNameInput?.focus();
        return false;
      }

      const emailVal = emailInput?.value.trim() || "";
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailVal || !emailRegex.test(emailVal)) {
        showError("Ingresa un correo electrónico válido.");
        emailInput?.focus();
        return false;
      }

      const passVal = passwordInput?.value || "";
      if (passVal.length < 6) {
        showError("La contraseña debe tener al menos 6 caracteres.");
        passwordInput?.focus();
        return false;
      }

      if (!locationCombobox?.isValid()) {
        showError("Selecciona una ubicación válida de la lista desplegable.");
        locationCombobox?.focus();
        return false;
      }
    }

    if (currentStep === 2) {
      if (!degreeSelect?.value) {
        showError("Selecciona tu titulación académica de la lista.");
        degreeSelect?.focus();
        return false;
      }

      if (!positionCombobox?.isValid()) {
        showError("Selecciona un cargo o profesión válida de la lista desplegable.");
        positionCombobox?.focus();
        return false;
      }
    }

    return true;
  }

  // =====================================
  // EXPERIENCIA
  // =====================================

  const experienceOptions =
    form.querySelectorAll<HTMLButtonElement>(".experience-option");

  experienceOptions.forEach((button) => {
    button.addEventListener("click", () => {
      experienceOptions.forEach((option) => option.classList.remove("selected"));
      button.classList.add("selected");
      experience = button.dataset.experience || "student";
      showError("");
    });
  });

  // =====================================
  // FOTOGRAFÍA
  // =====================================

  photoInput?.addEventListener("change", () => {
    const file = photoInput.files?.[0];
    if (!file) return;

    const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
    if (!allowedTypes.includes(file.type)) {
      showError("Selecciona una imagen JPG, PNG o WEBP.");
      photoInput.value = "";
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      showError("La imagen no puede superar los 5 MB.");
      photoInput.value = "";
      return;
    }

    if (photoUrl) URL.revokeObjectURL(photoUrl);
    photoUrl = URL.createObjectURL(file);

    if (photoImage) {
      photoImage.src = photoUrl;
      photoImage.hidden = false;
    }

    if (photoPlaceholder) photoPlaceholder.hidden = true;
    showError("");
  });

  // =====================================
  // GUARDAR PERFIL EN POSTGRESQL (API)
  // =====================================

  async function saveProfileToBackend(): Promise<boolean> {
    const interest = form?.querySelector<HTMLInputElement>(
      'input[name="job-interest"]:checked'
    );

    const payload = {
      email: emailInput?.value.trim() || "",
      password: passwordInput?.value || "",
      role: "candidate",
      full_name: firstNameInput?.value.trim() || "Usuario SkillMatch",
      location: locationCombobox?.getValue() || "",
      experience,
      academic_degree: degreeSelect?.value || "",
      position: positionCombobox?.getValue() || "",
      job_interest: interest?.value || "active",
      skills: skillsCombobox?.getValues() || [],
      preferred_jobs: preferredJobsCombobox?.getValues() || [],
      preferred_locations: preferredPlacesCombobox?.getValues() || [],
      work_preferences: Array.from(selectedWorkPrefs).sort((a, b) =>
        normalizeText(a).localeCompare(normalizeText(b))
      ),
      remote: remoteInput?.checked || false,
    };

    if (nextButton) {
      nextButton.disabled = true;
      nextButton.textContent = "Guardando en base de datos...";
    }

    try {
      await registerUserAPI(payload);
      return true;
    } catch (err: any) {
      if (err?.email) {
        const emailErr = Array.isArray(err.email) ? err.email[0] : err.email;
        showError(`Correo: ${emailErr}`);
      } else {
        showError(
          extractApiError(
            err,
            "No se pudo completar el registro. Verifica los datos e inténtalo nuevamente."
          )
        );
      }

      if (nextButton) {
        nextButton.disabled = false;
        nextButton.textContent = "Finalizar";
      }
      return false;
    }
  }

  // =====================================
  // NAVEGACIÓN
  // =====================================

  nextButton?.addEventListener("click", async (event) => {
    event.preventDefault();

    if (currentStep > totalSteps) {
      window.location.href = "/empleos";
      return;
    }

    if (!validateStep()) return;

    if (currentStep < totalSteps) {
      showStep(currentStep + 1);
      return;
    }

    if (currentStep === totalSteps) {
      const success = await saveProfileToBackend();
      if (success) {
        showStep(6);
      }
    }
  });

  backButton?.addEventListener("click", (event) => {
    event.preventDefault();
    if (currentStep > 1 && currentStep <= totalSteps) {
      showStep(currentStep - 1);
    }
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    nextButton?.click();
  });

  showStep(1);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initOnboarding);
} else {
  initOnboarding();
}
