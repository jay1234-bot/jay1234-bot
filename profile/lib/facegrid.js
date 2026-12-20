// profile/lib/facegrid.js
// Produces a 40x40 grid of intensity values (0..1, or null for "background/empty")
// either from a real photo (cropped to a face-focused square, then grayscaled)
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
  const image = sharp(photoPath);
  const { width, height } = await image.metadata();
  // Favor a close, slightly top-biased crop so the face fills the pixel grid.
  const cropSize = Math.round(Math.min(width, height) * 0.44);
  const cropLeft = Math.round((width - cropSize) / 2);
  const cropTop = Math.round((height - cropSize) * 0.2);
  const { data, info } = await image
    .extract({ left: cropLeft, top: cropTop, width: cropSize, height: cropSize })
    .resize(GRID, GRID)
    .grayscale()
    .raw()
    .toBuffer({ resolveWithObject: true });

  const grid = [];
  for (let row = 0; row < GRID; row++) {
    const r = [];
    for (let col = 0; col < GRID; col++) {
      const idx = (row * GRID + col) * info.channels;
      const luma = data[idx] / 255; // 0 (black) .. 1 (white)
      // Drop near-black background and blown-out highlights for a cleaner portrait.
      r.push(luma < 0.08 || luma > 0.92 ? null : 1 - luma);
    }
    grid.push(r);
  }
  return { grid, isPlaceholder: false };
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
