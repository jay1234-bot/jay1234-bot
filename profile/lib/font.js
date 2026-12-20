// profile/lib/font.js
// Subsets JetBrains Mono down to only the glyphs a card actually uses, then
// embeds it as a base64 @font-face so the SVG has zero outside file references.
import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import subsetFont from "subset-font";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
// Bundled WOFF/TTF source font. Fetched once by setup; see profile/assets/README.
const FONT_PATH = path.join(__dirname, "..", "assets", "JetBrainsMono-Regular.woff");

let fontBufferCache = null;
async function loadFontBuffer() {
  if (!fontBufferCache) {
    fontBufferCache = await readFile(FONT_PATH);
  }
  return fontBufferCache;
}

/**
 * Returns a <style> @font-face block (no <style> wrapper, just the @font-face rule)
 * containing a WOFF2 subset covering exactly the characters in `text`.
 */
export async function embedFontFace(text) {
  const chars = Array.from(new Set(text.split(""))).join("");
  const buf = await loadFontBuffer();
  const subset = await subsetFont(buf, chars, { targetFormat: "woff2" });
  const b64 = subset.toString("base64");
  return `
    @font-face {
      font-family: 'JBMono';
      src: url(data:font/woff2;base64,${b64}) format('woff2');
      font-weight: 400;
      font-style: normal;
    }
  `;
}
