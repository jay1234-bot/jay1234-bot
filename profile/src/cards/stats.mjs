// profile/cards/stats.mjs
import { svgDocument, square, loopStyles, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 630, HEIGHT = 360;
const MAX_BLOCKS = 10;
const BLOCK_H = 16, BLOCK_GAP = 4;
const TOWER_BASE_Y = HEIGHT - 70;

export async function buildStatsCard({ theme, colors, data }) {
  const metrics = [
    { key: "commits", label: "Commits" },
    { key: "pullRequests", label: "Pull Requests" },
    { key: "issues", label: "Issues" },
    { key: "stars", label: "Stars" },
    { key: "repos", label: "Repos" },
  ];

  const values = metrics.map(m => Number(data.stats?.[m.key] ?? 0));
  const maxV = Math.max(1, ...values);
  const text = "Stats " + metrics.map(m => m.label).join(" ") + " " + values.join(" ") + (data.isSample ? " Sample data" : "");
  const fontFace = await embedFontFace(text);

  const towerW = 72;
  const n = metrics.length;
  const totalTowersW = n * towerW + (n - 1) * 40;
  const startX = (WIDTH - totalTowersW) / 2;

  let bars = "", labels = "";
  metrics.forEach((m, i) => {
    const v = values[i];
    const blocks = v <= 0 ? 0 : Math.max(1, Math.round((Math.log(v + 1) / Math.log(maxV + 1)) * MAX_BLOCKS));
    const x = startX + i * (towerW + 40);

    for (let b = 0; b < blocks; b++) {
      const y = TOWER_BASE_Y - (b + 1) * (BLOCK_H + BLOCK_GAP);
      const shadeIdx = Math.min(4, 1 + Math.floor((b / Math.max(1, blocks - 1)) * 3));
      const delay = i * 0.15 + (blocks - 1 - b) * 0.07;
      bars += square({ x, y, size: towerW, fill: colors.squares[shadeIdx], radius: 3, delay, animate: true });
      // Rectangles here are square-ish but width != height; reuse square() which draws a rect of given box size.
    }
    const numberY = TOWER_BASE_Y - blocks * (BLOCK_H + BLOCK_GAP) - 14;
    const numDelay = i * 0.15 + 0.1;
    bars += `<text x="${x + towerW / 2}" y="${numberY}" text-anchor="middle" font-size="22" font-weight="700" fill="${colors.text}" class="sq-pop" style="animation-delay:${numDelay.toFixed(3)}s">${esc(formatCompact(v))}</text>`;
    labels += `<text x="${x + towerW / 2}" y="${TOWER_BASE_Y + 24}" text-anchor="middle" font-size="12" fill="${colors.textSecondary}">${esc(m.label)}</text>`;
  });

  const sampleBadge = data.isSample
    ? `<text x="${WIDTH - 20}" y="24" text-anchor="end" font-size="11" fill="${colors.textSecondary}">Sample data</text>`
    : "";

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="24" y="38" font-size="18" font-weight="700" fill="${colors.text}">Stats</text>
      ${sampleBadge}
      <line x1="30" y1="${TOWER_BASE_Y}" x2="${WIDTH - 30}" y2="${TOWER_BASE_Y}" stroke="${colors.border}" stroke-width="1.5"/>
      ${bars}
      ${labels}
    </g>
  `;

  const styles = loopStyles({ loopSeconds: 12, buildSeconds: n * 0.15 + MAX_BLOCKS * 0.07 + 0.6 });

  return svgDocument({ width: WIDTH, height: HEIGHT, styles, fontFace, content, title: "Stats" });
}

function formatCompact(n) {
  if (n >= 1000) return (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace(/\.0$/, "") + "k";
  return String(n);
}
