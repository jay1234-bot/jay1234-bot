// profile/lib/facegrid.js
// Produces a 40x40 grid of intensity values (0..1, or null for "background/empty")
// either from a real photo (via sharp: resize -> grayscale -> center-crop to square)
// or, if none is supplied, a deterministic procedural placeholder face silhouette.
import sharp from "sharp";
import { existsSync } from "node:fs";
import { makeRng } from "./grid.js";

const GRID = 40;

export async function buildFaceGrid(photoPath) {
  if (photoPath && existsSync(photoPath)) {
    return fromPhoto(photoPath);
  }
  return { grid: proceduralPlaceholder(), isPlaceholder: true };
}

async function fromPhoto(photoPath) {
  // Resize to a square GRIDxGRID, grayscale, raw pixel buffer.
  const { data, info } = await sharp(photoPath)
    .resize(GRID, GRID, { fit: "cover", position: "attention" })
    .grayscale()
    .raw()
    .toBuffer({ resolveWithObject: true });

  const grid = [];
  for (let row = 0; row < GRID; row++) {
    const r = [];
    for (let col = 0; col < GRID; col++) {
      const idx = (row * GRID + col) * info.channels;
      const luma = data[idx] / 255; // 0 (black) .. 1 (white)
      // Treat near-white, low-variance corners as "background" -> empty square.
      r.push(luma > 0.92 ? null : 1 - luma); // invert: dark pixel -> high intensity
    }
    grid.push(r);
  }
  return grid;
}

/** A generic oval face silhouette with eye/mouth shading, fully deterministic. */
function proceduralPlaceholder() {
  const rng = makeRng("placeholder-face-v1");
  const grid = [];
  const cx = GRID / 2, cy = GRID / 2 + 1;
  const rx = GRID * 0.36, ry = GRID * 0.44;
  for (let row = 0; row < GRID; row++) {
    const r = [];
    for (let col = 0; col < GRID; col++) {
      const dx = (col - cx) / rx, dy = (row - cy) / ry;
      const d = dx * dx + dy * dy;
      if (d > 1) {
        r.push(null); // background
        continue;
      }
      // Base shading: slightly darker toward the edges (jaw/hairline), lighter center.
      let intensity = 0.25 + 0.35 * d;
      // Eyes
      const eyeY = -0.08, eyeDX = 0.33, eyeRY = 0.09, eyeRX = 0.11;
      for (const sx of [-1, 1]) {
        const ex = (col - cx) / rx - sx * eyeDX;
        const ey = (row - cy) / ry - eyeY;
        if ((ex * ex) / (eyeRX * eyeRX) + (ey * ey) / (eyeRY * eyeRY) < 1) intensity = 0.85;
      }
      // Mouth
      const mx = (col - cx) / rx, my = (row - cy) / ry - 0.42;
      if (Math.abs(mx) < 0.28 && Math.abs(my) < 0.05) intensity = 0.7;
      // Light grain so it doesn't look flat
      intensity += (rng() - 0.5) * 0.06;
      r.push(Math.max(0, Math.min(1, intensity)));
    }
    grid.push(r);
  }
  return grid;
}

export const FACE_GRID_SIZE = GRID;
