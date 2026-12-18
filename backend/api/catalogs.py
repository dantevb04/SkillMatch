import unicodedata


def normalize_text(value: str | None) -> str:
    """Normaliza texto removiendo tildes, espacios extra y pasando a minúsculas."""
    if not value:
        return ""
    text = unicodedata.normalize("NFD", str(value).strip())
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return " ".join(text.lower().split())


LOCATION_CATALOG = [
    # Ciudades principales y cantones de Ecuador (con provincia)
    {"value": "Quito, Ecuador", "label": "Quito — Pichincha, Ecuador", "province": "Pichincha", "is_remote": False},
    {"value": "Guayaquil, Ecuador", "label": "Guayaquil — Guayas, Ecuador", "province": "Guayas", "is_remote": False},
    {"value": "Cuenca, Ecuador", "label": "Cuenca — Azuay, Ecuador", "province": "Azuay", "is_remote": False},
    {"value": "Santo Domingo, Ecuador", "label": "Santo Domingo — Santo Domingo de los Tsáchilas, Ecuador", "province": "Santo Domingo de los Tsáchilas", "is_remote": False},
    {"value": "Ambato, Ecuador", "label": "Ambato — Tungurahua, Ecuador", "province": "Tungurahua", "is_remote": False},
    {"value": "Manta, Ecuador", "label": "Manta — Manabí, Ecuador", "province": "Manabí", "is_remote": False},
    {"value": "Portoviejo, Ecuador", "label": "Portoviejo — Manabí, Ecuador", "province": "Manabí", "is_remote": False},
    {"value": "Machala, Ecuador", "label": "Machala — El Oro, Ecuador", "province": "El Oro", "is_remote": False},
    {"value": "Loja, Ecuador", "label": "Loja — Loja, Ecuador", "province": "Loja", "is_remote": False},
    {"value": "Ibarra, Ecuador", "label": "Ibarra — Imbabura, Ecuador", "province": "Imbabura", "is_remote": False},
    {"value": "Riobamba, Ecuador", "label": "Riobamba — Chimborazo, Ecuador", "province": "Chimborazo", "is_remote": False},
    {"value": "Esmeraldas, Ecuador", "label": "Esmeraldas — Esmeraldas, Ecuador", "province": "Esmeraldas", "is_remote": False},
    {"value": "Latacunga, Ecuador", "label": "Latacunga — Cotopaxi, Ecuador", "province": "Cotopaxi", "is_remote": False},
    {"value": "Quevedo, Ecuador", "label": "Quevedo — Los Ríos, Ecuador", "province": "Los Ríos", "is_remote": False},
    {"value": "Babahoyo, Ecuador", "label": "Babahoyo — Los Ríos, Ecuador", "province": "Los Ríos", "is_remote": False},
    {"value": "Milagro, Ecuador", "label": "Milagro — Guayas, Ecuador", "province": "Guayas", "is_remote": False},
    {"value": "Daule, Ecuador", "label": "Daule — Guayas, Ecuador", "province": "Guayas", "is_remote": False},
    {"value": "Samborondón, Ecuador", "label": "Samborondón — Guayas, Ecuador", "province": "Guayas", "is_remote": False},
    {"value": "Salinas, Ecuador", "label": "Salinas — Santa Elena, Ecuador", "province": "Santa Elena", "is_remote": False},
    {"value": "Santa Elena, Ecuador", "label": "Santa Elena — Santa Elena, Ecuador", "province": "Santa Elena", "is_remote": False},
    {"value": "La Libertad, Ecuador", "label": "La Libertad — Santa Elena, Ecuador", "province": "Santa Elena", "is_remote": False},
    {"value": "Otavalo, Ecuador", "label": "Otavalo — Imbabura, Ecuador", "province": "Imbabura", "is_remote": False},
    {"value": "Sangolquí, Ecuador", "label": "Sangolquí (Rumiñahui) — Pichincha, Ecuador", "province": "Pichincha", "is_remote": False},
    {"value": "Cayambe, Ecuador", "label": "Cayambe — Pichincha, Ecuador", "province": "Pichincha", "is_remote": False},
    {"value": "San Miguel de los Bancos, Ecuador", "label": "San Miguel de los Bancos — Pichincha, Ecuador", "province": "Pichincha", "is_remote": False},
    {"value": "Tulcán, Ecuador", "label": "Tulcán — Carchi, Ecuador", "province": "Carchi", "is_remote": False},
    {"value": "Guaranda, Ecuador", "label": "Guaranda — Bolívar, Ecuador", "province": "Bolívar", "is_remote": False},
    {"value": "Azogues, Ecuador", "label": "Azogues — Cañar, Ecuador", "province": "Cañar", "is_remote": False},
    {"value": "Tena, Ecuador", "label": "Tena — Napo, Ecuador", "province": "Napo", "is_remote": False},
    {"value": "Puyo, Ecuador", "label": "Puyo — Pastaza, Ecuador", "province": "Pastaza", "is_remote": False},
    {"value": "Macas, Ecuador", "label": "Macas — Morona Santiago, Ecuador", "province": "Morona Santiago", "is_remote": False},
    {"value": "Nueva Loja, Ecuador", "label": "Nueva Loja (Lago Agrio) — Sucumbíos, Ecuador", "province": "Sucumbíos", "is_remote": False},
    {"value": "El Coca, Ecuador", "label": "Francisco de Orellana (El Coca) — Orellana, Ecuador", "province": "Orellana", "is_remote": False},
    {"value": "Zamora, Ecuador", "label": "Zamora — Zamora Chinchipe, Ecuador", "province": "Zamora Chinchipe", "is_remote": False},
    {"value": "Galápagos, Ecuador", "label": "Puerto Baquerizo Moreno / Santa Cruz — Galápagos, Ecuador", "province": "Galápagos", "is_remote": False},
    # Provincias de Ecuador
    {"value": "Pichincha, Ecuador", "label": "Provincia de Pichincha, Ecuador", "province": "Pichincha", "is_remote": False},
    {"value": "Guayas, Ecuador", "label": "Provincia del Guayas, Ecuador", "province": "Guayas", "is_remote": False},
    {"value": "Azuay, Ecuador", "label": "Provincia del Azuay, Ecuador", "province": "Azuay", "is_remote": False},
    {"value": "Santo Domingo de los Tsáchilas, Ecuador", "label": "Provincia de Santo Domingo de los Tsáchilas, Ecuador", "province": "Santo Domingo de los Tsáchilas", "is_remote": False},
    {"value": "Manabí, Ecuador", "label": "Provincia de Manabí, Ecuador", "province": "Manabí", "is_remote": False},
    {"value": "Tungurahua, Ecuador", "label": "Provincia de Tungurahua, Ecuador", "province": "Tungurahua", "is_remote": False},
    {"value": "El Oro, Ecuador", "label": "Provincia de El Oro, Ecuador", "province": "El Oro", "is_remote": False},
    {"value": "Loja, Ecuador", "label": "Provincia de Loja, Ecuador", "province": "Loja", "is_remote": False},
    {"value": "Imbabura, Ecuador", "label": "Provincia de Imbabura, Ecuador", "province": "Imbabura", "is_remote": False},
    {"value": "Chimborazo, Ecuador", "label": "Provincia de Chimborazo, Ecuador", "province": "Chimborazo", "is_remote": False},
    {"value": "Esmeraldas, Ecuador", "label": "Provincia de Esmeraldas, Ecuador", "province": "Esmeraldas", "is_remote": False},
    {"value": "Cotopaxi, Ecuador", "label": "Provincia de Cotopaxi, Ecuador", "province": "Cotopaxi", "is_remote": False},
    {"value": "Los Ríos, Ecuador", "label": "Provincia de Los Ríos, Ecuador", "province": "Los Ríos", "is_remote": False},
    {"value": "Santa Elena, Ecuador", "label": "Provincia de Santa Elena, Ecuador", "province": "Santa Elena", "is_remote": False},
    # Modalidades remotas y ubicaciones internacionales principales
    {"value": "Remoto (Ecuador)", "label": "Remoto — Todo Ecuador", "province": "Remoto", "is_remote": True},
    {"value": "Remoto (Ecuador / LATAM)", "label": "Remoto — Ecuador / LATAM", "province": "Remoto", "is_remote": True},
    {"value": "Remoto Internacional", "label": "Remoto Internacional", "province": "Remoto", "is_remote": True},
    {"value": "Bogotá, Colombia", "label": "Bogotá — Colombia", "province": "Colombia", "is_remote": False},
    {"value": "Medellín, Colombia", "label": "Medellín — Colombia", "province": "Colombia", "is_remote": False},
    {"value": "Lima, Perú", "label": "Lima — Perú", "province": "Perú", "is_remote": False},
    {"value": "Santiago, Chile", "label": "Santiago — Chile", "province": "Chile", "is_remote": False},
    {"value": "Buenos Aires, Argentina", "label": "Buenos Aires — Argentina", "province": "Argentina", "is_remote": False},
    {"value": "Ciudad de México, México", "label": "Ciudad de México — México", "province": "México", "is_remote": False},
    {"value": "Madrid, España", "label": "Madrid — España", "province": "España", "is_remote": False},
    {"value": "Barcelona, España", "label": "Barcelona — España", "province": "España", "is_remote": False},
]

POSITION_CATALOG = [
    # Tecnología
    {"value": "Desarrollador web", "category": "Tecnología", "keywords": ["web", "html", "css", "javascript", "frontend", "fullstack"]},
    {"value": "Desarrollador frontend", "category": "Tecnología", "keywords": ["frontend", "react", "vue", "astro", "typescript", "ui", "css"]},
    {"value": "Desarrollador backend", "category": "Tecnología", "keywords": ["backend", "python", "django", "node", "api", "sql", "postgresql"]},
    {"value": "Desarrollador full stack", "category": "Tecnología", "keywords": ["full stack", "fullstack", "python", "react", "astro", "django", "node"]},
    {"value": "Ingeniero de software", "category": "Tecnología", "keywords": ["software", "desarrollador", "arquitectura", "backend", "frontend", "git"]},
    {"value": "Programador", "category": "Tecnología", "keywords": ["programacion", "codigo", "software", "desarrollador"]},
    {"value": "Desarrollador mobile", "category": "Tecnología", "keywords": ["mobile", "flutter", "dart", "android", "ios", "apps"]},
    {"value": "Ingeniero DevOps", "category": "Tecnología", "keywords": ["devops", "docker", "kubernetes", "aws", "ci/cd", "linux", "cloud"]},
    {"value": "Arquitecto cloud", "category": "Tecnología", "keywords": ["cloud", "aws", "microservicios", "arquitectura", "docker"]},
    {"value": "Analista de sistemas", "category": "Tecnología", "keywords": ["sistemas", "requisitos", "uml", "sql", "funcional", "erp"]},
    {"value": "Analista funcional de sistemas", "category": "Tecnología", "keywords": ["funcional", "requisitos", "uml", "scrum", "procesos", "sql"]},
    {"value": "Analista de datos", "category": "Tecnología", "keywords": ["datos", "bi", "sql", "power bi", "python", "excel", "etl"]},
    {"value": "Científico de datos", "category": "Tecnología", "keywords": ["datos", "machine learning", "python", "nlp", "ia", "estadistica"]},
    {"value": "Ingeniero de datos", "category": "Tecnología", "keywords": ["datos", "etl", "pipelines", "sql", "postgresql", "airflow"]},
    {"value": "Especialista en inteligencia artificial", "category": "Tecnología", "keywords": ["ia", "machine learning", "nlp", "python", "modelos"]},
    {"value": "Especialista en ciberseguridad", "category": "Tecnología", "keywords": ["ciberseguridad", "seguridad", "owasp", "redes", "linux", "riesgos"]},
    {"value": "Ingeniero QA / Testing", "category": "Tecnología", "keywords": ["qa", "testing", "pruebas", "pytest", "playwright", "calidad"]},
    {"value": "Administrador de bases de datos", "category": "Tecnología", "keywords": ["dba", "postgresql", "sql", "backups", "indexacion"]},
    {"value": "Administrador de redes", "category": "Tecnología", "keywords": ["redes", "lan", "linux", "fibra", "seguridad"]},
    {"value": "Administrador de sistemas", "category": "Tecnología", "keywords": ["sistemas", "linux", "servidores", "cloud", "docker"]},
    {"value": "Técnico de soporte TI", "category": "Tecnología", "keywords": ["soporte", "mesa de ayuda", "hardware", "windows", "redes"]},
    {"value": "Scrum Master", "category": "Tecnología", "keywords": ["scrum", "agil", "kanban", "jira", "liderazgo"]},
    {"value": "Consultor ERP", "category": "Tecnología", "keywords": ["erp", "procesos", "sql", "sistemas"]},
    {"value": "Especialista en automatización RPA", "category": "Tecnología", "keywords": ["rpa", "automatizacion", "python", "bots", "excel"]},
    {"value": "Pasante de desarrollo de software", "category": "Tecnología", "keywords": ["pasante", "practicas", "software", "junior", "python", "javascript"]},
    # Diseño
    {"value": "Diseñador gráfico", "category": "Diseño", "keywords": ["grafico", "illustrator", "photoshop", "branding", "editorial", "packaging"]},
    {"value": "Diseñador UX/UI", "category": "Diseño", "keywords": ["ux", "ui", "figma", "prototipado", "usabilidad", "design systems"]},
    {"value": "Product Designer", "category": "Diseño", "keywords": ["product", "ux", "ui", "figma", "research", "design systems"]},
    {"value": "Diseñador web", "category": "Diseño", "keywords": ["web", "ui", "html5", "css3", "figma", "responsive"]},
    {"value": "Diseñador multimedia", "category": "Diseño", "keywords": ["multimedia", "motion", "after effects", "premiere", "animacion"]},
    {"value": "Ilustrador digital", "category": "Diseño", "keywords": ["ilustracion", "arte", "procreate", "illustrator", "color"]},
    {"value": "Editor de video", "category": "Diseño", "keywords": ["video", "premiere", "after effects", "postproduccion", "audio"]},
    {"value": "Fotógrafo", "category": "Diseño", "keywords": ["fotografia", "lightroom", "photoshop", "producto", "retoque"]},
    {"value": "Diseñador 3D", "category": "Diseño", "keywords": ["3d", "blender", "render", "modelado"]},
    {"value": "Investigador UX", "category": "Diseño", "keywords": ["ux research", "entrevistas", "usabilidad", "figma"]},
    {"value": "UX Writer", "category": "Diseño", "keywords": ["ux writing", "microcopy", "redaccion", "usabilidad"]},
    {"value": "Diseñador editorial", "category": "Diseño", "keywords": ["editorial", "indesign", "tipografia", "diagramacion"]},
    {"value": "Pasante de diseño gráfico", "category": "Diseño", "keywords": ["pasante", "practicas", "diseno", "canva", "illustrator"]},
    # Marketing
    {"value": "Especialista en marketing digital", "category": "Marketing", "keywords": ["marketing", "meta ads", "google ads", "seo", "analytics", "embudos"]},
    {"value": "Community manager", "category": "Marketing", "keywords": ["redes sociales", "contenido", "copywriting", "canva", "social media"]},
    {"value": "Analista SEO", "category": "Marketing", "keywords": ["seo", "search console", "keywords", "analitica web"]},
    {"value": "Copywriter", "category": "Marketing", "keywords": ["copywriting", "redaccion", "storytelling", "seo", "email"]},
    {"value": "Growth Marketing Manager", "category": "Marketing", "keywords": ["growth", "cro", "ab testing", "analitica", "automatizacion"]},
    {"value": "Especialista en Email Marketing y CRM", "category": "Marketing", "keywords": ["email", "crm", "hubspot", "segmentacion", "automatizacion"]},
    {"value": "Media Buyer", "category": "Marketing", "keywords": ["pauta", "meta ads", "tiktok ads", "google ads", "roas"]},
    {"value": "Analista de investigación de mercados", "category": "Marketing", "keywords": ["mercados", "encuestas", "estadistica", "consumidor"]},
    {"value": "Gestor de E-Commerce", "category": "Marketing", "keywords": ["ecommerce", "tienda", "cro", "catalogos", "analytics"]},
    {"value": "Creador de contenido digital", "category": "Marketing", "keywords": ["contenido", "reels", "tiktok", "guiones", "video"]},
    {"value": "Coordinador de marca y comunicación", "category": "Marketing", "keywords": ["marca", "branding", "comunicacion", "relaciones publicas"]},
    {"value": "Especialista en analítica web", "category": "Marketing", "keywords": ["ga4", "analytics", "tag manager", "looker", "conversiones"]},
    {"value": "Asistente comercial y trade marketing", "category": "Marketing", "keywords": ["trade marketing", "comercial", "activaciones", "ventas"]},
    {"value": "Pasante de marketing digital", "category": "Marketing", "keywords": ["pasante", "practicas", "marketing", "redes sociales"]},
    # Administración
    {"value": "Asistente administrativo", "category": "Administración", "keywords": ["administrativo", "gestion documental", "excel", "facturacion", "oficina"]},
    {"value": "Auxiliar contable", "category": "Administración", "keywords": ["contable", "contabilidad", "sri", "conciliacion", "facturacion"]},
    {"value": "Contador general", "category": "Administración", "keywords": ["contador", "niif", "tributacion", "estados financieros", "auditoria"]},
    {"value": "Analista financiero", "category": "Administración", "keywords": ["financiero", "presupuestos", "flujo de caja", "excel", "power bi"]},
    {"value": "Analista de talento humano", "category": "Administración", "keywords": ["talento humano", "reclutamiento", "entrevistas", "seleccion", "onboarding"]},
    {"value": "Especialista en nómina", "category": "Administración", "keywords": ["nomina", "iess", "sut", "legislacion laboral", "talento humano"]},
    {"value": "Asistente de ventas", "category": "Administración", "keywords": ["ventas", "comercial", "clientes", "crm"]},
    {"value": "Ejecutivo comercial", "category": "Administración", "keywords": ["comercial", "b2b", "ventas", "negociacion", "crm"]},
    {"value": "Representante de atención al cliente", "category": "Administración", "keywords": ["atencion al cliente", "soporte", "crm", "comunicacion"]},
    {"value": "Coordinador de operaciones", "category": "Administración", "keywords": ["operaciones", "kpis", "planificacion", "procesos"]},
    {"value": "Jefe de logística y cadena de suministro", "category": "Administración", "keywords": ["logistica", "cadena de suministro", "inventarios", "distribucion"]},
    {"value": "Asistente de compras", "category": "Administración", "keywords": ["compras", "proveedores", "negociacion", "inventario"]},
    {"value": "Supervisor de bodega e inventarios", "category": "Administración", "keywords": ["bodega", "inventarios", "kardex", "erp", "logistica"]},
    {"value": "Gerente de proyectos", "category": "Administración", "keywords": ["proyectos", "gestion", "liderazgo", "planificacion"]},
    {"value": "Asistente legal y cumplimiento", "category": "Administración", "keywords": ["legal", "contratos", "cumplimiento", "derecho"]},
    {"value": "Asistente de gerencia", "category": "Administración", "keywords": ["gerencia", "agenda", "coordinacion", "ejecutiva"]},
    {"value": "Recepcionista", "category": "Administración", "keywords": ["recepcion", "oficina", "agenda", "atencion"]},
    {"value": "Analista de control de calidad", "category": "Administración", "keywords": ["calidad", "iso 9001", "auditoria", "procesos"]},
    {"value": "Coordinador de cobranzas", "category": "Administración", "keywords": ["cobranzas", "credito", "cartera", "facturacion"]},
    {"value": "Pasante de administración", "category": "Administración", "keywords": ["pasante", "practicas", "administracion", "office"]},
    # Ingeniería
    {"value": "Ingeniero industrial", "category": "Ingeniería", "keywords": ["industrial", "lean", "six sigma", "mejora continua", "oee", "procesos"]},
    {"value": "Ingeniero civil", "category": "Ingeniería", "keywords": ["civil", "obra", "autocad", "presupuestos", "ms project"]},
    {"value": "Ingeniero eléctrico", "category": "Ingeniería", "keywords": ["electrico", "plc", "automatizacion", "mantenimiento"]},
    {"value": "Ingeniero electrónico", "category": "Ingeniería", "keywords": ["electronico", "instrumentacion", "sensores", "plc", "calibracion"]},
    {"value": "Ingeniero mecánico", "category": "Ingeniería", "keywords": ["mecanico", "solidworks", "autocad", "mantenimiento", "proyectos"]},
    {"value": "Ingeniero de telecomunicaciones", "category": "Ingeniería", "keywords": ["telecomunicaciones", "fibra optica", "gpon", "redes", "otdr"]},
    {"value": "Ingeniero ambiental", "category": "Ingeniería", "keywords": ["ambiental", "iso 14001", "residuos", "licenciamiento"]},
    {"value": "Ingeniero agroindustrial", "category": "Ingeniería", "keywords": ["agroindustrial", "haccp", "bpm", "inocuidad", "calidad"]},
    {"value": "Analista de seguridad y salud ocupacional", "category": "Ingeniería", "keywords": ["sso", "seguridad industrial", "riesgos", "inspecciones"]},
    {"value": "Dibujante técnico CAD", "category": "Ingeniería", "keywords": ["cad", "autocad", "revit", "planos"]},
    {"value": "Pasante de ingeniería", "category": "Ingeniería", "keywords": ["pasante", "practicas", "ingenieria", "autocad", "tiempos"]},
    # Salud y Educación
    {"value": "Docente / Profesor", "category": "Salud y Educación", "keywords": ["docente", "profesor", "ensenanza", "pedagogia", "educacion"]},
    {"value": "Tutor de programación", "category": "Salud y Educación", "keywords": ["tutor", "docencia", "programacion", "python", "logica"]},
    {"value": "Diseñador instruccional E-Learning", "category": "Salud y Educación", "keywords": ["instruccional", "moodle", "e-learning", "pedagogia", "lms"]},
    {"value": "Coordinador académico", "category": "Salud y Educación", "keywords": ["academico", "curricular", "docente", "gestion"]},
    {"value": "Enfermero/a ocupacional", "category": "Salud y Educación", "keywords": ["enfermeria", "salud ocupacional", "primeros auxilios", "atencion"]},
    {"value": "Psicólogo organizacional", "category": "Salud y Educación", "keywords": ["psicologia", "organizacional", "clima laboral", "psicometricas"]},
    {"value": "Asistente de laboratorio clínico", "category": "Salud y Educación", "keywords": ["laboratorio", "clinico", "muestras", "bioseguridad"]},
    {"value": "Nutricionista", "category": "Salud y Educación", "keywords": ["nutricion", "alimentaria", "bienestar", "salud"]},
    {"value": "Especialista en capacitación y desarrollo", "category": "Salud y Educación", "keywords": ["capacitacion", "andragogia", "lms", "formacion"]},
    {"value": "Auxiliar de farmacia", "category": "Salud y Educación", "keywords": ["farmacia", "dispensacion", "medicamentos", "inventarios"]},
]

ACADEMIC_DEGREE_CATALOG = [
    {"value": "educacion_media", "label": "Bachillerato / Educación Media", "group": "Educación Básica y Media", "tier": 1.0, "category": None},
    {"value": "tecnico_ti", "label": "Técnico / Tecnólogo en Desarrollo de Software o TI", "group": "Formación Técnica y Tecnológica", "tier": 2.2, "category": "Tecnología"},
    {"value": "tecnico_diseno", "label": "Técnico / Tecnólogo en Diseño Gráfico o Multimedia", "group": "Formación Técnica y Tecnológica", "tier": 2.2, "category": "Diseño"},
    {"value": "tecnico_admin", "label": "Técnico / Tecnólogo en Administración o Contabilidad", "group": "Formación Técnica y Tecnológica", "tier": 2.2, "category": "Administración"},
    {"value": "tecnico_general", "label": "Técnico / Tecnólogo Superior (Otra área)", "group": "Formación Técnica y Tecnológica", "tier": 2.0, "category": None},
    {"value": "estudiante_universitario", "label": "Estudiante Universitario (En curso)", "group": "Educación Superior - En Curso", "tier": 2.4, "category": None},
    {"value": "egresado_universitario", "label": "Egresado Universitario", "group": "Educación Superior - Grado", "tier": 3.0, "category": None},
    {"value": "ing_ti", "label": "Ingeniería en Sistemas / Software / Ciencias de la Computación", "group": "Educación Superior - Grado", "tier": 3.6, "category": "Tecnología"},
    {"value": "ing_general", "label": "Ingeniería Industrial / Civil / Eléctrica / Mecánica / Afines", "group": "Educación Superior - Grado", "tier": 3.6, "category": "Ingeniería"},
    {"value": "lic_diseno", "label": "Licenciatura en Diseño Gráfico / UX / Comunicación Visual", "group": "Educación Superior - Grado", "tier": 3.5, "category": "Diseño"},
    {"value": "lic_marketing", "label": "Licenciatura en Marketing / Publicidad / Comunicación", "group": "Educación Superior - Grado", "tier": 3.5, "category": "Marketing"},
    {"value": "lic_admin", "label": "Licenciatura / Ingeniería en Administración, Contabilidad o Finanzas", "group": "Educación Superior - Grado", "tier": 3.5, "category": "Administración"},
    {"value": "lic_salud_educacion", "label": "Licenciatura en Educación, Psicología, Enfermería o Salud", "group": "Educación Superior - Grado", "tier": 3.5, "category": "Salud y Educación"},
    {"value": "grado_general", "label": "Otro Título de Tercer Nivel (Licenciatura / Ingeniería)", "group": "Educación Superior - Grado", "tier": 3.4, "category": None},
    {"value": "certificacion_especializada", "label": "Diplomado / Certificación Profesional Especializada", "group": "Formación Continua y Posgrado", "tier": 3.8, "category": None},
    {"value": "maestria", "label": "Maestría / Especialización (Cuarto Nivel)", "group": "Formación Continua y Posgrado", "tier": 4.5, "category": None},
    {"value": "doctorado", "label": "Doctorado / PhD", "group": "Formación Continua y Posgrado", "tier": 5.0, "category": None},
]

SKILL_CATALOG = [
    # Tecnología
    "Python", "Django", "Django REST", "PostgreSQL", "SQL", "SQL Server",
    "JavaScript", "TypeScript", "React", "Vue.js", "Astro", "HTML5", "CSS3",
    "Node.js", "C#", ".NET Core", "PHP", "WordPress", "Flutter", "Dart",
    "REST APIs", "Git", "Docker", "Kubernetes", "AWS", "Linux", "Redis",
    "Power BI", "Machine Learning", "NLP", "Testing QA", "Pytest", "Playwright",
    "Seguridad Informática", "OWASP", "Redes", "Scrum", "Kanban", "Jira", "ERP",
    "Levantamiento de Requisitos", "UML", "Soporte Técnico", "RPA",
    # Diseño
    "Figma", "Diseño UX/UI", "UX Research", "UX Writing", "Design Systems",
    "Prototipado", "Accesibilidad", "Adobe Illustrator", "Photoshop", "InDesign",
    "After Effects", "Premiere Pro", "Canva", "Branding", "Tipografía",
    "Diseño Editorial", "Ilustración Digital", "Fotografía", "Lightroom", "Blender",
    # Marketing
    "Marketing Digital", "Meta Ads", "Google Ads", "TikTok Ads", "SEO",
    "Google Analytics", "Search Console", "Looker Studio", "Copywriting",
    "Storytelling", "Redes Sociales", "Creación de Contenido", "Email Marketing",
    "HubSpot", "CRM", "E-Commerce", "CRO", "Investigación de Mercados",
    # Administración y Negocios
    "Excel", "Excel Avanzado", "Microsoft Office", "Contabilidad", "NIIF",
    "Tributación Ecuador", "Declaraciones SRI", "Conciliación Bancaria",
    "Análisis Financiero", "Presupuestos", "Facturación", "Gestión Documental",
    "Talento Humano", "Reclutamiento", "Entrevistas", "Nómina IESS / SUT",
    "Atención al Cliente", "Ventas B2B", "Negociación", "Logística",
    "Cadena de Suministro", "Inventarios", "Compras", "Cobranzas",
    # Ingeniería
    "AutoCAD", "Revit", "SolidWorks", "Lean Manufacturing", "Six Sigma",
    "PLC", "Automatización Industrial", "Seguridad Industrial", "Normativa SSO",
    "ISO 9001", "ISO 14001", "HACCP", "BPM", "Fibra Óptica",
    # Salud, Educación y Habilidades Transversales
    "Docencia Virtual", "Moodle", "Diseño Instruccional", "Enfermería",
    "Salud Ocupacional", "Primeros Auxilios", "Psicología Organizacional",
    "Nutrición Clínica", "Bioseguridad", "Inglés B2/C1",
    "Liderazgo", "Trabajo en equipo", "Comunicación Asertiva", "Organización",
]

WORK_PREFERENCE_CATALOG = [
    "Tiempo completo",
    "Medio tiempo",
    "Prácticas / Pasantía",
    "Por proyecto",
    "Remoto",
    "Híbrido",
    "Presencial",
]

JOB_TYPE_CATALOG = [
    "Tiempo completo",
    "Medio tiempo",
    "Prácticas / Pasantía",
    "Por proyecto",
]

CATEGORY_CATALOG = [
    "Tecnología",
    "Diseño",
    "Marketing",
    "Administración",
    "Ingeniería",
    "Salud y Educación",
]

# Índices de búsqueda rápida normalizados (sin tildes, minúsculas) -> valor canónico
LOCATION_BY_NORM = {normalize_text(item["value"]): item["value"] for item in LOCATION_CATALOG}
LOCATION_PROVINCE_BY_NORM = {normalize_text(item["value"]): item["province"] for item in LOCATION_CATALOG}
POSITION_BY_NORM = {normalize_text(item["value"]): item for item in POSITION_CATALOG}
DEGREE_BY_VALUE = {item["value"]: item for item in ACADEMIC_DEGREE_CATALOG}
DEGREE_BY_NORM = {normalize_text(item["label"]): item for item in ACADEMIC_DEGREE_CATALOG}
SKILL_BY_NORM = {normalize_text(s): s for s in SKILL_CATALOG}
WORK_PREF_BY_NORM = {normalize_text(w): w for w in WORK_PREFERENCE_CATALOG}


def resolve_location(value: str | None) -> str | None:
    return LOCATION_BY_NORM.get(normalize_text(value))


def resolve_position(value: str | None) -> str | None:
    entry = POSITION_BY_NORM.get(normalize_text(value))
    return entry["value"] if entry else None


def resolve_academic_degree(value: str | None) -> str | None:
    if not value:
        return None
    raw = str(value).strip()
    if raw in DEGREE_BY_VALUE:
        return raw
    entry = DEGREE_BY_NORM.get(normalize_text(raw))
    return entry["value"] if entry else None


def resolve_skill(value: str | None) -> str | None:
    return SKILL_BY_NORM.get(normalize_text(value))


def resolve_work_preference(value: str | None) -> str | None:
    return WORK_PREF_BY_NORM.get(normalize_text(value))


def get_public_catalogs_payload() -> dict:
    return {
        "locations": LOCATION_CATALOG,
        "positions": [
            {"value": item["value"], "category": item["category"]}
            for item in POSITION_CATALOG
        ],
        "academic_degrees": [
            {
                "value": item["value"],
                "label": item["label"],
                "group": item["group"],
                "category": item["category"],
            }
            for item in ACADEMIC_DEGREE_CATALOG
        ],
        "skills": sorted(SKILL_CATALOG, key=lambda x: normalize_text(x)),
        "work_preferences": WORK_PREFERENCE_CATALOG,
        "job_types": JOB_TYPE_CATALOG,
        "categories": CATEGORY_CATALOG,
    }
