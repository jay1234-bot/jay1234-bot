#!/usr/bin/env node
// profile/render.mjs
// Renders every card twice (light + dark) into profile/cards/, and writes README.md.
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { buildHeaderCard } from "./src/cards/header.mjs";
import { buildAboutCard } from "./src/cards/about.mjs";
import { buildFocusCard } from "./src/cards/focus.mjs";
import { buildArcadeCard } from "./src/cards/arcade.mjs";
import { buildStackCard } from "./src/cards/stack.mjs";
import { buildStatsCard } from "./src/cards/stats.mjs";
import { buildLanguagesCard } from "./src/cards/languages.mjs";
import { buildStreakCard } from "./src/cards/streak.mjs";
import { buildProjectsHeadingCard, buildProjectCard } from "./src/cards/projects.mjs";
import { buildLinkCard } from "./src/cards/links.mjs";
import { buildFooterCard } from "./src/cards/footer.mjs";
import { esc } from "./lib/grid.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(__dirname, "..");
const OUT_CARDS_DIR = path.join(__dirname, "cards");
const DATA_PATH = path.join(__dirname, "data", "github.json");
const PHOTO_PATH = path.join(__dirname, "assets", "photo.jpg");

const THEMES = ["light", "dark"];

async function loadConfig() {
  return JSON.parse(await readFile(path.join(__dirname, "config.json"), "utf8"));
}

async function loadData() {
  if (existsSync(DATA_PATH)) {
    try {
      const raw = JSON.parse(await readFile(DATA_PATH, "utf8"));
      return {
        isSample: false,
        stats: raw.stats,
        languages: raw.languages,
        calendar: trimCalendar(raw.calendar),
      };
    } catch {
      // fall through to sample
    }
  }
  return { isSample: true, stats: sampleStats(), languages: [], calendar: null };
}

function trimCalendar(calendar) {
  if (!calendar || !calendar.length) return null;
  const target = 52 * 7;
  if (calendar.length === target) return calendar;
  if (calendar.length > target) return calendar.slice(calendar.length - target);
  // pad the front with empty days if GitHub returned fewer than a full year
  const pad = Array.from({ length: target - calendar.length }, () => ({ date: "", count: 0, level: 0 }));
  return [...pad, ...calendar];
}

function sampleStats() {
  return { commits: 842, pullRequests: 63, issues: 41, stars: 27, repos: 19 };
}

async function writeCardFile(name, theme, svg) {
  await mkdir(OUT_CARDS_DIR, { recursive: true });
  const file = path.join(OUT_CARDS_DIR, `${name}-${theme}.svg`);
  await writeFile(file, svg, "utf8");
  return path.relative(ROOT, file);
}

async function main() {
  const config = await loadConfig();
  const data = await loadData();

  const written = {}; // name -> { light, dark }

  async function renderBoth(name, builderExtra, builder) {
    written[name] = {};
    for (const theme of THEMES) {
      const colors = config.colors[theme];
      const svg = await builder({ theme, colors, config, data, ...builderExtra });
      await writeCardFile(name, theme, svg);
      written[name][theme] = `profile/cards/${name}-${theme}.svg`;
    }
  }

  await renderBoth("header", { photoPath: existsSync(PHOTO_PATH) ? PHOTO_PATH : null }, buildHeaderCard);
  await renderBoth("focus", {}, buildFocusCard);
  await renderBoth("about", {}, buildAboutCard);
  await renderBoth("stack", {}, buildStackCard);
  await renderBoth("stats", {}, buildStatsCard);
  await renderBoth("languages", {}, buildLanguagesCard);
  await renderBoth("streak", {}, buildStreakCard);
  await renderBoth("projects-heading", {}, buildProjectsHeadingCard);
  await renderBoth("arcade", {}, buildArcadeCard);
  await renderBoth("footer", {}, buildFooterCard);

  // One card per project.
  const projectFiles = [];
  for (const project of config.projects) {
    const slug = slugify(project.name);
    const name = `project-${slug}`;
    await renderBoth(name, { project }, buildProjectCard);
    projectFiles.push({ project, name });
  }

  // One card per link.
  const linkFiles = [];
  for (const link of config.links) {
    const slug = slugify(link.label);
    const name = `link-${slug}`;
    await renderBoth(name, { link }, buildLinkCard);
    linkFiles.push({ link, name });
  }

  const readme = buildReadme({ config, written, projectFiles, linkFiles });
  await writeFile(path.join(ROOT, "README.md"), readme, "utf8");

  console.log(`Rendered ${Object.keys(written).length} cards (x2 themes) and wrote README.md.`);
}

function slugify(s) {
  return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
}

function picture(name, alt, widthPercent) {
  const light = `${name}-light.svg`;
  const dark = `${name}-dark.svg`;
  return `<picture>
  <source media="(prefers-color-scheme: dark)" srcset="${dark}">
  <source media="(prefers-color-scheme: light)" srcset="${light}">
  <img src="${light}" alt="${alt}" width="${widthPercent}">
</picture>`;
}

function buildReadme({ config, written, projectFiles, linkFiles }) {
  const base = "profile/cards/";
  const full = (name, alt) => picture(base + name, alt, "100%");
  const half = (name, alt) => picture(base + name, alt, "49%");
  const quarter = (name, alt) => picture(base + name, alt, "23%");

  const projectsBlock = projectFiles.map(({ project, name }) => {
    const card = half(name, `${project.name} project card`);
    return project.url ? `<a href="${esc(project.url)}">\n  ${card}\n</a>` : card;
  }).join("\n");

  const linksBlock = linkFiles.map(({ link, name }) =>
    `<a href="${esc(link.url)}" target="_blank" rel="noopener noreferrer">\n  ${quarter(name, `${link.label} link`)}\n</a>`
  ).join("\n");

  return `<div align="center">

${full("header", `${config.name} — ${config.role}`)}

</div>

<p align="center">
Full-stack developer in ${esc(config.location)}, building thoughtful web products and cinematic interfaces.<br>
Currently building ${esc(config.projects[0].name)} and learning React.
</p>

${full("focus", "Current focus: ClassMaster, React, past projects and location")}

${full("about", "Recent activity, git-log style")}

${full("stack", "Tech stack")}

<p align="center">
${half("stats", "GitHub stats")}
${half("languages", "Most used languages")}
</p>

${full("streak", "Contribution streak")}

${full("projects-heading", "Selected work")}

<p align="center">
${projectsBlock}
</p>

${full("arcade", "Decorative pixel quest for building and shipping ClassMaster")}

<p align="center">
${linksBlock}
</p>

${full("footer", "git push origin main")}
`;
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
