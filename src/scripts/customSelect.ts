import { createLucideSpan } from "./icons";

const ENHANCED_ATTR = "data-custom-select-ready";
const nativeValueDesc =
  typeof HTMLSelectElement !== "undefined"
    ? Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value")
    : undefined;

let openWrapper: HTMLElement | null = null;
let globalListenersAttached = false;

function closeAllMenus(except?: HTMLElement | null) {
  document.querySelectorAll<HTMLElement>(".custom-select-wrapper.is-open").forEach((wrapper) => {
    if (wrapper === except) return;
    wrapper.classList.remove("is-open");
    const trigger = wrapper.querySelector<HTMLButtonElement>(".custom-select-trigger");
    const menu = wrapper.querySelector<HTMLElement>(".custom-select-menu");
    if (trigger) trigger.setAttribute("aria-expanded", "false");
    if (menu) menu.hidden = true;
  });
  if (!except) openWrapper = null;
}

function attachGlobalListeners() {
  if (globalListenersAttached) return;
  globalListenersAttached = true;

  document.addEventListener("click", (event) => {
    const target = event.target as Node | null;
    if (openWrapper && target && !openWrapper.contains(target)) {
      closeAllMenus();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && openWrapper) {
      const trigger = openWrapper.querySelector<HTMLButtonElement>(".custom-select-trigger");
      closeAllMenus();
      trigger?.focus();
    }
  });
}

export function enhanceSelect(select: HTMLSelectElement) {
  if (select.getAttribute(ENHANCED_ATTR) === "true" || select.multiple) return;
  select.setAttribute(ENHANCED_ATTR, "true");
  attachGlobalListeners();

  const wrapper = document.createElement("div");
  wrapper.className = "custom-select-wrapper";

  const trigger = document.createElement("button");
  trigger.type = "button";
  trigger.className = "custom-select-trigger";
  trigger.setAttribute("aria-haspopup", "listbox");
  trigger.setAttribute("aria-expanded", "false");

  const labelEl = select.id
    ? document.querySelector<HTMLLabelElement>(`label[for="${CSS.escape(select.id)}"]`)
    : null;
  if (labelEl) {
    if (!labelEl.id) labelEl.id = `${select.id}-label`;
    trigger.setAttribute("aria-labelledby", labelEl.id);
  } else if (select.getAttribute("aria-label")) {
    trigger.setAttribute("aria-label", select.getAttribute("aria-label") || "");
  }

  const valueSpan = document.createElement("span");
  valueSpan.className = "custom-select-value";

  const chevronSpan = document.createElement("span");
  chevronSpan.className = "custom-select-chevron";
  chevronSpan.appendChild(createLucideSpan("chevron-down", 16));

  trigger.append(valueSpan, chevronSpan);

  const menu = document.createElement("div");
  menu.className = "custom-select-menu";
  menu.setAttribute("role", "listbox");
  menu.hidden = true;

  select.parentNode?.insertBefore(wrapper, select);
  wrapper.append(select, trigger, menu);
  select.classList.add("custom-select-native-hidden");
  select.tabIndex = -1;
  select.setAttribute("aria-hidden", "true");

  let highlightedIndex = -1;

  function renderOptions() {
    menu.replaceChildren();
    const options = Array.from(select.options);
    const selectedOpt = options[select.selectedIndex] || options[0];

    if (selectedOpt) {
      valueSpan.textContent = selectedOpt.textContent || "";
      valueSpan.classList.toggle("is-placeholder", selectedOpt.value === "");
    } else {
      valueSpan.textContent = "Seleccionar...";
      valueSpan.classList.add("is-placeholder");
    }

    options.forEach((opt, index) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "custom-select-option";
      btn.setAttribute("role", "option");
      btn.dataset.value = opt.value;
      btn.dataset.index = String(index);
      btn.disabled = opt.disabled;

      const isSelected = index === select.selectedIndex;
      btn.classList.toggle("is-selected", isSelected);
      btn.setAttribute("aria-selected", String(isSelected));

      const textSpan = document.createElement("span");
      textSpan.textContent = opt.textContent || "";
      btn.appendChild(textSpan);

      if (isSelected) {
        const checkWrap = document.createElement("span");
        checkWrap.className = "custom-select-check";
        checkWrap.appendChild(createLucideSpan("check", 15));
        btn.appendChild(checkWrap);
      }

      btn.addEventListener("click", () => {
        if (opt.disabled) return;
        selectOption(index);
        closeMenu();
        trigger.focus();
      });

      menu.appendChild(btn);
    });
  }

  function updateHighlight(nextIndex: number) {
    const items = Array.from(menu.querySelectorAll<HTMLButtonElement>(".custom-select-option"));
    if (!items.length) return;
    highlightedIndex = Math.max(0, Math.min(nextIndex, items.length - 1));
    items.forEach((item, idx) => {
      item.classList.toggle("is-highlighted", idx === highlightedIndex);
    });
    items[highlightedIndex]?.scrollIntoView({ block: "nearest" });
  }

  function openMenu() {
    closeAllMenus(wrapper);
    renderOptions();
    wrapper.classList.add("is-open");
    trigger.setAttribute("aria-expanded", "true");
    menu.hidden = false;
    openWrapper = wrapper;
    updateHighlight(Math.max(select.selectedIndex, 0));
  }

  function closeMenu() {
    wrapper.classList.remove("is-open");
    trigger.setAttribute("aria-expanded", "false");
    menu.hidden = true;
    if (openWrapper === wrapper) openWrapper = null;
  }

  function selectOption(index: number) {
    if (index < 0 || index >= select.options.length) return;
    const changed = select.selectedIndex !== index;
    select.selectedIndex = index;
    renderOptions();
    if (changed) {
      select.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }

  trigger.addEventListener("click", () => {
    if (select.disabled) return;
    if (wrapper.classList.contains("is-open")) {
      closeMenu();
    } else {
      openMenu();
    }
  });

  trigger.addEventListener("keydown", (event) => {
    const optionsCount = select.options.length;
    if (!optionsCount) return;

    if (event.key === "ArrowDown") {
      event.preventDefault();
      if (!wrapper.classList.contains("is-open")) {
        openMenu();
      } else {
        updateHighlight(highlightedIndex + 1);
      }
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      if (!wrapper.classList.contains("is-open")) {
        openMenu();
      } else {
        updateHighlight(highlightedIndex - 1);
      }
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (!wrapper.classList.contains("is-open")) {
        openMenu();
      } else if (highlightedIndex >= 0) {
        const opt = select.options[highlightedIndex];
        if (opt && !opt.disabled) {
          selectOption(highlightedIndex);
          closeMenu();
        }
      }
    } else if (event.key === "Tab" && wrapper.classList.contains("is-open")) {
      closeMenu();
    }
  });

  select.addEventListener("change", () => {
    renderOptions();
  });

  // Keep in sync when JS sets select.value = "..." programmatically
  if (nativeValueDesc && nativeValueDesc.get && nativeValueDesc.set) {
    Object.defineProperty(select, "value", {
      configurable: true,
      get() {
        return nativeValueDesc.get!.call(this);
      },
      set(val: string) {
        nativeValueDesc.set!.call(this, val);
        renderOptions();
      },
    });
  }

  // Keep in sync when JS dynamically populates <option> children
  const observer = new MutationObserver(() => {
    renderOptions();
  });
  observer.observe(select, { childList: true, subtree: true, attributes: true });

  renderOptions();
}

export function initCustomSelects(root: ParentNode = document) {
  root.querySelectorAll<HTMLSelectElement>("select").forEach(enhanceSelect);
}
