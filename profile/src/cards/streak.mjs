// profile/cards/streak.mjs
import { svgDocument, square, loopStyles, esc, makeRng } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 1280, HEIGHT = 300;
const WEEKS = 52, DAYS = 7;
const CELL = 11, GAP = 3, STEP = CELL + GAP;
const GRID_X = 40, GRID_Y = 60;

export async function buildStreakCard({ theme, colors, data }) {
  const calendar = data.calendar && data.calendar.length === WEEKS * DAYS ? data.calendar : sampleCalendar();
  const streaks = data.streaks || deriveStreaks(calendar);

  const text = `Streak Total contributions ${streaks.total} Current streak ${streaks.current.length} days Longest streak ${streaks.longest.length} days ${streaks.current.start || ""} ${streaks.current.end || ""} ${streaks.longest.start || ""} ${streaks.longest.end || ""}` + (data.isSample ? " Sample data" : "");
  const fontFace = await embedFontFace(text);

  const longestSet = new Set();
  for (let i = streaks.longest.startIdx; i <= streaks.longest.endIdx; i++) longestSet.add(i);

  let cells = "", glow = "";
  for (let idx = 0; idx < WEEKS * DAYS; idx++) {
    const col = Math.floor(idx / DAYS), row = idx % DAYS;
    const x = GRID_X + col * STEP, y = GRID_Y + row * STEP;
    const level = calendar[idx]?.level ?? 0;
    const fill = level === 0 ? colors.border : colors.squares[Math.min(4, level)];
    const delay = col * 0.012 + row * 0.01;
    cells += square({ x, y, size: CELL, fill, radius: 2, delay });

    if (longestSet.has(idx)) {
      const glowDelay = 2.4 + (idx - streaks.longest.startIdx) * 0.09;
      glow += `<rect x="${x - 1.5}" y="${y - 1.5}" width="${CELL + 3}" height="${CELL + 3}" rx="3" fill="none" stroke="${colors.squares[4]}" stroke-width="2" class="sq-pop streak-glow" style="animation-delay:${glowDelay.toFixed(3)}s"/>`;
    }
  }

  const panelX = GRID_X + WEEKS * STEP + 50;
  const stat = (label, value, delay) => `
    <g class="sq-pop" style="animation-delay:${delay}s">
      <text x="${panelX}" y="0" font-size="12" fill="${colors.textSecondary}">${esc(label)}</text>
      <text x="${panelX}" y="26" font-size="24" font-weight="700" fill="${colors.text}">${esc(String(value))}</text>
    </g>
  `;

  const panel = `
    <g transform="translate(0, ${GRID_Y - 4})">
      <g transform="translate(0,0)">${stat("Total contributions", streaks.total, 0.2)}</g>
      <g transform="translate(0,56)">${stat("Current streak", `${streaks.current.length} days`, 0.5)}</g>
      ${streaks.current.length > 0 ? `<text x="${panelX}" y="${56 + 42}" font-size="11" fill="${colors.textSecondary}">${esc(streaks.current.start)} – ${esc(streaks.current.end)}</text>` : ""}
      <g transform="translate(0,112)">${stat("Longest streak", `${streaks.longest.length} days`, 2.4)}</g>
      ${streaks.longest.length > 0 ? `<text x="${panelX}" y="${112 + 42}" font-size="11" fill="${colors.textSecondary}">${esc(streaks.longest.start)} – ${esc(streaks.longest.end)}</text>` : ""}
    </g>
  `;

  const sampleBadge = data.isSample
    ? `<text x="${WIDTH - 20}" y="24" text-anchor="end" font-size="11" fill="${colors.textSecondary}">Sample data</text>`
    : "";

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="24" y="38" font-size="18" font-weight="700" fill="${colors.text}">Streak</text>
      ${sampleBadge}
      ${cells}
      ${glow}
      ${panel}
    </g>
  `;

  const buildSeconds = WEEKS * 0.012 + DAYS * 0.01 + 2.4 + streaks.longest.length * 0.09 + 0.6;
  const styles = `
    ${loopStyles({ loopSeconds: Math.max(13, buildSeconds + 3), buildSeconds })}
    .streak-glow { opacity: 0; animation-name: glowPulse; animation-duration: 0.8s; animation-fill-mode: forwards; }
    @keyframes glowPulse { 0% { opacity: 0; } 50% { opacity: 1; } 100% { opacity: 1; } }
    @media (prefers-reduced-motion: reduce) { .streak-glow { opacity: 1 !important; animation: none !important; } }
  `;

  return svgDocument({ width: WIDTH, height: HEIGHT, styles, fontFace, content, title: "Contribution streak" });
}

function sampleCalendar() {
  const rng = makeRng("streak-sample-v1");
  const out = [];
  let inStreak = false, streakLeft = 0;
  const today = new Date();
  const start = new Date(today); start.setDate(start.getDate() - (WEEKS * DAYS - 1));
  for (let i = 0; i < WEEKS * DAYS; i++) {
    if (i === 180) { inStreak = true; streakLeft = 21; }
    let level;
    if (inStreak && streakLeft > 0) { level = 3 + Math.round(rng()); streakLeft--; if (streakLeft === 0) inStreak = false; }
    else level = rng() > 0.4 ? Math.floor(rng() * 3) : 0;
    const d = new Date(start); d.setDate(d.getDate() + i);
    out.push({ level: Math.min(4, level), date: d.toISOString().slice(0, 10) });
  }
  return out;
}

function deriveStreaks(calendar) {
  let longest = { length: 0, startIdx: 0, endIdx: 0 };
  let cur = { length: 0, startIdx: 0 };
  let running = 0, runStart = 0;
  calendar.forEach((c, i) => {
    if (c.level > 0) {
      if (running === 0) runStart = i;
      running++;
      if (running > longest.length) longest = { length: running, startIdx: runStart, endIdx: i };
    } else running = 0;
  });
  // "current streak" = trailing run ending at the last day with activity.
  let trail = 0;
  for (let i = calendar.length - 1; i >= 0; i--) {
    if (calendar[i].level > 0) trail++; else break;
  }
  const total = calendar.reduce((s, c) => s + (c.level > 0 ? c.level * 2 : 0), 0);
  const dateAt = (i) => calendar[i]?.date || "";
  const trailStartIdx = calendar.length - trail;
  return {
    total,
    current: trail > 0
      ? { length: trail, start: dateAt(trailStartIdx), end: dateAt(calendar.length - 1) }
      : { length: 0, start: "", end: "" },
    longest: { ...longest, start: dateAt(longest.startIdx), end: dateAt(longest.endIdx) },
  };
}
