// profile/cards/links.mjs
import { svgDocument, loopStyles, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";
import { getIcon } from "../../lib/icons.js";

const WIDTH = 280, HEIGHT = 92;

export async function buildLinkCard({ theme, colors, link }) {
  const icon = getIcon(link.type);
  const fontFace = await embedFontFace(link.label);
  const iconSize = 30;
  const iconFill = icon.found ? colors.squares[4] : "none";
  const iconStroke = icon.found ? "none" : colors.squares[4];

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="12" fill="${colors.card}" stroke="${colors.border}" stroke-width="1.4"/>
    <g class="card-loop">
      <g class="sq-pop" style="animation-delay:0.1s" transform="translate(22, 31)">
        <svg width="${iconSize}" height="${iconSize}" viewBox="${icon.viewBox}">
          <path d="${icon.path}" fill="${iconFill}" stroke="${iconStroke}" stroke-width="${icon.found ? 0 : 1.6}"/>
          ${!icon.found ? `<text x="12" y="16" font-size="9" text-anchor="middle" fill="${colors.squares[4]}" font-weight="700">${esc(icon.label[0])}</text>` : ""}
        </svg>
      </g>
      <text x="68" y="${HEIGHT / 2 + 6}" font-size="16" font-weight="700" fill="${colors.text}" class="sq-pop" style="animation-delay:0.3s">${esc(link.label)}</text>
    </g>
  `;

  const styles = loopStyles({ loopSeconds: 10, buildSeconds: 0.9 });
  return svgDocument({ width: WIDTH, height: HEIGHT, styles, fontFace, content, title: link.label });
}

export const LINK_DIMS = { width: WIDTH, height: HEIGHT };
