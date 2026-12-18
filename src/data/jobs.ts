export interface Job {
  id: string;
  company: string;
  initials: string;
  title: string;
  category: string;
  location: string;
  type: string;
  color: string;
  description: string;
  salary: string;
  postedDate: string;
  experienceLevel: string;
  skills: string[];
}

export const jobs: Job[] = [
  {
    id: "job-1",
    company: "Nexo Digital",
    initials: "ND",
    title: "Desarrollador web junior",
    category: "Tecnología",
    location: "Remoto",
    type: "Tiempo completo",
    color: "lavender",
    description: "Participa en proyectos web modernos utilizando tecnologías de vanguardia y desarrolla tus habilidades técnicas junto a profesionales senior.",
    salary: "$800 - $1,200 / mes",
    postedDate: "Hace 2 días",
    experienceLevel: "Junior / Sin experiencia",
    skills: ["HTML5", "CSS3", "JavaScript", "Git"]
  },
  {
    id: "job-2",
    company: "Punto Creativo",
    initials: "PC",
    title: "Diseñador gráfico",
    category: "Diseño",
    location: "Quito, Ecuador",
    type: "Tiempo completo",
    color: "peach",
    description: "Crea propuestas visuales impactantes para marcas globales, identidad corporativa y proyectos digitales innovadores.",
    salary: "$900 - $1,400 / mes",
    postedDate: "Hace 3 días",
    experienceLevel: "Intermedio",
    skills: ["Figma", "Adobe Illustrator", "Branding", "UI/UX"]
  },
  {
    id: "job-3",
    company: "Impulso Media",
    initials: "IM",
    title: "Asistente de marketing",
    category: "Marketing",
    location: "Híbrido",
    type: "Medio tiempo",
    color: "blue",
    description: "Colabora activamente en campañas de pauta digital, gestión de contenidos para redes sociales y comunicación estratégica.",
    salary: "$500 - $750 / mes",
    postedDate: "Hace 1 día",
    experienceLevel: "Junior",
    skills: ["Redes sociales", "Copywriting", "Google Ads", "Analytics"]
  },
  {
    id: "job-4",
    company: "Conecta Solutions",
    initials: "CS",
    title: "Asistente administrativo",
    category: "Administración",
    location: "Quito, Ecuador",
    type: "Tiempo completo",
    color: "green",
    description: "Apoya la organización, control documental y gestión eficiente de actividades de oficina y atención a clientes internos.",
    salary: "$650 - $900 / mes",
    postedDate: "Hace 4 días",
    experienceLevel: "Junior",
    skills: ["Excel", "Organización", "Atención al cliente", "Gestión documental"]
  }
];

export const categories = [
  { name: "Todas", description: "Todas las áreas", number: "00" },
  { name: "Tecnología", description: "Desarrollo y sistemas", number: "01" },
  { name: "Diseño", description: "Creatividad y contenido", number: "02" },
  { name: "Marketing", description: "Marcas y comunicación", number: "03" },
  { name: "Administración", description: "Gestión y negocios", number: "04" },
];