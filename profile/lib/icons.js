// profile/lib/icons.js
// Looks up a brand's path data from simple-icons. If a logo isn't in simple-icons,
// falls back to drawing a plain line icon (a simple rounded square + glyph).
import * as si from "simple-icons";

// Maps our internal keys (used in config.json's "stack" and "links" arrays) to
// simple-icons slugs (camelCase export names, e.g. "nodedotjs" -> "siNodedotjs").
const SLUG_MAP = {
  nodejs: "nodedotjs",
  react: "react",
  tailwindcss: "tailwindcss",
  flutter: "flutter",
  nextdotjs: "nextdotjs",
  python: "python",
  git: "git",
  github: "github",
  firebase: "firebase",
  mongodb: "mongodb",
  postgresql: "postgresql",
  kotlin: "kotlin",
  javascript: "javascript",
  typescript: "typescript",
  html5: "html5",
  css3: "css",
  instagram: "instagram",
  // simple-icons has removed LinkedIn (trademark takedown); falls back to a drawn line icon.
  linkedin: "__none__",
  gmail: "gmail",
};

const LABELS = {
  nodejs: "Node.js",
  react: "React",
  tailwindcss: "Tailwind CSS",
  flutter: "Flutter",
  nextdotjs: "Next.js",
  python: "Python",
  git: "Git",
  github: "GitHub",
  firebase: "Firebase",
  mongodb: "MongoDB",
  postgresql: "PostgreSQL",
  kotlin: "Kotlin",
  javascript: "JavaScript",
  typescript: "TypeScript",
  html5: "HTML5",
  css3: "CSS3",
  instagram: "Instagram",
  linkedin: "LinkedIn",
  gmail: "Gmail",
};

function exportNameFor(slug) {
  return "si" + slug[0].toUpperCase() + slug.slice(1);
}

/**
 * Returns { label, path, viewBox, found } for a stack/link key.
 * `path` is raw SVG path data (fill applied by the caller so it matches card theme),
 * drawn inside a 24x24 viewBox either way (simple-icons' native box, or our fallback's).
 */
export function getIcon(key) {
  const slug = SLUG_MAP[key] || key;
  if (slug !== "__none__") {
    const exportName = exportNameFor(slug);
    const icon = si[exportName];
    if (icon && icon.path) {
      return {
        label: LABELS[key] || icon.title,
        path: icon.path,
        viewBox: "0 0 24 24",
        color: `#${icon.hex}`,
        found: true,
        stroke: false,
      };
    }
  }
  return {
    label: LABELS[key] || key,
    path: fallbackLinePath(),
    viewBox: "0 0 24 24",
    color: null,
    found: false,
    stroke: true,
  };
}

/**
 * A generic monoline fallback icon for a brand simple-icons doesn't have (e.g. LinkedIn):
 * a simple rounded chip with a small grid notch, stroked rather than filled so it reads
 * as "icon", not "logo". render.mjs overlays the label's first letter as a <text> monogram.
 */
function fallbackLinePath() {
  return "M4 4h16v16H4z M4 10h16 M10 10v10";
}
