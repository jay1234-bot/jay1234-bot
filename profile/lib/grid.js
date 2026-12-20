// profile/lib/grid.js
// Shared helpers for building "everything is squares" SVG cards.

/** Escape text for safe inclusion inside SVG <text> nodes. */
export function esc(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/** A tiny deterministic hash -> used for short commit-style hashes and PRNG seeding. */
export function hashString(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0);
}

export function shortHash(str, len = 7) {
  const h = hashString(str).toString(16).padStart(8, "0");
  return h.slice(0, len);
}

/** Deterministic pseudo-random generator (mulberry32), seeded from a string or number. */
export function makeRng(seed) {
  let a = typeof seed === "string" ? hashString(seed) : (seed >>> 0);
  return function rng() {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Draws a single rounded square "pixel" used throughout every card.
 * Returns an SVG <rect> string. Optionally wraps in an animated opacity/scale pop-in.
 */
export function square({ x, y, size, fill, radius = 2, delay = 0, animate = true, dur = "0.5s", holdClass = "" }) {
  const r = radius;
  if (!animate) {
    return `<rect x="${x}" y="${y}" width="${size}" height="${size}" rx="${r}" ry="${r}" fill="${fill}" class="${holdClass}"/>`;
  }
  return `<rect x="${x}" y="${y}" width="${size}" height="${size}" rx="${r}" ry="${r}" fill="${fill}" class="sq-pop ${holdClass}" style="animation-delay:${delay.toFixed(3)}s"/>`;
}

/**
 * Standard CSS for the square pop-in animation, the card build/hold/clear loop,
 * and prefers-reduced-motion handling. `loopSeconds` is the full loop duration
 * (build + hold + clear) each card uses; `buildSeconds` is how long the build
 * animation portion should run (squares popping in) before the long hold.
 */
export function loopStyles({ loopSeconds = 12, buildSeconds = 3 }) {
  const holdSeconds = Math.max(loopSeconds - buildSeconds - 1.2, 1);
  return `
    @keyframes sqPop {
      0% { opacity: 0; transform: scale(0.2); }
      60% { opacity: 1; transform: scale(1.08); }
      100% { opacity: 1; transform: scale(1); }
    }
    .sq-pop {
      opacity: 0;
      transform-box: fill-box;
      transform-origin: center;
      animation: sqPop 0.5s cubic-bezier(.2,.8,.3,1.2) forwards;
      animation-iteration-count: 1;
    }
    .card-loop { animation: cardCycle ${loopSeconds}s ease-in-out infinite; }
    @keyframes cardCycle {
      0% { opacity: 1; }
      ${(((buildSeconds + holdSeconds) / loopSeconds) * 100).toFixed(2)}% { opacity: 1; }
      ${(((buildSeconds + holdSeconds) / loopSeconds) * 100 + 4).toFixed(2)}% { opacity: 0; }
      ${(100 - 2).toFixed(2)}% { opacity: 0; }
      100% { opacity: 1; }
    }
    @media (prefers-reduced-motion: reduce) {
      .sq-pop { animation: none !important; opacity: 1 !important; transform: none !important; }
      .card-loop { animation: none !important; opacity: 1 !important; }
      * { animation-duration: 0.001s !important; animation-delay: 0s !important; }
    }
  `;
}

/** Wraps inner SVG content in a full <svg> document with embedded font + styles. */
export function svgDocument({ width, height, styles, fontFace, defs = "", content, title }) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${esc(title || "")}">
  <title>${esc(title || "")}</title>
  <defs>
    <style>
      ${fontFace || ""}
      text { font-family: 'JBMono', 'Courier New', monospace; }
      ${styles}
    </style>
    ${defs}
  </defs>
  ${content}
</svg>`;
  return svg.replace(/[ \t]+$/gm, "");
}

/** Linear interpolation between two hex colors (used for sweep / fade effects). */
export function lerpColor(hexA, hexB, t) {
  const a = hexToRgb(hexA), b = hexToRgb(hexB);
  const r = Math.round(a.r + (b.r - a.r) * t);
  const g = Math.round(a.g + (b.g - a.g) * t);
  const bl = Math.round(a.b + (b.b - a.b) * t);
  return `rgb(${r},${g},${bl})`;
}
function hexToRgb(hex) {
  const h = hex.replace("#", "");
  const n = parseInt(h.length === 3 ? h.split("").map(c => c + c).join("") : h, 16);
  return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
}

/** Pick a square shade (0..4, light..full) from a 0..1 intensity value. */
export function shadeFor(intensity, palette) {
  const idx = Math.max(0, Math.min(palette.length - 1, Math.round(intensity * (palette.length - 1))));
  return palette[idx];
}

/** Interpolates `n` evenly-spaced shades across a palette (for finer gradients like the face grid). */
export function interpolateShades(palette, n) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const t = (i / (n - 1)) * (palette.length - 1);
    const lo = Math.floor(t), hi = Math.min(palette.length - 1, lo + 1);
    out.push(lerpColor(palette[lo], palette[hi], t - lo));
  }
  return out;
}
