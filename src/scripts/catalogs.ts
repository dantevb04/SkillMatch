import { fetchCatalogsAPI } from "../services/api";

export interface CatalogLocation {
  value: string;
  label: string;
  province: string;
  is_remote: boolean;
}

export interface CatalogPosition {
  value: string;
  category: string;
}

export interface CatalogDegree {
  value: string;
  label: string;
  group: string;
  category: string | null;
}

export interface SkillMatchCatalogs {
  locations: CatalogLocation[];
  positions: CatalogPosition[];
  academic_degrees: CatalogDegree[];
  skills: string[];
  work_preferences: string[];
  job_types: string[];
  categories: string[];
}

export function normalizeText(value: string | null | undefined): string {
  if (!value) return "";
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim()
    .replace(/\s+/g, " ");
}

export const FALLBACK_CATALOGS: SkillMatchCatalogs = {
  locations: [
    { value: "Quito, Ecuador", label: "Quito — Pichincha, Ecuador", province: "Pichincha", is_remote: false },
    { value: "Guayaquil, Ecuador", label: "Guayaquil — Guayas, Ecuador", province: "Guayas", is_remote: false },
    { value: "Cuenca, Ecuador", label: "Cuenca — Azuay, Ecuador", province: "Azuay", is_remote: false },
    { value: "Santo Domingo, Ecuador", label: "Santo Domingo — Santo Domingo de los Tsáchilas, Ecuador", province: "Santo Domingo de los Tsáchilas", is_remote: false },
    { value: "Ambato, Ecuador", label: "Ambato — Tungurahua, Ecuador", province: "Tungurahua", is_remote: false },
    { value: "Manta, Ecuador", label: "Manta — Manabí, Ecuador", province: "Manabí", is_remote: false },
    { value: "Portoviejo, Ecuador", label: "Portoviejo — Manabí, Ecuador", province: "Manabí", is_remote: false },
    { value: "Machala, Ecuador", label: "Machala — El Oro, Ecuador", province: "El Oro", is_remote: false },
    { value: "Loja, Ecuador", label: "Loja — Loja, Ecuador", province: "Loja", is_remote: false },
    { value: "Ibarra, Ecuador", label: "Ibarra — Imbabura, Ecuador", province: "Imbabura", is_remote: false },
    { value: "Riobamba, Ecuador", label: "Riobamba — Chimborazo, Ecuador", province: "Chimborazo", is_remote: false },
    { value: "Esmeraldas, Ecuador", label: "Esmeraldas — Esmeraldas, Ecuador", province: "Esmeraldas", is_remote: false },
    { value: "Latacunga, Ecuador", label: "Latacunga — Cotopaxi, Ecuador", province: "Cotopaxi", is_remote: false },
    { value: "Quevedo, Ecuador", label: "Quevedo — Los Ríos, Ecuador", province: "Los Ríos", is_remote: false },
    { value: "Babahoyo, Ecuador", label: "Babahoyo — Los Ríos, Ecuador", province: "Los Ríos", is_remote: false },
    { value: "Milagro, Ecuador", label: "Milagro — Guayas, Ecuador", province: "Guayas", is_remote: false },
    { value: "Daule, Ecuador", label: "Daule — Guayas, Ecuador", province: "Guayas", is_remote: false },
    { value: "Samborondón, Ecuador", label: "Samborondón — Guayas, Ecuador", province: "Guayas", is_remote: false },
    { value: "Salinas, Ecuador", label: "Salinas — Santa Elena, Ecuador", province: "Santa Elena", is_remote: false },
    { value: "Santa Elena, Ecuador", label: "Santa Elena — Santa Elena, Ecuador", province: "Santa Elena", is_remote: false },
    { value: "La Libertad, Ecuador", label: "La Libertad — Santa Elena, Ecuador", province: "Santa Elena", is_remote: false },
    { value: "Otavalo, Ecuador", label: "Otavalo — Imbabura, Ecuador", province: "Imbabura", is_remote: false },
    { value: "Sangolquí, Ecuador", label: "Sangolquí (Rumiñahui) — Pichincha, Ecuador", province: "Pichincha", is_remote: false },
    { value: "Cayambe, Ecuador", label: "Cayambe — Pichincha, Ecuador", province: "Pichincha", is_remote: false },
    { value: "San Miguel de los Bancos, Ecuador", label: "San Miguel de los Bancos — Pichincha, Ecuador", province: "Pichincha", is_remote: false },
    { value: "Tulcán, Ecuador", label: "Tulcán — Carchi, Ecuador", province: "Carchi", is_remote: false },
    { value: "Guaranda, Ecuador", label: "Guaranda — Bolívar, Ecuador", province: "Bolívar", is_remote: false },
    { value: "Azogues, Ecuador", label: "Azogues — Cañar, Ecuador", province: "Cañar", is_remote: false },
    { value: "Tena, Ecuador", label: "Tena — Napo, Ecuador", province: "Napo", is_remote: false },
    { value: "Puyo, Ecuador", label: "Puyo — Pastaza, Ecuador", province: "Pastaza", is_remote: false },
    { value: "Macas, Ecuador", label: "Macas — Morona Santiago, Ecuador", province: "Morona Santiago", is_remote: false },
    { value: "Nueva Loja, Ecuador", label: "Nueva Loja (Lago Agrio) — Sucumbíos, Ecuador", province: "Sucumbíos", is_remote: false },
    { value: "El Coca, Ecuador", label: "Francisco de Orellana (El Coca) — Orellana, Ecuador", province: "Orellana", is_remote: false },
    { value: "Zamora, Ecuador", label: "Zamora — Zamora Chinchipe, Ecuador", province: "Zamora Chinchipe", is_remote: false },
    { value: "Galápagos, Ecuador", label: "Puerto Baquerizo Moreno / Santa Cruz — Galápagos, Ecuador", province: "Galápagos", is_remote: false },
    { value: "Pichincha, Ecuador", label: "Provincia de Pichincha, Ecuador", province: "Pichincha", is_remote: false },
    { value: "Guayas, Ecuador", label: "Provincia del Guayas, Ecuador", province: "Guayas", is_remote: false },
    { value: "Azuay, Ecuador", label: "Provincia del Azuay, Ecuador", province: "Azuay", is_remote: false },
    { value: "Santo Domingo de los Tsáchilas, Ecuador", label: "Provincia de Santo Domingo de los Tsáchilas, Ecuador", province: "Santo Domingo de los Tsáchilas", is_remote: false },
    { value: "Manabí, Ecuador", label: "Provincia de Manabí, Ecuador", province: "Manabí", is_remote: false },
    { value: "Tungurahua, Ecuador", label: "Provincia de Tungurahua, Ecuador", province: "Tungurahua", is_remote: false },
    { value: "El Oro, Ecuador", label: "Provincia de El Oro, Ecuador", province: "El Oro", is_remote: false },
    { value: "Loja, Ecuador", label: "Provincia de Loja, Ecuador", province: "Loja", is_remote: false },
    { value: "Imbabura, Ecuador", label: "Provincia de Imbabura, Ecuador", province: "Imbabura", is_remote: false },
    { value: "Chimborazo, Ecuador", label: "Provincia de Chimborazo, Ecuador", province: "Chimborazo", is_remote: false },
    { value: "Esmeraldas, Ecuador", label: "Provincia de Esmeraldas, Ecuador", province: "Esmeraldas", is_remote: false },
    { value: "Cotopaxi, Ecuador", label: "Provincia de Cotopaxi, Ecuador", province: "Cotopaxi", is_remote: false },
    { value: "Los Ríos, Ecuador", label: "Provincia de Los Ríos, Ecuador", province: "Los Ríos", is_remote: false },
    { value: "Santa Elena, Ecuador", label: "Provincia de Santa Elena, Ecuador", province: "Santa Elena", is_remote: false },
    { value: "Remoto (Ecuador)", label: "Remoto — Todo Ecuador", province: "Remoto", is_remote: true },
    { value: "Remoto (Ecuador / LATAM)", label: "Remoto — Ecuador / LATAM", province: "Remoto", is_remote: true },
    { value: "Remoto Internacional", label: "Remoto Internacional", province: "Remoto", is_remote: true },
    { value: "Bogotá, Colombia", label: "Bogotá — Colombia", province: "Colombia", is_remote: false },
    { value: "Medellín, Colombia", label: "Medellín — Colombia", province: "Colombia", is_remote: false },
    { value: "Lima, Perú", label: "Lima — Perú", province: "Perú", is_remote: false },
    { value: "Santiago, Chile", label: "Santiago — Chile", province: "Chile", is_remote: false },
    { value: "Buenos Aires, Argentina", label: "Buenos Aires — Argentina", province: "Argentina", is_remote: false },
    { value: "Ciudad de México, México", label: "Ciudad de México — México", province: "México", is_remote: false },
    { value: "Madrid, España", label: "Madrid — España", province: "España", is_remote: false },
    { value: "Barcelona, España", label: "Barcelona — España", province: "España", is_remote: false },
  ],
  positions: [
    { value: "Desarrollador web", category: "Tecnología" },
    { value: "Desarrollador frontend", category: "Tecnología" },
    { value: "Desarrollador backend", category: "Tecnología" },
    { value: "Desarrollador full stack", category: "Tecnología" },
    { value: "Ingeniero de software", category: "Tecnología" },
    { value: "Programador", category: "Tecnología" },
    { value: "Desarrollador mobile", category: "Tecnología" },
    { value: "Ingeniero DevOps", category: "Tecnología" },
    { value: "Arquitecto cloud", category: "Tecnología" },
    { value: "Analista de sistemas", category: "Tecnología" },
    { value: "Analista funcional de sistemas", category: "Tecnología" },
    { value: "Analista de datos", category: "Tecnología" },
    { value: "Científico de datos", category: "Tecnología" },
    { value: "Ingeniero de datos", category: "Tecnología" },
    { value: "Especialista en inteligencia artificial", category: "Tecnología" },
    { value: "Especialista en ciberseguridad", category: "Tecnología" },
    { value: "Ingeniero QA / Testing", category: "Tecnología" },
    { value: "Administrador de bases de datos", category: "Tecnología" },
    { value: "Administrador de redes", category: "Tecnología" },
    { value: "Administrador de sistemas", category: "Tecnología" },
    { value: "Técnico de soporte TI", category: "Tecnología" },
    { value: "Scrum Master", category: "Tecnología" },
    { value: "Consultor ERP", category: "Tecnología" },
    { value: "Especialista en automatización RPA", category: "Tecnología" },
    { value: "Pasante de desarrollo de software", category: "Tecnología" },
    { value: "Diseñador gráfico", category: "Diseño" },
    { value: "Diseñador UX/UI", category: "Diseño" },
    { value: "Product Designer", category: "Diseño" },
    { value: "Diseñador web", category: "Diseño" },
    { value: "Diseñador multimedia", category: "Diseño" },
    { value: "Ilustrador digital", category: "Diseño" },
    { value: "Editor de video", category: "Diseño" },
    { value: "Fotógrafo", category: "Diseño" },
    { value: "Diseñador 3D", category: "Diseño" },
    { value: "Investigador UX", category: "Diseño" },
    { value: "UX Writer", category: "Diseño" },
    { value: "Diseñador editorial", category: "Diseño" },
    { value: "Pasante de diseño gráfico", category: "Diseño" },
    { value: "Especialista en marketing digital", category: "Marketing" },
    { value: "Community manager", category: "Marketing" },
    { value: "Analista SEO", category: "Marketing" },
    { value: "Copywriter", category: "Marketing" },
    { value: "Growth Marketing Manager", category: "Marketing" },
    { value: "Especialista en Email Marketing y CRM", category: "Marketing" },
    { value: "Media Buyer", category: "Marketing" },
    { value: "Analista de investigación de mercados", category: "Marketing" },
    { value: "Gestor de E-Commerce", category: "Marketing" },
    { value: "Creador de contenido digital", category: "Marketing" },
    { value: "Coordinador de marca y comunicación", category: "Marketing" },
    { value: "Especialista en analítica web", category: "Marketing" },
    { value: "Asistente comercial y trade marketing", category: "Marketing" },
    { value: "Pasante de marketing digital", category: "Marketing" },
    { value: "Asistente administrativo", category: "Administración" },
    { value: "Auxiliar contable", category: "Administración" },
    { value: "Contador general", category: "Administración" },
    { value: "Analista financiero", category: "Administración" },
    { value: "Analista de talento humano", category: "Administración" },
    { value: "Especialista en nómina", category: "Administración" },
    { value: "Asistente de ventas", category: "Administración" },
    { value: "Ejecutivo comercial", category: "Administración" },
    { value: "Representante de atención al cliente", category: "Administración" },
    { value: "Coordinador de operaciones", category: "Administración" },
    { value: "Jefe de logística y cadena de suministro", category: "Administración" },
    { value: "Asistente de compras", category: "Administración" },
    { value: "Supervisor de bodega e inventarios", category: "Administración" },
    { value: "Gerente de proyectos", category: "Administración" },
    { value: "Asistente legal y cumplimiento", category: "Administración" },
    { value: "Asistente de gerencia", category: "Administración" },
    { value: "Recepcionista", category: "Administración" },
    { value: "Analista de control de calidad", category: "Administración" },
    { value: "Coordinador de cobranzas", category: "Administración" },
    { value: "Pasante de administración", category: "Administración" },
    { value: "Ingeniero industrial", category: "Ingeniería" },
    { value: "Ingeniero civil", category: "Ingeniería" },
    { value: "Ingeniero eléctrico", category: "Ingeniería" },
    { value: "Ingeniero electrónico", category: "Ingeniería" },
    { value: "Ingeniero mecánico", category: "Ingeniería" },
    { value: "Ingeniero de telecomunicaciones", category: "Ingeniería" },
    { value: "Ingeniero ambiental", category: "Ingeniería" },
    { value: "Ingeniero agroindustrial", category: "Ingeniería" },
    { value: "Analista de seguridad y salud ocupacional", category: "Ingeniería" },
    { value: "Dibujante técnico CAD", category: "Ingeniería" },
    { value: "Pasante de ingeniería", category: "Ingeniería" },
    { value: "Docente / Profesor", category: "Salud y Educación" },
    { value: "Tutor de programación", category: "Salud y Educación" },
    { value: "Diseñador instruccional E-Learning", category: "Salud y Educación" },
    { value: "Coordinador académico", category: "Salud y Educación" },
    { value: "Enfermero/a ocupacional", category: "Salud y Educación" },
    { value: "Psicólogo organizacional", category: "Salud y Educación" },
    { value: "Asistente de laboratorio clínico", category: "Salud y Educación" },
    { value: "Nutricionista", category: "Salud y Educación" },
    { value: "Especialista en capacitación y desarrollo", category: "Salud y Educación" },
    { value: "Auxiliar de farmacia", category: "Salud y Educación" },
  ],
  academic_degrees: [
    { value: "educacion_media", label: "Bachillerato / Educación Media", group: "Educación Básica y Media", category: null },
    { value: "tecnico_ti", label: "Técnico / Tecnólogo en Desarrollo de Software o TI", group: "Formación Técnica y Tecnológica", category: "Tecnología" },
    { value: "tecnico_diseno", label: "Técnico / Tecnólogo en Diseño Gráfico o Multimedia", group: "Formación Técnica y Tecnológica", category: "Diseño" },
    { value: "tecnico_admin", label: "Técnico / Tecnólogo en Administración o Contabilidad", group: "Formación Técnica y Tecnológica", category: "Administración" },
    { value: "tecnico_general", label: "Técnico / Tecnólogo Superior (Otra área)", group: "Formación Técnica y Tecnológica", category: null },
    { value: "estudiante_universitario", label: "Estudiante Universitario (En curso)", group: "Educación Superior - En Curso", category: null },
    { value: "egresado_universitario", label: "Egresado Universitario", group: "Educación Superior - Grado", category: null },
    { value: "ing_ti", label: "Ingeniería en Sistemas / Software / Ciencias de la Computación", group: "Educación Superior - Grado", category: "Tecnología" },
    { value: "ing_general", label: "Ingeniería Industrial / Civil / Eléctrica / Mecánica / Afines", group: "Educación Superior - Grado", category: "Ingeniería" },
    { value: "lic_diseno", label: "Licenciatura en Diseño Gráfico / UX / Comunicación Visual", group: "Educación Superior - Grado", category: "Diseño" },
    { value: "lic_marketing", label: "Licenciatura en Marketing / Publicidad / Comunicación", group: "Educación Superior - Grado", category: "Marketing" },
    { value: "lic_admin", label: "Licenciatura / Ingeniería en Administración, Contabilidad o Finanzas", group: "Educación Superior - Grado", category: "Administración" },
    { value: "lic_salud_educacion", label: "Licenciatura en Educación, Psicología, Enfermería o Salud", group: "Educación Superior - Grado", category: "Salud y Educación" },
    { value: "grado_general", label: "Otro Título de Tercer Nivel (Licenciatura / Ingeniería)", group: "Educación Superior - Grado", category: null },
    { value: "certificacion_especializada", label: "Diplomado / Certificación Profesional Especializada", group: "Formación Continua y Posgrado", category: null },
    { value: "maestria", label: "Maestría / Especialización (Cuarto Nivel)", group: "Formación Continua y Posgrado", category: null },
    { value: "doctorado", label: "Doctorado / PhD", group: "Formación Continua y Posgrado", category: null },
  ],
  skills: [
    "Accesibilidad", "Adobe Illustrator", "After Effects", "Análisis Financiero", "Astro",
    "Atención al Cliente", "AutoCAD", "Automatización Industrial", "AWS", "Bioseguridad",
    "Blender", "BPM", "Branding", "C#", "Cadena de Suministro", "Canva", "Cobranzas",
    "Compras", "Comunicación Asertiva", "Conciliación Bancaria", "Contabilidad", "Copywriting",
    "Creación de Contenido", "CRM", "CRO", "CSS3", "Dart", "Declaraciones SRI",
    "Design Systems", "Diseño Editorial", "Diseño Instruccional", "Diseño UX/UI", "Django",
    "Django REST", "Docencia Virtual", "Docker", "E-Commerce", "Email Marketing", "Enfermería",
    "Entrevistas", "ERP", "Excel", "Excel Avanzado", "Facturación", "Fibra Óptica", "Figma",
    "Flutter", "Fotografía", "Gestión Documental", "Git", "Google Ads", "Google Analytics",
    "HACCP", "HTML5", "HubSpot", "Ilustración Digital", "InDesign", "Inglés B2/C1",
    "Inventarios", "Investigación de Mercados", "ISO 14001", "ISO 9001", "JavaScript", "Jira",
    "Kanban", "Kubernetes", "Lean Manufacturing", "Levantamiento de Requisitos", "Liderazgo",
    "Lightroom", "Linux", "Logística", "Looker Studio", "Machine Learning", "Marketing Digital",
    "Meta Ads", "Microsoft Office", "Moodle", "Negociación", ".NET Core", "NIIF", "NLP",
    "Node.js", "Nómina IESS / SUT", "Normativa SSO", "Nutrición Clínica", "Organización",
    "OWASP", "Photoshop", "PHP", "Playwright", "PLC", "PostgreSQL", "Power BI",
    "Premiere Pro", "Presupuestos", "Primeros Auxilios", "Prototipado", "Psicología Organizacional",
    "Pytest", "Python", "React", "Reclutamiento", "Redes", "Redes Sociales", "Redis",
    "REST APIs", "Revit", "RPA", "Salud Ocupacional", "Scrum", "Search Console",
    "Seguridad Industrial", "Seguridad Informática", "SEO", "Six Sigma", "SolidWorks",
    "Soporte Técnico", "SQL", "SQL Server", "Storytelling", "Talento Humano", "Testing QA",
    "TikTok Ads", "Tipografía", "Trabajo en equipo", "Tributación Ecuador", "TypeScript",
    "UML", "UX Research", "UX Writing", "Ventas B2B", "Vue.js", "WordPress",
  ],
  work_preferences: [
    "Tiempo completo",
    "Medio tiempo",
    "Prácticas / Pasantía",
    "Por proyecto",
    "Remoto",
    "Híbrido",
    "Presencial",
  ],
  job_types: [
    "Tiempo completo",
    "Medio tiempo",
    "Prácticas / Pasantía",
    "Por proyecto",
  ],
  categories: [
    "Tecnología",
    "Diseño",
    "Marketing",
    "Administración",
    "Ingeniería",
    "Salud y Educación",
  ],
};

let cachedCatalogs: SkillMatchCatalogs | null = null;

export async function loadCatalogs(): Promise<SkillMatchCatalogs> {
  if (cachedCatalogs) return cachedCatalogs;
  try {
    const data = await fetchCatalogsAPI();
    if (data && Array.isArray(data.locations) && Array.isArray(data.positions)) {
      cachedCatalogs = data as SkillMatchCatalogs;
      return cachedCatalogs;
    }
  } catch {
    // Fallback al catálogo local si el backend no responde todavía
  }
  return FALLBACK_CATALOGS;
}

export function populateAcademicDegreeSelect(
  selectEl: HTMLSelectElement | null,
  degrees: CatalogDegree[],
  selectedValue = ""
) {
  if (!selectEl) return;
  selectEl.replaceChildren();

  const placeholderOption = document.createElement("option");
  placeholderOption.value = "";
  placeholderOption.textContent = "Selecciona tu titulación académica...";
  placeholderOption.disabled = true;
  placeholderOption.selected = !selectedValue;
  selectEl.appendChild(placeholderOption);

  const groups = new Map<string, CatalogDegree[]>();
  degrees.forEach((deg) => {
    const list = groups.get(deg.group) || [];
    list.push(deg);
    groups.set(deg.group, list);
  });

  groups.forEach((items, groupName) => {
    const optgroup = document.createElement("optgroup");
    optgroup.label = groupName;
    items.forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item.value;
      opt.textContent = item.label;
      if (selectedValue && item.value === selectedValue) {
        opt.selected = true;
      }
      optgroup.appendChild(opt);
    });
    selectEl.appendChild(optgroup);
  });

  if (selectedValue && degrees.some((d) => d.value === selectedValue)) {
    selectEl.value = selectedValue;
  }
}
