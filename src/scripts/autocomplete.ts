import { normalizeText } from "./catalogs";
import { createLucideSpan } from "./icons";

export interface ComboboxOption {
  value: string;
  label?: string;
  meta?: string;
}

export interface StrictSingleCombobox {
  getValue: () => string;
  setValue: (val: string) => void;
  isValid: () => boolean;
  updateOptions: (opts: ComboboxOption[]) => void;
  focus: () => void;
}

export interface StrictMultiCombobox {
  getValues: () => string[];
  setValues: (vals: string[]) => void;
  updateOptions: (opts: ComboboxOption[]) => void;
  clear: () => void;
}

function findExactMatch(options: ComboboxOption[], raw: string): ComboboxOption | undefined {
  const norm = normalizeText(raw);
  if (!norm) return undefined;
  return options.find(
    (opt) => normalizeText(opt.value) === norm || (opt.label && normalizeText(opt.label) === norm)
  );
}

function buildDropdownDOM(input: HTMLInputElement) {
  const wrapper = document.createElement("div");
  wrapper.className = "autocomplete-wrapper";

  const control = document.createElement("div");
  control.className = "autocomplete-control";

  const chevronBtn = document.createElement("button");
  chevronBtn.type = "button";
  chevronBtn.className = "autocomplete-chevron";
  chevronBtn.setAttribute("aria-label", "Mostrar opciones disponibles");
  chevronBtn.appendChild(createLucideSpan("chevron-down", 15));

  const clearBtn = document.createElement("button");
  clearBtn.type = "button";
  clearBtn.className = "autocomplete-clear";
  clearBtn.setAttribute("aria-label", "Limpiar selección");
  clearBtn.appendChild(createLucideSpan("x", 14));
  clearBtn.hidden = true;

  const dropdown = document.createElement("div");
  dropdown.className = "autocomplete-list";
  dropdown.setAttribute("role", "listbox");
  dropdown.hidden = true;

  input.parentNode?.insertBefore(wrapper, input);
  control.append(input, clearBtn, chevronBtn);
  wrapper.append(control, dropdown);

  input.setAttribute("autocomplete", "off");
  input.setAttribute("role", "combobox");
  input.setAttribute("aria-autocomplete", "list");
  input.setAttribute("aria-expanded", "false");

  return { wrapper, control, chevronBtn, clearBtn, dropdown };
}

function filterOptions(options: ComboboxOption[], query: string, excludedNorms?: Set<string>): ComboboxOption[] {
  const qNorm = normalizeText(query);
  const available = excludedNorms
    ? options.filter((opt) => !excludedNorms.has(normalizeText(opt.value)))
    : options;

  if (!qNorm) return available.slice(0, 14);

  const startsWith: ComboboxOption[] = [];
  const includes: ComboboxOption[] = [];

  for (const opt of available) {
    const valNorm = normalizeText(opt.value);
    const lblNorm = normalizeText(opt.label || "");
    const metaNorm = normalizeText(opt.meta || "");
    if (valNorm.startsWith(qNorm) || lblNorm.startsWith(qNorm)) {
      startsWith.push(opt);
    } else if (valNorm.includes(qNorm) || lblNorm.includes(qNorm) || metaNorm.includes(qNorm)) {
      includes.push(opt);
    }
  }

  return [...startsWith, ...includes].slice(0, 12);
}

export function createStrictSingleCombobox(config: {
  input: HTMLInputElement | null;
  options: ComboboxOption[];
  initialValue?: string;
  emptyMessage?: string;
  onChange?: (value: string, isValid: boolean) => void;
}): StrictSingleCombobox | null {
  const { input } = config;
  if (!input || !input.parentNode) return null;

  let options = [...config.options];
  let selectedValue = "";
  let highlightedIndex = -1;
  let currentMatches: ComboboxOption[] = [];

  const { wrapper, control, chevronBtn, clearBtn, dropdown } = buildDropdownDOM(input);

  const statusLine = document.createElement("div");
  statusLine.className = "autocomplete-status";
  wrapper.appendChild(statusLine);

  function updateStatusUI() {
    const hasText = Boolean(input!.value.trim());
    clearBtn.hidden = !hasText && !selectedValue;
    control.classList.toggle("is-valid", Boolean(selectedValue));
    control.classList.toggle("is-invalid", hasText && !selectedValue);

    if (selectedValue) {
      statusLine.className = "autocomplete-status is-valid";
      statusLine.replaceChildren(
        createLucideSpan("check", 13),
        document.createTextNode(` Opción válida seleccionada: ${selectedValue}`),
      );
    } else if (hasText) {
      statusLine.className = "autocomplete-status is-warning";
      statusLine.textContent = "Selecciona una opción válida de la lista desplegable.";
    } else {
      statusLine.className = "autocomplete-status";
      statusLine.textContent = "";
    }
  }

  function hideDropdown() {
    dropdown.hidden = true;
    highlightedIndex = -1;
    input!.setAttribute("aria-expanded", "false");
    chevronBtn.style.transform = "translateY(-50%)";
  }

  function commitSelection(opt: ComboboxOption) {
    selectedValue = opt.value;
    input!.value = opt.value;
    hideDropdown();
    updateStatusUI();
    config.onChange?.(selectedValue, true);
  }

  function renderDropdown(forceShowAll = false) {
    const query = forceShowAll ? "" : input!.value;
    currentMatches = filterOptions(options, query);
    highlightedIndex = currentMatches.length > 0 ? 0 : -1;
    dropdown.replaceChildren();

    if (currentMatches.length === 0) {
      const emptyEl = document.createElement("div");
      emptyEl.className = "autocomplete-empty";
      emptyEl.textContent =
        config.emptyMessage || "No existen coincidencias válidas. Ajusta tu búsqueda.";
      dropdown.appendChild(emptyEl);
    } else {
      currentMatches.forEach((opt, idx) => {
        const itemBtn = document.createElement("button");
        itemBtn.type = "button";
        itemBtn.className = "autocomplete-option";
        if (idx === highlightedIndex) itemBtn.classList.add("highlighted");
        if (selectedValue && normalizeText(selectedValue) === normalizeText(opt.value)) {
          itemBtn.classList.add("is-selected");
        }
        itemBtn.setAttribute("role", "option");

        const mainSpan = document.createElement("span");
        mainSpan.className = "autocomplete-option-main";
        if (selectedValue && normalizeText(selectedValue) === normalizeText(opt.value)) {
          mainSpan.appendChild(createLucideSpan("check", 14));
        }
        mainSpan.appendChild(document.createTextNode(opt.label || opt.value));
        itemBtn.appendChild(mainSpan);

        if (opt.meta) {
          const metaSpan = document.createElement("span");
          metaSpan.className = "autocomplete-option-meta";
          metaSpan.textContent = opt.meta;
          itemBtn.appendChild(metaSpan);
        }

        itemBtn.addEventListener("mousedown", (e) => {
          e.preventDefault();
          commitSelection(opt);
        });

        dropdown.appendChild(itemBtn);
      });
    }

    dropdown.hidden = false;
    input!.setAttribute("aria-expanded", "true");
    chevronBtn.style.transform = "translateY(-50%) rotate(180deg)";
  }

  function highlightItem(newIndex: number) {
    if (currentMatches.length === 0) return;
    highlightedIndex = (newIndex + currentMatches.length) % currentMatches.length;
    Array.from(dropdown.querySelectorAll(".autocomplete-option")).forEach((el, idx) => {
      el.classList.toggle("highlighted", idx === highlightedIndex);
      if (idx === highlightedIndex) {
        (el as HTMLElement).scrollIntoView({ block: "nearest" });
      }
    });
  }

  input.addEventListener("input", () => {
    selectedValue = "";
    updateStatusUI();
    renderDropdown(false);
    config.onChange?.("", false);
  });

  input.addEventListener("focus", () => {
    renderDropdown(Boolean(selectedValue));
  });

  chevronBtn.addEventListener("mousedown", (e) => {
    e.preventDefault();
    if (!dropdown.hidden) {
      hideDropdown();
    } else {
      input.focus();
      renderDropdown(true);
    }
  });

  clearBtn.addEventListener("mousedown", (e) => {
    e.preventDefault();
    selectedValue = "";
    input.value = "";
    updateStatusUI();
    config.onChange?.("", false);
    input.focus();
    renderDropdown(true);
  });

  input.addEventListener("keydown", (e) => {
    if (dropdown.hidden && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
      e.preventDefault();
      renderDropdown(Boolean(selectedValue));
      return;
    }

    if (dropdown.hidden) return;

    if (e.key === "ArrowDown") {
      e.preventDefault();
      highlightItem(highlightedIndex + 1);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      highlightItem(highlightedIndex - 1);
    } else if (e.key === "Enter") {
      if (highlightedIndex >= 0 && currentMatches[highlightedIndex]) {
        e.preventDefault();
        commitSelection(currentMatches[highlightedIndex]);
      }
    } else if (e.key === "Escape") {
      hideDropdown();
    }
  });

  input.addEventListener("blur", () => {
    window.setTimeout(() => {
      if (!selectedValue && input.value.trim()) {
        const exact = findExactMatch(options, input.value);
        if (exact) {
          commitSelection(exact);
          return;
        }
      }
      hideDropdown();
      updateStatusUI();
    }, 150);
  });

  const api: StrictSingleCombobox = {
    getValue: () => selectedValue,
    setValue: (val: string) => {
      const exact = findExactMatch(options, val);
      if (exact) {
        selectedValue = exact.value;
        input.value = exact.value;
      } else {
        selectedValue = "";
        input.value = "";
      }
      updateStatusUI();
      config.onChange?.(selectedValue, Boolean(selectedValue));
    },
    isValid: () => Boolean(selectedValue),
    updateOptions: (newOpts: ComboboxOption[]) => {
      options = [...newOpts];
      if (selectedValue) {
        const match = findExactMatch(options, selectedValue);
        if (match) selectedValue = match.value;
      }
      updateStatusUI();
    },
    focus: () => input.focus(),
  };

  if (config.initialValue) {
    api.setValue(config.initialValue);
  } else {
    updateStatusUI();
  }

  return api;
}

export function createStrictMultiCombobox(config: {
  input: HTMLInputElement | null;
  addButton?: HTMLButtonElement | null;
  tagsContainer: HTMLElement | null;
  options: ComboboxOption[];
  initialValues?: string[];
  maxItems: number;
  emptyMessage?: string;
  onError?: (msg: string) => void;
  onChange?: (values: string[]) => void;
}): StrictMultiCombobox | null {
  const { input, tagsContainer } = config;
  if (!input || !input.parentNode || !tagsContainer) return null;

  let options = [...config.options];
  let selectedItems: string[] = [];
  let highlightedIndex = -1;
  let currentMatches: ComboboxOption[] = [];

  const { chevronBtn, clearBtn, dropdown } = buildDropdownDOM(input);

  function hideDropdown() {
    dropdown.hidden = true;
    highlightedIndex = -1;
    input!.setAttribute("aria-expanded", "false");
    chevronBtn.style.transform = "translateY(-50%)";
  }

  function renderTags() {
    tagsContainer!.replaceChildren();
    selectedItems.forEach((item, index) => {
      const tag = document.createElement("span");
      tag.className = "tag";

      const text = document.createElement("span");
      text.textContent = item;

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.textContent = "×";
      removeBtn.setAttribute("aria-label", `Eliminar ${item}`);
      removeBtn.addEventListener("click", () => {
        selectedItems.splice(index, 1);
        renderTags();
        config.onError?.("");
        config.onChange?.([...selectedItems]);
      });

      tag.append(text, removeBtn);
      tagsContainer!.appendChild(tag);
    });
  }

  function addSelection(opt: ComboboxOption) {
    const norm = normalizeText(opt.value);
    if (selectedItems.some((item) => normalizeText(item) === norm)) {
      config.onError?.("Esa opción ya está seleccionada.");
      return;
    }
    if (selectedItems.length >= config.maxItems) {
      config.onError?.(`Solo puedes seleccionar hasta ${config.maxItems} opciones.`);
      hideDropdown();
      return;
    }

    selectedItems.push(opt.value);
    selectedItems.sort((a, b) => normalizeText(a).localeCompare(normalizeText(b)));
    input!.value = "";
    clearBtn.hidden = true;
    renderTags();
    config.onError?.("");
    config.onChange?.([...selectedItems]);
    renderDropdown(false);
  }

  function renderDropdown(forceShowAll = false) {
    const excluded = new Set(selectedItems.map((i) => normalizeText(i)));
    const query = forceShowAll ? "" : input!.value;
    currentMatches = filterOptions(options, query, excluded);
    highlightedIndex = currentMatches.length > 0 ? 0 : -1;
    dropdown.replaceChildren();

    if (currentMatches.length === 0) {
      const emptyEl = document.createElement("div");
      emptyEl.className = "autocomplete-empty";
      emptyEl.textContent =
        config.emptyMessage || "No existen coincidencias disponibles para añadir.";
      dropdown.appendChild(emptyEl);
    } else {
      currentMatches.forEach((opt, idx) => {
        const itemBtn = document.createElement("button");
        itemBtn.type = "button";
        itemBtn.className = "autocomplete-option";
        if (idx === highlightedIndex) itemBtn.classList.add("highlighted");
        itemBtn.setAttribute("role", "option");

        const mainSpan = document.createElement("span");
        mainSpan.className = "autocomplete-option-main";
        mainSpan.textContent = opt.label || opt.value;
        itemBtn.appendChild(mainSpan);

        if (opt.meta) {
          const metaSpan = document.createElement("span");
          metaSpan.className = "autocomplete-option-meta";
          metaSpan.textContent = opt.meta;
          itemBtn.appendChild(metaSpan);
        }

        itemBtn.addEventListener("mousedown", (e) => {
          e.preventDefault();
          addSelection(opt);
        });

        dropdown.appendChild(itemBtn);
      });
    }

    dropdown.hidden = false;
    input!.setAttribute("aria-expanded", "true");
    chevronBtn.style.transform = "translateY(-50%) rotate(180deg)";
  }

  function highlightItem(newIndex: number) {
    if (currentMatches.length === 0) return;
    highlightedIndex = (newIndex + currentMatches.length) % currentMatches.length;
    Array.from(dropdown.querySelectorAll(".autocomplete-option")).forEach((el, idx) => {
      el.classList.toggle("highlighted", idx === highlightedIndex);
      if (idx === highlightedIndex) {
        (el as HTMLElement).scrollIntoView({ block: "nearest" });
      }
    });
  }

  function tryCommitFromButtonOrEnter() {
    const exact = findExactMatch(options, input!.value);
    if (exact) {
      addSelection(exact);
      return;
    }
    if (!dropdown.hidden && highlightedIndex >= 0 && currentMatches[highlightedIndex]) {
      addSelection(currentMatches[highlightedIndex]);
      return;
    }
    config.onError?.("Selecciona una opción válida de la lista desplegable.");
    input!.focus();
    renderDropdown(false);
  }

  input.addEventListener("input", () => {
    clearBtn.hidden = !input.value.trim();
    renderDropdown(false);
  });

  input.addEventListener("focus", () => {
    renderDropdown(false);
  });

  chevronBtn.addEventListener("mousedown", (e) => {
    e.preventDefault();
    if (!dropdown.hidden) {
      hideDropdown();
    } else {
      input.focus();
      renderDropdown(true);
    }
  });

  clearBtn.addEventListener("mousedown", (e) => {
    e.preventDefault();
    input.value = "";
    clearBtn.hidden = true;
    input.focus();
    renderDropdown(true);
  });

  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      if (dropdown.hidden) renderDropdown(false);
      else highlightItem(highlightedIndex + 1);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      if (dropdown.hidden) renderDropdown(false);
      else highlightItem(highlightedIndex - 1);
    } else if (e.key === "Enter") {
      e.preventDefault();
      tryCommitFromButtonOrEnter();
    } else if (e.key === "Escape") {
      hideDropdown();
    }
  });

  input.addEventListener("blur", () => {
    window.setTimeout(hideDropdown, 150);
  });

  config.addButton?.addEventListener("click", () => {
    tryCommitFromButtonOrEnter();
  });

  const api: StrictMultiCombobox = {
    getValues: () => [...selectedItems],
    setValues: (vals: string[]) => {
      const seen = new Set<string>();
      const valid: string[] = [];
      for (const v of vals || []) {
        const match = findExactMatch(options, v);
        if (match) {
          const n = normalizeText(match.value);
          if (!seen.has(n)) {
            seen.add(n);
            valid.push(match.value);
          }
        }
      }
      valid.sort((a, b) => normalizeText(a).localeCompare(normalizeText(b)));
      selectedItems = valid.slice(0, config.maxItems);
      renderTags();
      config.onChange?.([...selectedItems]);
    },
    updateOptions: (newOpts: ComboboxOption[]) => {
      options = [...newOpts];
    },
    clear: () => {
      selectedItems = [];
      input.value = "";
      clearBtn.hidden = true;
      renderTags();
      config.onChange?.([]);
    },
  };

  if (config.initialValues) {
    api.setValues(config.initialValues);
  }

  return api;
}
