// profile/cards/focus.mjs
import { svgDocument, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 1280, HEIGHT = 252;
const MARGIN = 30, GAP = 14, TILE_Y = 62, TILE_H = 130;

export async function buildFocusCard({ colors, config }) {
  const items = config.focus;
  const tileW = (WIDTH - MARGIN * 2 - GAP * (items.length - 1)) / items.length;
  const fontFace = await embedFontFace(items.map(item =>
    `${item.label} ${item.title} ${item.description}`
  ).join(" ") + " Build Learn Ship");

  const tiles = items.map((item, index) => {
    const x = MARGIN + index * (tileW + GAP);
    return `
      <g>
        <rect x="${x}" y="${TILE_Y}" width="${tileW}" height="${TILE_H}" rx="12" fill="${colors.card}" stroke="${colors.border}" stroke-width="1.2"/>
        <rect x="${x + 16}" y="${TILE_Y + 18}" width="8" height="8" rx="2" fill="${colors.squares[3]}"/>
        <text x="${x + 32}" y="${TILE_Y + 27}" font-size="11" font-weight="700" letter-spacing="1" fill="${colors.textSecondary}">${esc(item.label)}</text>
        <text x="${x + 16}" y="${TILE_Y + 65}" font-size="21" font-weight="700" fill="${colors.text}">${esc(item.title)}</text>
        <text x="${x + 16}" y="${TILE_Y + 91}" font-size="12" fill="${colors.textSecondary}">${esc(item.description)}</text>
        <rect x="${x + 16}" y="${TILE_Y + 108}" width="26" height="4" rx="2" fill="${colors.squares[index + 1] || colors.squares[4]}"/>
      </g>
    `;
  }).join("");

  const stickers = ["BUILD", "LEARN", "SHIP"].map((label, index) => {
    const x = WIDTH - 30 - (3 - index) * 92;
    return `
      <g>
        <rect x="${x}" y="218" width="78" height="22" rx="11" fill="${colors.border}"/>
        <text x="${x + 39}" y="233" text-anchor="middle" font-size="10" font-weight="700" letter-spacing="0.5" fill="${colors.textSecondary}">${label}</text>
      </g>
    `;
  }).join("");

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <text x="30" y="38" font-size="19" font-weight="700" fill="${colors.text}">Now</text>
    <text x="${WIDTH - 30}" y="38" text-anchor="end" font-size="12" fill="${colors.textSecondary}">A few things in motion</text>
    ${tiles}
    ${stickers}
  `;

  return svgDocument({ width: WIDTH, height: HEIGHT, fontFace, content, title: "Now — current focus" });
}
