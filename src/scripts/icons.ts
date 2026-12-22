import {
  ArrowRight,
  ArrowUpRight,
  Bookmark,
  Briefcase,
  Building2,
  Calendar,
  Camera,
  Check,
  ChevronDown,
  ClipboardList,
  Clock,
  Compass,
  FileText,
  Inbox,
  Lock,
  MapPin,
  MessageSquare,
  Moon,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
  Sun,
  Target,
  Trash2,
  User,
  Wrench,
  X,
  Zap,
  type IconNode,
} from "lucide";

export const LUCIDE_ICONS = {
  "arrow-right": ArrowRight,
  "arrow-up-right": ArrowUpRight,
  bookmark: Bookmark,
  briefcase: Briefcase,
  building: Building2,
  calendar: Calendar,
  camera: Camera,
  check: Check,
  "chevron-down": ChevronDown,
  clipboard: ClipboardList,
  clock: Clock,
  compass: Compass,
  "file-text": FileText,
  inbox: Inbox,
  lock: Lock,
  "map-pin": MapPin,
  "message-square": MessageSquare,
  moon: Moon,
  search: Search,
  send: Send,
  "shield-check": ShieldCheck,
  sparkles: Sparkles,
  sun: Sun,
  target: Target,
  trash: Trash2,
  user: User,
  wrench: Wrench,
  x: X,
  zap: Zap,
} as const satisfies Record<string, IconNode>;

export type LucideIconName = keyof typeof LUCIDE_ICONS;

function escapeAttr(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

export function renderLucideSvg(
  name: LucideIconName,
  size = 18,
  extraClass = "",
): string {
  const nodes = LUCIDE_ICONS[name];
  const children = nodes
    .map(([tag, attrs]) => {
      const attrString = Object.entries(attrs)
        .map(([k, v]) => `${k}="${escapeAttr(String(v))}"`)
        .join(" ");
      return `<${tag} ${attrString}></${tag}>`;
    })
    .join("");

  const cls = extraClass ? `sm-icon ${extraClass}` : "sm-icon";
  return `<span class="${escapeAttr(cls)}" aria-hidden="true" style="font-size:${size}px"><svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${children}</svg></span>`;
}

export function createLucideSpan(
  name: LucideIconName,
  size = 16,
  extraClass = "",
): HTMLSpanElement {
  const wrapper = document.createElement("span");
  wrapper.className = extraClass ? `sm-icon ${extraClass}` : "sm-icon";
  wrapper.setAttribute("aria-hidden", "true");
  wrapper.style.fontSize = `${size}px`;

  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", String(size));
  svg.setAttribute("height", String(size));
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "2");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");

  for (const [tag, attrs] of LUCIDE_ICONS[name]) {
    const el = document.createElementNS(svgNS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    svg.appendChild(el);
  }

  wrapper.appendChild(svg);
  return wrapper;
}
