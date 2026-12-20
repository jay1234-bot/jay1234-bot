// profile/cards/header.mjs
import { svgDocument, square, loopStyles, esc, makeRng, interpolateShades } from "../../lib/grid.js";
import { wordToCells } from "../../lib/pixelfont.js";
import { embedFontFace } from "../../lib/font.js";
import { buildFaceGrid, FACE_GRID_SIZE } from "../../lib/facegrid.js";

const WIDTH = 1280, HEIGHT = 420;

export async function buildHeaderCard({ theme, colors, config, photoPath }) {
  const text = `${config.name} ${config.github.username} ${config.role} ${config.location}`;
  const fontFace = await embedFontFace(text);
  const { grid: faceGrid, isPlaceholder } = await buildFaceGrid(photoPath);

  // ---- Left: face grid ----
  const faceAreaX = 50, faceAreaY = 14, faceAreaSize = 380;
  const faceCellStep = faceAreaSize / FACE_GRID_SIZE;
  const faceCellSize = faceCellStep - 1.2;
  // 7 interpolated shades of the accent, flipped between themes so it keeps reading as a face.
  const shades = interpolateShades(colors.squares, 7);
  const shadesForTheme = theme === "dark" ? [...shades].reverse() : shades;

  let faceSquares = "";
  let faceDelayIdx = 0;
  for (let row = 0; row < FACE_GRID_SIZE; row++) {
    for (let col = 0; col < FACE_GRID_SIZE; col++) {
      const v = faceGrid[row][col];
      if (v === null) continue;
      const shadeIdx = Math.max(0, Math.min(6, Math.round(v * 6)));
      const fill = shadesForTheme[shadeIdx];
      const x = faceAreaX + col * faceCellStep;
      const y = faceAreaY + row * faceCellStep;
      // Diagonal build order so the face resolves like a soft reveal, not a scanline.
      const delay = ((row + col) / (FACE_GRID_SIZE * 2)) * 2.4;
      faceSquares += square({ x, y, size: faceCellSize, fill, radius: 1.4, delay, animate: true });
      faceDelayIdx++;
    }
  }

  // ---- Right: pixel-font name ----
  const rightX = 480, rightTopY = 34;
  const cellSize = 14, cellGap = 3, cellStep = cellSize + cellGap;
  const { cells, totalCols } = wordToCells(config.name, 1);
  const nameRows = 7;
  const nameW = totalCols * cellStep - cellGap;
  const nameH = nameRows * cellStep - cellGap;
  const nameX = rightX, nameY = rightTopY + 36;

  // Background "contribution graph" noise texture behind the name, static + subtle.
  const rng = makeRng(config.github.username + "-header-noise");
  const noiseCols = Math.floor((WIDTH - rightX - 40) / 12);
  const noiseRows = Math.floor((nameH + 50) / 12);
  let noiseSquares = "";
  for (let r = 0; r < noiseRows; r++) {
    for (let c = 0; c < noiseCols; c++) {
      if (rng() > 0.32) continue;
      const shade = colors.squares[Math.floor(rng() * 3)];
      noiseSquares += `<rect x="${nameX - 10 + c * 12}" y="${nameY - 20 + r * 12}" width="9" height="9" rx="1.5" fill="${shade}" opacity="0.22"/>`;
    }
  }

  let nameSquares = "";
  for (const cell of cells) {
    if (!cell.on) continue;
    const x = nameX + cell.col * cellStep;
    const y = nameY + cell.row * cellStep;
    const delay = 1.0 + (cell.col / totalCols) * 1.6 + (cell.row * 0.02);
    nameSquares += square({ x, y, size: cellSize, fill: colors.squares[4], radius: 2.5, delay, animate: true });
  }

  // Soft light sweep across the name's bounding box.
  const sweepId = "hdrSweep";
  const sweepDefs = `
    <linearGradient id="${sweepId}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="${colors.squares[4]}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="${colors.squares[4]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="hdrClip"><rect x="${nameX}" y="${nameY}" width="${nameW}" height="${nameH}" rx="4"/></clipPath>
  `;
  const sweepRect = `
    <g clip-path="url(#hdrClip)">
      <rect x="${nameX - nameW}" y="${nameY}" width="${nameW}" height="${nameH}" fill="url(#${sweepId})" class="hdr-sweep"/>
    </g>
  `;

  const handle = `@${config.github.username}`;
  const placeholderNote = isPlaceholder
    ? `<text x="${faceAreaX}" y="${faceAreaY + faceAreaSize + 16}" font-size="11" fill="${colors.textSecondary}">Sample photo — drop a real one in profile/assets/photo.jpg</text>`
    : "";

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <g>${faceSquares}</g>
      <g>${noiseSquares}</g>
      <g>${nameSquares}</g>
      ${sweepRect}
      <text x="${rightX}" y="${rightTopY}" font-size="14" letter-spacing="1" fill="${colors.textSecondary}">${esc(handle)}</text>
      <text x="${rightX}" y="${nameY + nameH + 46}" font-size="22" font-weight="700" fill="${colors.text}">${esc(config.role)}</text>
      <text x="${rightX}" y="${nameY + nameH + 76}" font-size="16" fill="${colors.textSecondary}">${esc(config.location)}</text>
    </g>
    ${placeholderNote}
  `;

  const styles = `
    ${loopStyles({ loopSeconds: 13, buildSeconds: 3.2 })}
    @keyframes hdrSweepMove { 0% { transform: translateX(0); } 100% { transform: translateX(${nameW * 2}px); } }
    .hdr-sweep { animation: hdrSweepMove 2.6s ease-in-out 1.2s infinite; }
    @media (prefers-reduced-motion: reduce) { .hdr-sweep { animation: none; opacity: 0; } }
  `;

  return svgDocument({
    width: WIDTH, height: HEIGHT, styles, fontFace, content,
    title: `${config.name} — ${config.role}`,
  });
}

export const HEADER_DIMS = { width: WIDTH, height: HEIGHT };
