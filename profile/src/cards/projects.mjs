// profile/cards/projects.mjs
import { svgDocument, square, loopStyles, esc, makeRng } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const HEADING_WIDTH = 1280, HEADING_HEIGHT = 90;
const PROJECT_WIDTH = 630, PROJECT_HEIGHT = 210;

export async function buildProjectsHeadingCard({ theme, colors }) {
  const fontFace = await embedFontFace("Projects");
  const rng = makeRng("projects-heading");
  let squares = "";
  const n = 26;
  for (let i = 0; i < n; i++) {
    const x = 24 + i * 22;
    const shade = colors.squares[Math.floor(rng() * 5)];
    squares += square({ x, y: 54, size: 10, fill: shade, radius: 2, delay: i * 0.03 });
  }
  const content = `
    <rect x="0" y="0" width="${HEADING_WIDTH}" height="${HEADING_HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      <text x="24" y="38" font-size="20" font-weight="700" fill="${colors.text}">Projects</text>
      ${squares}
    </g>
  `;
  const styles = loopStyles({ loopSeconds: 10, buildSeconds: n * 0.03 + 0.8 });
  return svgDocument({ width: HEADING_WIDTH, height: HEADING_HEIGHT, styles, fontFace, content, title: "Projects" });
}

export async function buildProjectCard({ theme, colors, project }) {
  const fontFace = await embedFontFace(`${project.name} ${project.description} ${project.language} ${project.tags.join(" ")}`);
  const rng = makeRng(project.name + "-tile-" + theme);

  // Decorative square texture strip across the top, like a tiny contribution graph for the repo.
  let strip = "";
  const stripCols = 40;
  for (let i = 0; i < stripCols; i++) {
    const on = rng() > 0.45;
    if (!on) continue;
    const shade = colors.squares[1 + Math.floor(rng() * 3)];
    strip += square({ x: 24 + i * 15, y: 24, size: 9, fill: shade, radius: 2, delay: i * 0.025 });
  }

  const tagChips = project.tags.map((t, i) => {
    const w = 14 + t.length * 7.2;
    const x = 24 + i * (w + 10);
    return `
      <g class="sq-pop" style="animation-delay:${(1.2 + i * 0.1).toFixed(3)}s">
        <rect x="${x}" y="${PROJECT_HEIGHT - 48}" width="${w}" height="26" rx="6" fill="${colors.border}"/>
        <text x="${x + w / 2}" y="${PROJECT_HEIGHT - 30}" text-anchor="middle" font-size="12" fill="${colors.textSecondary}">${esc(t)}</text>
      </g>
    `;
  }).join("");

  const content = `
    <rect x="0" y="0" width="${PROJECT_WIDTH}" height="${PROJECT_HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <g class="card-loop">
      ${strip}
      <text x="24" y="70" font-size="22" font-weight="700" fill="${colors.text}" class="sq-pop" style="animation-delay:0.9s">${esc(project.name)}</text>
      <circle cx="${28}" cy="${94}" r="5" fill="${colors.squares[4]}" class="sq-pop" style="animation-delay:1.0s"/>
      <text x="40" y="99" font-size="13" fill="${colors.textSecondary}" class="sq-pop" style="animation-delay:1.0s">${esc(project.language)}</text>
      <text x="24" y="128" font-size="14" fill="${colors.text}" class="sq-pop" style="animation-delay:1.05s">${esc(project.description)}</text>
      ${tagChips}
    </g>
  `;

  const styles = loopStyles({ loopSeconds: 12, buildSeconds: 1.2 + project.tags.length * 0.1 + 0.6 });
  return svgDocument({ width: PROJECT_WIDTH, height: PROJECT_HEIGHT, styles, fontFace, content, title: `${project.name} — project` });
}

export const PROJECT_DIMS = { width: PROJECT_WIDTH, height: PROJECT_HEIGHT };
export const PROJECTS_HEADING_DIMS = { width: HEADING_WIDTH, height: HEADING_HEIGHT };
