// profile/cards/about.mjs
import { svgDocument, square, loopStyles, esc, shortHash } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 1280;
const ROW_H = 58;
const PAD_TOP = 70, PAD_BOTTOM = 30;

export async function buildAboutCard({ theme, colors, config }) {
  const entries = config.about; // newest first
  const height = PAD_TOP + entries.length * ROW_H + PAD_BOTTOM;

  const lines = entries.map((e, i) => ({
    hash: shortHash(e.message + e.date, 7),
    message: e.message,
    date: e.date,
    isHead: i === 0,
  }));

  const text = "git log --graph --oneline (HEAD -> main) " +
    lines.map(l => `${l.hash} ${l.message} ${l.date}`).join(" ");
  const fontFace = await embedFontFace(text);

  const graphX = 56;
  const nodeSize = 14;
  const tickSize = 4, tickGap = 3, ticksPerRow = Math.floor((ROW_H - nodeSize) / (tickSize + tickGap));

  let nodes = "", connectors = "", rows = "";
  entries.forEach((e, i) => {
    const y = PAD_TOP + i * ROW_H;
    const nodeDelay = 0.3 + i * 0.55;
    nodes += square({ x: graphX, y, size: nodeSize, fill: colors.squares[4], radius: 3, delay: nodeDelay });

    if (i < entries.length - 1) {
      for (let t = 0; t < ticksPerRow; t++) {
        const ty = y + nodeSize + 3 + t * (tickSize + tickGap);
        const tickDelay = nodeDelay + 0.08 + t * 0.03;
        connectors += square({
          x: graphX + (nodeSize - tickSize) / 2, y: ty, size: tickSize,
          fill: colors.squares[2], radius: 1, delay: tickDelay,
        });
      }
    }

    const line = lines[i];
    const rowDelay = nodeDelay + 0.15;
    const headSuffix = line.isHead ? `  (HEAD -> main)` : "";
    rows += `
      <g class="sq-pop" style="animation-delay:${rowDelay.toFixed(3)}s">
        <text x="${graphX + 30}" y="${y + nodeSize - 2}" font-size="15" fill="${colors.squares[3]}">${esc(line.hash)}</text>
        <text x="${graphX + 110}" y="${y + nodeSize - 2}" font-size="15" fill="${colors.text}">${esc(line.message)}${line.isHead ? `<tspan fill="${colors.squares[4]}" font-weight="700">${esc(headSuffix)}</tspan>` : ""}</text>
        <text x="${WIDTH - 120}" y="${y + nodeSize - 2}" font-size="13" fill="${colors.textSecondary}" text-anchor="end">${esc(line.date)}</text>
      </g>
    `;
  });

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${height}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="30" y="40" font-size="16" fill="${colors.textSecondary}">$ git log --graph --oneline</text>
      <g>${connectors}</g>
      <g>${nodes}</g>
      ${rows}
    </g>
  `;

  const styles = loopStyles({ loopSeconds: 12, buildSeconds: 0.5 + entries.length * 0.55 + 0.5 });

  return svgDocument({ width: WIDTH, height, styles, fontFace, content, title: "About — commit history" });
}
