# assets/

- `JetBrainsMono-Regular.woff` — JetBrains Mono (SIL Open Font License 1.1), Regular weight,
  extracted from the `@fontsource/jetbrains-mono@5.3.1` npm package's `latin-400-normal` file.
  It is the *source* font that `profile/lib/font.js` subsets per-card at render time via
  `subset-font`, so only the glyphs a given card actually uses get embedded as base64 in its SVG.
  This file itself is never shipped to the SVGs directly.

- `photo.jpg` — your face photo, used by `profile/render.mjs` to build the 40x40 square-grid
  portrait in the header card. Not included in this build — see the render notes for how to add it.
