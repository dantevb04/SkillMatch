
const form = document.querySelector<HTMLFormElement>("#job-search");
const queryInput = document.querySelector<HTMLInputElement>("#job-query");
const locationInput = document.querySelector<HTMLInputElement>("#job-location");

const cards = Array.from(
  document.querySelectorAll<HTMLElement>(".job-card")
);

const chips = Array.from(
  document.querySelectorAll<HTMLButtonElement>(".filter-chip")
);

const status = document.querySelector<HTMLElement>("#search-status");
const count = document.querySelector<HTMLElement>("#results-count");
const emptyState = document.querySelector<HTMLElement>("#empty-state");
const clearButton = document.querySelector<HTMLButtonElement>("#clear-search");

const menuToggle = document.querySelector<HTMLButtonElement>("#menu-toggle");
const nav = document.querySelector<HTMLElement>("#main-navigation");
const navLinks = Array.from(
  document.querySelectorAll<HTMLAnchorElement>(".nav-link")
);

let activeCategory = "Todas";

function normalize(value: string): string {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

/* ============ BÚSQUEDA Y FILTROS ============ */

function updateJobs(): void {
  const query = normalize(queryInput?.value ?? "");
  const location = normalize(locationInput?.value ?? "");

  let visible = 0;

  cards.forEach((card) => {
    const content = normalize(card.dataset.search ?? "");
    const category = card.dataset.category ?? "";

    const matchesQuery = !query || content.includes(query);
    const matchesLocation = !location || content.includes(location);
    const matchesCategory =
      activeCategory === "Todas" || category === activeCategory;

    const matches = matchesQuery && matchesLocation && matchesCategory;

    card.hidden = !matches;

    if (matches) visible++;
  });

  if (count) {
    count.textContent =
      `${visible} ${visible === 1 ? "oportunidad" : "oportunidades"}`;
  }

  if (emptyState) {
    emptyState.hidden = visible !== 0;
  }

  if (status) {
    status.textContent = visible
      ? `Hay ${visible} ${visible === 1 ? "resultado" : "resultados"} en las ofertas de ejemplo.`
      : "No encontramos coincidencias. Prueba con otros términos.";
  }
}

function selectCategory(category: string): void {
  activeCategory = category;

  chips.forEach((chip) => {
    const selected = chip.dataset.filter === category;

    chip.classList.toggle("selected", selected);
    chip.setAttribute("aria-pressed", String(selected));
  });

  updateJobs();
}

/* ============ EVENTOS DEL BUSCADOR ============ */

form?.addEventListener("submit", (event) => {
  event.preventDefault();
  updateJobs();

  document.querySelector("#empleos")?.scrollIntoView({
    behavior: "smooth",
    block: "start",
  });
});

queryInput?.addEventListener("input", updateJobs);
locationInput?.addEventListener("input", updateJobs);

chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    selectCategory(chip.dataset.filter ?? "Todas");
  });
});

/* ============ TARJETAS DE CATEGORÍAS ============ */

document
  .querySelectorAll<HTMLButtonElement>("[data-category-link]")
  .forEach((button) => {
    button.addEventListener("click", () => {
      selectCategory(button.dataset.categoryLink ?? "Todas");

      document.querySelector("#empleos")?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    });
  });

/* ============ LIMPIAR BÚSQUEDA ============ */

clearButton?.addEventListener("click", () => {
  if (queryInput) queryInput.value = "";
  if (locationInput) locationInput.value = "";

  selectCategory("Todas");
  updateJobs();
});

/* ============ MENÚ MÓVIL ============ */

menuToggle?.addEventListener("click", () => {
  const expanded = menuToggle.getAttribute("aria-expanded") === "true";

  menuToggle.setAttribute("aria-expanded", String(!expanded));
  menuToggle.setAttribute(
    "aria-label",
    expanded ? "Abrir menú" : "Cerrar menú"
  );

  nav?.classList.toggle("nav-open", !expanded);
});

navLinks.forEach((link) => {
  link.addEventListener("click", () => {
    nav?.classList.remove("nav-open");
    menuToggle?.setAttribute("aria-expanded", "false");
    menuToggle?.setAttribute("aria-label", "Abrir menú");
  });
});

/* ============ SCROLLSPY ============ */

const header = document.querySelector<HTMLElement>("#site-header");

const spySections = [
  "inicio",
  "buscador",
  "empleos",
  "categorias",
  "empresas",
]
  .map((id) => document.getElementById(id))
  .filter((element): element is HTMLElement => element !== null);

const linkFor: Record<string, string> = {
  buscador: "empleos",
};

function setActive(sectionId: string): void {
  const target = linkFor[sectionId] ?? sectionId;

  navLinks.forEach((link) => {
    const isActive = link.getAttribute("href") === `#${target}`;

    link.classList.toggle("active", isActive);

    if (isActive) {
      link.setAttribute("aria-current", "true");
    } else {
      link.removeAttribute("aria-current");
    }
  });
}

function updateActiveLink(): void {
  if (spySections.length === 0) return;

  const offset = 140;
  let current = spySections[0].id;

  for (const section of spySections) {
    if (section.getBoundingClientRect().top <= offset) {
      current = section.id;
    }
  }

  const atBottom =
    window.innerHeight + window.scrollY >=
    document.body.scrollHeight - 4;

  if (atBottom) {
    current = spySections[spySections.length - 1].id;
  }

  setActive(current);

  header?.classList.toggle("scrolled", window.scrollY > 8);
}

window.addEventListener("scroll", updateActiveLink, {
  passive: true,
});

window.addEventListener("resize", updateActiveLink);

/* ============ INICIALIZACIÓN ============ */

updateJobs();
updateActiveLink();
