#!/usr/bin/env node
// profile/dev/build-preview.mjs
// DEV-ONLY convenience script (not run by CI, not part of the README build).
// Inlines every rendered card SVG as a base64 data URI into one static
// preview.html, laid out at GitHub's ~1012px README content width, so you can
// check the light/dark cards and their animations without pushing anything.
import { readFile, writeFile, readdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(__dirname, "..", "..");
const CARDS_DIR = path.join(ROOT, "profile", "cards");

async function dataUri(name) {
  const file = path.join(CARDS_DIR, name);
  const buf = await readFile(file);
  return `data:image/svg+xml;base64,${buf.toString("base64")}`;
}

async function img(name, alt, widthPercent) {
  return `<img src="${await dataUri(name)}" alt="${alt}" style="width:${widthPercent}%;display:inline-block;vertical-align:top;" />`;
}

function slugify(value) {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
}

async function buildSection(theme, config) {
  const suffix = `-${theme}.svg`;
  const row2 = `<div>${await img(`stats${suffix}`, "stats", 49)}<span style="display:inline-block;width:2%"></span>${await img(`languages${suffix}`, "languages", 49)}</div>`;
  const projectCards = await Promise.all(config.projects.map(project =>
    img(`project-${slugify(project.name)}${suffix}`, project.name, 100)
  ));
  const links = await Promise.all(config.links.map(link =>
    img(`link-${slugify(link.label)}${suffix}`, link.label, 23)
  ));

  return `
    <section style="max-width:1012px;margin:0 auto 60px auto;padding:24px;border-radius:16px;background:${theme === "dark" ? "#0d1117" : "#ffffff"};">
      <h2 style="font-family:sans-serif;color:${theme === "dark" ? "#e6edf3" : "#1f2328"};">${theme === "dark" ? "Dark" : "Light"} theme</h2>
      <div style="display:flex;flex-direction:column;gap:18px;">
        <div>${await img(`header${suffix}`, "header", 100)}</div>
        <div>${await img(`focus${suffix}`, "current focus", 100)}</div>
        <div>${await img(`about${suffix}`, "about", 100)}</div>
        <div>${await img(`stack${suffix}`, "stack", 100)}</div>
        ${row2}
        <div>${await img(`streak${suffix}`, "streak", 100)}</div>
        <div>${await img(`projects-heading${suffix}`, "projects heading", 100)}</div>
        <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;">${projectCards.join("")}</div>
        <div>${await img(`arcade${suffix}`, "pixel quest", 100)}</div>
        <div style="display:flex;justify-content:space-between;">${links.join("")}</div>
        <div>${await img(`footer${suffix}`, "footer", 100)}</div>
      </div>
    </section>
  `;
}

async function main() {
  const files = await readdir(CARDS_DIR);
  if (!files.length) throw new Error("No cards found in profile/cards — run `npm run render` first.");

  const config = JSON.parse(await readFile(path.join(ROOT, "profile", "config.json"), "utf8"));
  const light = await buildSection("light", config);
  const dark = await buildSection("dark", config);

  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Profile README preview</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body { background: #f3f4f6; margin: 0; padding: 40px 0; }
  h1 { font-family: sans-serif; text-align: center; color: #1f2328; }
  p.note { font-family: sans-serif; text-align:center; color:#57606a; max-width: 700px; margin: 0 auto 30px auto; }
</style>
</head>
<body>
  <h1>jay1234-bot README card preview</h1>
  <p class="note">Animated cards cycle; all cards retain their content without animation. Preview width mirrors GitHub's ~1012px README.</p>
  ${light}
  ${dark}
</body>
</html>`;

  const outPath = path.join(ROOT, "preview.html");
  await writeFile(outPath, html, "utf8");
  console.log(`Wrote ${outPath}`);
}

main().catch(err => { console.error(err); process.exit(1); });
