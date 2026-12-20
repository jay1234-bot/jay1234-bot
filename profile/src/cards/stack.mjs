// profile/cards/stack.mjs
import { svgDocument, loopStyles, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";
import { getIcon } from "../../lib/icons.js";

const WIDTH = 1280;
const COLS = 8;
const MARGIN_X = 30, TOP = 70, GAP = 14, TILE_H = 128, BOTTOM = 26;

export async function buildStackCard({ theme, colors, config }) {
  const items = config.stack.slice(0, 16).map(getIcon);
  const rows = Math.ceil(items.length / COLS);
  const height = TOP + rows * TILE_H + (rows - 1) * GAP + BOTTOM;
  const tileW = (WIDTH - MARGIN_X * 2 - (COLS - 1) * GAP) / COLS;

  const fontFace = await embedFontFace("Stack " + items.map(i => i.label).join(" "));

  let tiles = "";
  items.forEach((icon, i) => {
    const col = i % COLS, row = Math.floor(i / COLS);
    const x = MARGIN_X + col * (tileW + GAP);
    const y = TOP + row * (TILE_H + GAP);
    const delay = i * 0.18;
    const iconSize = 40;
    const iconFill = icon.found ? colors.squares[4] : "none";
    const iconStroke = icon.found ? "none" : colors.squares[4];

    tiles += `
      <g class="tile-flip" style="animation-delay:${delay.toFixed(3)}s; transform-origin: ${(x + tileW / 2).toFixed(1)}px ${(y + TILE_H / 2).toFixed(1)}px;">
        <rect x="${x}" y="${y}" width="${tileW}" height="${TILE_H}" rx="10" fill="${colors.card}" stroke="${colors.border}" stroke-width="1.4"/>
        <g transform="translate(${(x + tileW / 2 - iconSize / 2).toFixed(1)}, ${(y + 22).toFixed(1)})">
          <svg width="${iconSize}" height="${iconSize}" viewBox="${icon.viewBox}">
            <path d="${icon.path}" fill="${iconFill}" stroke="${iconStroke}" stroke-width="${icon.found ? 0 : 1.4}" />
            ${!icon.found ? `<text x="12" y="16" font-size="9" text-anchor="middle" fill="${colors.squares[4]}" font-weight="700">${esc(icon.label[0])}</text>` : ""}
          </svg>
        </g>
        <text x="${x + tileW / 2}" y="${y + TILE_H - 16}" font-size="13" text-anchor="middle" fill="${colors.text}">${esc(icon.label)}</text>
      </g>
    `;
  });

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${height}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="30" y="42" font-size="18" font-weight="700" fill="${colors.text}">Stack</text>
      ${tiles}
    </g>
  `;

  const buildDur = items.length * 0.18 + 0.8;
  const styles = `
    ${loopStyles({ loopSeconds: Math.max(12, buildDur + 9), buildSeconds: buildDur })}
    @keyframes tileFlip {
      0% { opacity: 0; transform: scaleY(0) rotateX(60deg); }
      60% { opacity: 1; transform: scaleY(1.06); }
      100% { opacity: 1; transform: scaleY(1) rotateX(0); }
    }
    .tile-flip { opacity: 0; transform-box: fill-box; animation: tileFlip 0.6s cubic-bezier(.2,.7,.3,1.1) forwards; }
    @media (prefers-reduced-motion: reduce) { .tile-flip { animation: none !important; opacity: 1 !important; transform: none !important; } }
  `;

  return svgDocument({ width: WIDTH, height, styles, fontFace, content, title: "Stack" });
}
