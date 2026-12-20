// profile/cards/footer.mjs
import { svgDocument, square, loopStyles, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 1280, HEIGHT = 140;

export async function buildFooterCard({ theme, colors }) {
  const fontFace = await embedFontFace("$ git push origin main Everything up-to-date");
  const barX = 30, barY = 80, barW = WIDTH - 60;
  const n = 60;
  const cell = barW / n - 2;
  let squares = "";
  for (let i = 0; i < n; i++) {
    const x = barX + i * (barW / n);
    const delay = 0.8 + i * 0.03;
    squares += square({ x, y: barY, size: cell, fill: colors.squares[3], radius: 2, delay });
  }
  const doneDelay = 0.8 + n * 0.03 + 0.2;

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="${barX}" y="40" font-size="17" fill="${colors.textSecondary}">$ git push origin main</text>
      ${squares}
      <text x="${barX}" y="${barY + 36}" font-size="15" fill="${colors.squares[4]}" font-weight="700" class="sq-pop" style="animation-delay:${doneDelay.toFixed(3)}s">${esc("Everything up-to-date")}</text>
    </g>
  `;

  const buildSeconds = 0.8 + n * 0.03 + 0.6;
  const styles = loopStyles({ loopSeconds: Math.max(11, buildSeconds + 4), buildSeconds });
  return svgDocument({ width: WIDTH, height: HEIGHT, styles, fontFace, content, title: "git push origin main" });
}

export const FOOTER_DIMS = { width: WIDTH, height: HEIGHT };
