// profile/cards/languages.mjs
import { svgDocument, square, loopStyles, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 630, HEIGHT = 380;
const GRID_N = 10, CELL = 28, GAP = 2, STEP = CELL + GAP;
const GRID_X = 36, GRID_Y = 64;

export async function buildLanguagesCard({ theme, colors, data }) {
  let langs = normalize(data.languages || []);
  const fontFace = await embedFontFace("Languages " + langs.map(l => `${l.name} ${l.percent}%`).join(" ") + (data.isSample ? " Sample data" : ""));

  // Assign each language a shade cycling through the palette (monochrome theme).
  const shadePalette = [colors.squares[4], colors.squares[3], colors.squares[2], colors.squares[1], colors.squares[0]];
  langs = langs.map((l, i) => ({ ...l, color: shadePalette[i % shadePalette.length] }));

  // Build the 100-square sequence: language index per square, snake order.
  const sequence = [];
  langs.forEach((l, i) => { for (let k = 0; k < l.squares; k++) sequence.push(i); });
  while (sequence.length < GRID_N * GRID_N) sequence.push(langs.length - 1); // pad rounding remainder
  while (sequence.length > GRID_N * GRID_N) sequence.pop();

  let squares = "";
  for (let idx = 0; idx < sequence.length; idx++) {
    const row = Math.floor(idx / GRID_N);
    const col = row % 2 === 0 ? idx % GRID_N : GRID_N - 1 - (idx % GRID_N); // snake fill
    const x = GRID_X + col * STEP;
    const y = GRID_Y + row * STEP;
    const langIdx = sequence[idx];
    const delay = idx * 0.025;
    squares += square({ x, y, size: CELL, fill: langs[langIdx]?.color || colors.squares[0], radius: 3, delay });
  }

  const legendX = GRID_X + GRID_N * STEP + 36;
  let legend = "";
  langs.slice(0, 7).forEach((l, i) => {
    const y = GRID_Y + 10 + i * 30;
    const delay = 1.0 + i * 0.12;
    legend += `
      <g class="sq-pop" style="animation-delay:${delay.toFixed(3)}s">
        <rect x="${legendX}" y="${y - 12}" width="14" height="14" rx="3" fill="${l.color}"/>
        <text x="${legendX + 22}" y="${y}" font-size="13" fill="${colors.text}">${esc(l.name)}</text>
        <text x="${WIDTH - 24}" y="${y}" text-anchor="end" font-size="13" fill="${colors.textSecondary}">${l.percent}%</text>
      </g>
    `;
  });

  const sampleBadge = data.isSample
    ? `<text x="${WIDTH - 20}" y="24" text-anchor="end" font-size="11" fill="${colors.textSecondary}">Sample data</text>`
    : "";

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="24" y="38" font-size="18" font-weight="700" fill="${colors.text}">Languages</text>
      ${sampleBadge}
      ${squares}
      ${legend}
    </g>
  `;

  const styles = loopStyles({ loopSeconds: 12, buildSeconds: sequence.length * 0.025 + 1.8 });

  return svgDocument({ width: WIDTH, height: HEIGHT, styles, fontFace, content, title: "Languages" });
}

function normalize(input) {
  if (!input.length) {
    input = [
      { name: "JavaScript", percent: 38 },
      { name: "TypeScript", percent: 24 },
      { name: "Python", percent: 16 },
      { name: "Dart", percent: 12 },
      { name: "Kotlin", percent: 6 },
      { name: "Other", percent: 4 },
    ];
  }
  const total = input.reduce((s, l) => s + l.percent, 0) || 1;
  let acc = 0;
  const out = input.map(l => {
    const percent = Math.round((l.percent / total) * 100);
    return { name: l.name, percent, squares: percent };
  });
  // Fix rounding so squares sum to exactly 100.
  const sum = out.reduce((s, l) => s + l.squares, 0);
  if (out.length) out[0].squares += (100 - sum);
  return out;
}
