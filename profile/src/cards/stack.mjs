// profile/cards/stack.mjs
import { svgDocument, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";
import { getIcon } from "../../lib/icons.js";

const WIDTH = 1280, HEIGHT = 334;
const ROW_X = 198, ROW_TOP = 62, ROW_STEP = 88, ROW_H = 70;

function readableIconColor(icon, theme, colors) {
  const color = icon.color || colors.squares[4];
  if (theme !== "dark" || !icon.color) return color;

  const channels = color.slice(1).match(/.{2}/g).map(value => parseInt(value, 16));
  const luminance = channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
  return luminance < 72 ? colors.text : color;
}

export async function buildStackCard({ theme, colors, config }) {
  const groups = config.stackGroups;
  const items = groups.flatMap(group => group.items.map(getIcon));
  const fontFace = await embedFontFace(
    `Toolkit ${items.length} tools ${groups.map(g => `${g.label} ${g.items.map(key => getIcon(key).label).join(" ")}`).join(" ")}`
  );
  const gap = 10;

  const rows = groups.map((group, rowIndex) => {
    const y = ROW_TOP + rowIndex * ROW_STEP;
    const icons = group.items.map(getIcon);
    const tileW = (WIDTH - ROW_X - 26 - (icons.length - 1) * gap) / icons.length;
    const tiles = icons.map((icon, index) => {
      const x = ROW_X + index * (tileW + gap);
      const iconColor = readableIconColor(icon, theme, colors);
      return `
        <g>
          <rect x="${x}" y="${y}" width="${tileW}" height="${ROW_H}" rx="10" fill="${colors.card}" stroke="${colors.border}" stroke-width="1.2"/>
          <rect x="${x + 12}" y="${y + 20}" width="30" height="30" rx="8" fill="${colors.border}" opacity="0.5"/>
          <svg x="${x + 17}" y="${y + 25}" width="20" height="20" viewBox="${icon.viewBox}">
            <path d="${icon.path}" fill="${icon.found ? iconColor : "none"}" stroke="${icon.found ? "none" : iconColor}" stroke-width="${icon.found ? 0 : 1.5}"/>
            ${!icon.found ? `<text x="12" y="16" font-size="9" text-anchor="middle" fill="${iconColor}" font-weight="700">${esc(icon.label[0])}</text>` : ""}
          </svg>
          <text x="${x + 52}" y="${y + 41}" font-size="13" fill="${colors.text}">${esc(icon.label)}</text>
        </g>
      `;
    }).join("");

    return `
      <text x="30" y="${y + 30}" font-size="12" font-weight="700" letter-spacing="1" fill="${colors.textSecondary}">${esc(group.label)}</text>
      <rect x="30" y="${y + 42}" width="34" height="3" rx="1.5" fill="${colors.squares[3]}"/>
      ${tiles}
    `;
  }).join("");

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <text x="30" y="38" font-size="19" font-weight="700" fill="${colors.text}">Toolkit</text>
    <text x="${WIDTH - 30}" y="38" font-size="12" text-anchor="end" fill="${colors.textSecondary}">${items.length} tools · grouped by focus</text>
    ${rows}
  `;

  return svgDocument({ width: WIDTH, height: HEIGHT, fontFace, content, title: "Toolkit — technologies and tools" });
}
