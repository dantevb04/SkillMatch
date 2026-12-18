import re
from typing import Any

from .catalogs import (
    DEGREE_BY_VALUE,
    LOCATION_PROVINCE_BY_NORM,
    POSITION_BY_NORM,
    normalize_text,
)

STOPWORDS = {
    "de", "del", "la", "las", "el", "los", "y", "e", "o", "en", "para", "con",
    "por", "un", "una", "demo", "area", "equipo", "unidad", "division",
    "proyectos", "corporativa", "digital", "innovacion", "prueba", "empresa",
}

ADJACENT_CATEGORIES: dict[str, set[str]] = {
    "Tecnología": {"Ingeniería", "Diseño"},
    "Diseño": {"Marketing", "Tecnología"},
    "Marketing": {"Diseño", "Administración"},
    "Administración": {"Marketing", "Salud y Educación"},
    "Ingeniería": {"Tecnología", "Administración"},
    "Salud y Educación": {"Administración"},
}


def _tokens(value: str | None) -> set[str]:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", normalize_text(value))
    return {t for t in cleaned.split() if len(t) >= 2 and t not in STOPWORDS}


def _tokenize_list(items: list[Any] | None) -> list[str]:
    if not items:
        return []
    return [normalize_text(str(item)) for item in items if str(item).strip()]


def _infer_job_modality(job) -> str:
    loc = normalize_text(job.location)
    jtype = normalize_text(job.job_type)
    if "remoto" in loc or "remote" in loc or "remoto" in jtype:
        return "Remoto"
    if "hibrido" in loc or "hibrido" in jtype:
        return "Híbrido"
    return "Presencial"


def _extract_location_parts(raw_location: str) -> tuple[str, str | None, bool]:
    """Devuelve (ciudad/lugar normalizado, provincia normalizada si se conoce, es_remoto)."""
    cleaned = re.sub(r"\((presencial|hibrido|híbrido)\)", "", raw_location or "", flags=re.IGNORECASE).strip()
    norm = normalize_text(cleaned)
    is_remote = "remoto" in norm or "remote" in norm
    if norm in LOCATION_PROVINCE_BY_NORM:
        return norm, normalize_text(LOCATION_PROVINCE_BY_NORM[norm]), is_remote

    # Coincidencia parcial por nombre de ciudad (ej. "Quito, Ecuador" -> "quito")
    first_part = norm.split(",")[0].strip() if norm else ""
    for loc_norm, province in LOCATION_PROVINCE_BY_NORM.items():
        if first_part and (loc_norm.startswith(first_part) or first_part == loc_norm.split(",")[0].strip()):
            return loc_norm, normalize_text(province), is_remote

    return norm, None, is_remote


def _job_seniority_tier(job_level_raw: str) -> tuple[str, float]:
    level = normalize_text(job_level_raw)
    if any(k in level for k in ("practica", "pasantia", "trainee", "sin experiencia", "entry")):
        return "intern", 1.5
    if "junior / intermedio" in level or "junior/intermedio" in level:
        return "junior_mid", 2.6
    if "junior" in level:
        return "junior", 2.2
    if any(k in level for k in ("semi", "mid", "intermedio", "2 anos", "3 anos")):
        return "mid", 3.1
    if any(k in level for k in ("senior", "sr", "lead", "arquitect", "gerente", "jefe", "5 anos")):
        return "senior", 4.0
    return "mid", 2.8


def _skills_score(profile, job, reasons: list[str], missing: list[str]) -> float:
    """Evalúa habilidades (máximo 30 puntos)."""
    job_skills_raw = [str(s).strip() for s in (job.skills or []) if str(s).strip()]
    job_skills_norm = [normalize_text(s) for s in job_skills_raw]
    cand_skills_raw = [str(s).strip() for s in (getattr(profile, "skills", None) or []) if str(s).strip()]
    cand_skills_norm = [normalize_text(s) for s in cand_skills_raw]

    job_body_tokens = _tokens(f"{job.title} {job.description}")
    pos_tokens = _tokens(profile.position)
    pref_tokens = set()
    for pj in (profile.preferred_jobs or []):
        pref_tokens |= _tokens(pj)

    if not job_skills_norm:
        overlap = len((pos_tokens | pref_tokens) & job_body_tokens)
        pts = min(22.0, 14.0 + overlap * 2.0)
        reasons.append("La oferta evalúa competencias generales afines al puesto.")
        return round(pts, 2)

    if cand_skills_norm:
        matched: list[str] = []
        partial_hits = 0.0
        unmatched: list[str] = []

        for idx, req in enumerate(job_skills_norm):
            req_tokens = _tokens(req)
            if any(req == cs or req in cs or cs in req for cs in cand_skills_norm):
                matched.append(job_skills_raw[idx])
            elif req_tokens and any(len(req_tokens & _tokens(cs)) > 0 for cs in cand_skills_norm):
                partial_hits += 0.55
                unmatched.append(job_skills_raw[idx])
            else:
                unmatched.append(job_skills_raw[idx])

        direct_ratio = (len(matched) + partial_hits) / len(job_skills_norm)
        # Bonus por habilidades del candidato mencionadas en título o descripción
        extra_context_hits = sum(
            1
            for cs in cand_skills_norm
            if cs in normalize_text(f"{job.title} {job.description}")
            and not any(cs in m.lower() for m in matched)
        )
        context_bonus = min(3.5, extra_context_hits * 1.15)
        pts = min(30.0, round(direct_ratio * 26.5 + context_bonus, 2))

        if matched:
            reasons.append(f"Coincides en habilidades clave: {', '.join(matched)}.")
        if unmatched:
            missing.append(f"Habilidades por reforzar: {', '.join(unmatched[:4])}.")
        return pts

    # Si el usuario aún no cargó habilidades específicas, inferir señales de cargo/preferencias
    indirect_matches = [
        job_skills_raw[idx]
        for idx, req in enumerate(job_skills_norm)
        if (_tokens(req) & (pos_tokens | pref_tokens))
    ]
    pts = round((len(indirect_matches) / len(job_skills_norm)) * 12.0, 2)
    if indirect_matches:
        reasons.append(f"Relación indirecta desde tu perfil con: {', '.join(indirect_matches)}.")
    missing.append("Añade tus habilidades en tu perfil para afinar el cálculo de compatibilidad.")
    return pts


def _role_and_category_score(profile, job, reasons: list[str], missing: list[str]) -> float:
    """Evalúa cargo, profesión, cargos preferidos y categoría (máximo 25 puntos)."""
    pos_norm = normalize_text(profile.position)
    pos_entry = POSITION_BY_NORM.get(pos_norm)
    pos_keywords = set(pos_entry["keywords"]) if pos_entry else set()
    pos_tokens = _tokens(profile.position) | {normalize_text(k) for k in pos_keywords}

    pref_jobs_raw = [str(p).strip() for p in (profile.preferred_jobs or []) if str(p).strip()]
    pref_norms = [normalize_text(p) for p in pref_jobs_raw]

    job_title_norm = normalize_text(job.title)
    job_cat = (job.category or "").strip()
    job_title_tokens = _tokens(job.title)
    job_desc_tokens = _tokens(job.description)

    # 1) Similitud directa del cargo actual con el título del puesto (0 - 11 pts)
    title_pts = 0.0
    if pos_norm and (pos_norm in job_title_norm or job_title_norm in pos_norm):
        title_pts = 11.0
    elif pos_tokens and job_title_tokens:
        direct_overlap = len(_tokens(profile.position) & job_title_tokens)
        keyword_overlap = len(pos_tokens & (job_title_tokens | job_desc_tokens))
        union_size = max(1, len(_tokens(profile.position) | job_title_tokens))
        jaccard = direct_overlap / union_size
        title_pts = min(10.0, round(jaccard * 14.0 + min(4.0, keyword_overlap * 0.9), 2))

    # 2) Similitud de cargos preferidos (0 - 8 pts)
    pref_pts = 0.0
    matched_pref_label = ""
    for idx, pnorm in enumerate(pref_norms):
        pentry = POSITION_BY_NORM.get(pnorm)
        ptokens = _tokens(pnorm) | ({normalize_text(k) for k in pentry["keywords"]} if pentry else set())
        if pnorm and (pnorm in job_title_norm or job_title_norm in pnorm):
            pref_pts = 8.0
            matched_pref_label = pref_jobs_raw[idx]
            break
        overlap = len(_tokens(pnorm) & job_title_tokens)
        kw_hits = len(ptokens & (job_title_tokens | job_desc_tokens))
        candidate_score = min(7.2, overlap * 2.5 + kw_hits * 0.75)
        if candidate_score > pref_pts:
            pref_pts = candidate_score
            if overlap > 0 or kw_hits >= 2:
                matched_pref_label = pref_jobs_raw[idx]

    # 3) Afinidad por categoría profesional (0 - 6 pts)
    inferred_categories: set[str] = set()
    if pos_entry:
        inferred_categories.add(pos_entry["category"])
    for pnorm in pref_norms:
        pentry = POSITION_BY_NORM.get(pnorm)
        if pentry:
            inferred_categories.add(pentry["category"])
    deg_entry = DEGREE_BY_VALUE.get(getattr(profile, "academic_degree", "") or "")
    if deg_entry and deg_entry.get("category"):
        inferred_categories.add(deg_entry["category"])

    cat_pts = 0.0
    if job_cat in inferred_categories:
        cat_pts = 6.0
    elif any(job_cat in ADJACENT_CATEGORIES.get(c, set()) for c in inferred_categories):
        cat_pts = 2.6

    total_role_pts = min(25.0, round(title_pts + pref_pts + cat_pts, 2))

    if title_pts >= 8.5 and matched_pref_label:
        reasons.append(f"El puesto se alinea directamente con tu cargo y tu preferencia ({matched_pref_label}).")
    elif title_pts >= 6.0:
        reasons.append(f"Tu cargo ({profile.position}) tiene alta afinidad con '{job.title}'.")
    elif matched_pref_label:
        reasons.append(f"Coincide con tu cargo preferido: {matched_pref_label}.")
    elif cat_pts >= 6.0:
        reasons.append(f"Pertenece a tu área profesional principal ({job_cat}).")
    elif cat_pts > 0:
        reasons.append(f"Área relacionada ({job_cat}) con competencias transferibles.")
    else:
        missing.append(f"La categoría '{job_cat}' está alejada de tu perfil profesional actual.")

    return total_role_pts


def _education_and_experience_score(profile, job, reasons: list[str], missing: list[str]) -> float:
    """Evalúa formación académica y nivel de experiencia (máximo 18 puntos)."""
    job_tier, job_req_level = _job_seniority_tier(job.experience_level)
    exp = normalize_text(profile.experience) or "student"

    # Experiencia (máximo 10 pts)
    exp_map = {
        "student": {"intern": 10.0, "junior": 8.0, "junior_mid": 6.2, "mid": 3.8, "senior": 1.2},
        "graduate": {"intern": 9.2, "junior": 10.0, "junior_mid": 8.2, "mid": 5.8, "senior": 2.4},
        "worker": {"intern": 6.5, "junior": 7.8, "junior_mid": 9.0, "mid": 10.0, "senior": 10.0},
    }
    exp_pts = exp_map.get(exp, exp_map["student"]).get(job_tier, 6.0)

    if exp_pts >= 9.0:
        reasons.append(f"Tu nivel de experiencia coincide con el requerido ({job.experience_level}).")
    elif exp_pts <= 4.0:
        missing.append(f"La vacante solicita nivel '{job.experience_level}' por encima de tu etapa actual.")

    # Formación académica (máximo 8 pts)
    deg_code = getattr(profile, "academic_degree", "") or "estudiante_universitario"
    deg_entry = DEGREE_BY_VALUE.get(deg_code)
    if not deg_entry:
        deg_tier = 2.4
        deg_cat = None
        deg_label = "Formación general"
    else:
        deg_tier = deg_entry["tier"]
        deg_cat = deg_entry.get("category")
        deg_label = deg_entry["label"]

    tier_diff = deg_tier - job_req_level
    if tier_diff >= 0:
        level_pts = 4.5
    elif tier_diff >= -0.8:
        level_pts = 3.5
    elif tier_diff >= -1.5:
        level_pts = 2.2
    else:
        level_pts = 1.0

    field_pts = 0.0
    job_cat = (job.category or "").strip()
    if deg_cat and deg_cat == job_cat:
        field_pts = 3.5
        reasons.append(f"Tu titulación ({deg_label}) corresponde directamente al área {job_cat}.")
    elif deg_cat and job_cat in ADJACENT_CATEGORIES.get(deg_cat, set()):
        field_pts = 1.8
    elif deg_cat is None:
        # Grados transversales (bachillerato, estudiante, maestría general, etc.)
        field_pts = 2.0 if deg_tier >= 3.0 else 1.4
    else:
        field_pts = 0.4
        missing.append(f"Tu formación ({deg_label}) pertenece a otra rama distinta de {job_cat}.")

    return round(min(18.0, exp_pts + level_pts + field_pts), 2)


def _work_preferences_score(profile, job, reasons: list[str], missing: list[str]) -> float:
    """Evalúa preferencias laborales y disponibilidad (máximo 15 puntos)."""
    interest = normalize_text(profile.job_interest)
    if interest == "active":
        interest_pts = 5.0
        reasons.append("Disponibilidad inmediata (búsqueda activa).")
    elif interest == "maybe":
        interest_pts = 3.2
    else:
        interest_pts = 1.0
        missing.append("Tu perfil figura como no disponible por ahora.")

    prefs_norm = set(_tokenize_list(getattr(profile, "work_preferences", None)))
    job_type_norm = normalize_text(job.job_type)
    job_modality = normalize_text(_infer_job_modality(job))

    if not prefs_norm:
        # Usar el flag remote como señal de modalidad si aún no eligió preferencias explícitas
        if profile.remote and job_modality == "remoto":
            pref_pts = 9.0
            reasons.append("Modalidad remota acorde con tu preferencia de teletrabajo.")
        elif profile.remote and job_modality == "hibrido":
            pref_pts = 6.5
        else:
            pref_pts = 5.5
        return round(interest_pts + pref_pts, 2)

    type_prefs = {p for p in prefs_norm if p in {"tiempo completo", "medio tiempo", "practicas / pasantia", "por proyecto"}}
    mod_prefs = {p for p in prefs_norm if p in {"remoto", "hibrido", "presencial"}}

    type_pts = 3.0
    if type_prefs:
        if any(tp in job_type_norm or job_type_norm in tp for tp in type_prefs):
            type_pts = 5.0
            reasons.append(f"Tipo de jornada compatible ({job.job_type}).")
        else:
            type_pts = 1.2
            missing.append(f"La jornada '{job.job_type}' difiere de tus preferencias laborales.")

    mod_pts = 3.0
    if mod_prefs or profile.remote:
        effective_mods = set(mod_prefs)
        if profile.remote:
            effective_mods.add("remoto")
        if job_modality in effective_mods:
            mod_pts = 5.0
            reasons.append(f"Modalidad '{_infer_job_modality(job)}' coincide con tus preferencias.")
        elif job_modality == "hibrido" and ("remoto" in effective_mods or "presencial" in effective_mods):
            mod_pts = 3.2
        else:
            mod_pts = 1.2
            missing.append(f"Modalidad {_infer_job_modality(job).lower()} fuera de tus preferencias.")

    return round(min(15.0, interest_pts + type_pts + mod_pts), 2)


def _location_score(profile, job, reasons: list[str], missing: list[str]) -> float:
    """Evalúa coincidencia geográfica y teletrabajo (máximo 12 puntos)."""
    job_city, job_province, job_is_remote = _extract_location_parts(job.location)
    job_modality = _infer_job_modality(job)
    cand_city, cand_province, _ = _extract_location_parts(profile.location)

    pref_locs_raw = [str(p).strip() for p in (profile.preferred_locations or []) if str(p).strip()]
    pref_parts = [_extract_location_parts(pl) for pl in pref_locs_raw]

    prefs_norm = set(_tokenize_list(getattr(profile, "work_preferences", None)))
    wants_remote = bool(profile.remote or "remoto" in prefs_norm or any(r for _, _, r in pref_parts))

    if (job_is_remote or job_modality == "Remoto") and wants_remote:
        reasons.append("Modalidad remota alineada con tu disponibilidad.")
        return 12.0

    if cand_city and job_city and (cand_city == job_city or cand_city in job_city or job_city in cand_city):
        reasons.append(f"Ubicación exacta en tu ciudad ({profile.location}).")
        return 12.0

    for pl_city, _, pl_remote in pref_parts:
        if not pl_remote and pl_city and job_city and (pl_city == job_city or pl_city in job_city or job_city in pl_city):
            reasons.append("Coincide con una de tus ubicaciones preferidas.")
            return 10.5

    if cand_province and job_province and cand_province == job_province:
        reasons.append(f"Misma provincia ({job_province.title()}) que tu ubicación actual.")
        return 8.5

    if any(pl_prov and job_province and pl_prov == job_province for _, pl_prov, _ in pref_parts):
        reasons.append("Misma provincia que una de tus ubicaciones preferidas.")
        return 7.8

    if job_is_remote or job_modality == "Remoto":
        reasons.append("Vacante remota sin necesidad de traslado.")
        return 7.5

    if job_modality == "Híbrido":
        missing.append(f"Ubicación híbrida en '{job.location}' distinta a tu ciudad.")
        return 3.5

    missing.append(f"Ubicación presencial en '{job.location}' distinta a tu ciudad o preferencias.")
    return 1.5


def calculate_job_affinity(user, job) -> dict[str, Any]:
    """Calcula afinidad real (0-100) y explicación detallada entre un usuario y una oferta."""
    reasons: list[str] = []
    missing: list[str] = []

    if not user or not getattr(user, "is_authenticated", False):
        return {
            "score": 0,
            "level": "Sin sesión",
            "reasons": ["Inicia sesión para calcular tu afinidad real con esta oferta."],
            "missing_requirements": [],
        }

    profile = getattr(user, "profile", None)
    if not profile:
        return {
            "score": 15,
            "level": "Baja",
            "reasons": ["Cuenta activa sin perfil profesional completado."],
            "missing_requirements": ["Completa tu perfil profesional, habilidades y preferencias."],
        }

    skills_pts = _skills_score(profile, job, reasons, missing)            # max 30
    role_pts = _role_and_category_score(profile, job, reasons, missing)   # max 25
    edu_exp_pts = _education_and_experience_score(profile, job, reasons, missing)  # max 18
    pref_pts = _work_preferences_score(profile, job, reasons, missing)    # max 15
    loc_pts = _location_score(profile, job, reasons, missing)             # max 12

    total = round(skills_pts + role_pts + edu_exp_pts + pref_pts + loc_pts)
    score = max(5, min(100, int(total)))

    if score <= 30:
        level = "Baja"
    elif score <= 50:
        level = "Limitada"
    elif score <= 70:
        level = "Media"
    elif score <= 85:
        level = "Alta"
    else:
        level = "Excelente"

    return {
        "score": score,
        "level": level,
        "reasons": reasons,
        "missing_requirements": missing,
    }
