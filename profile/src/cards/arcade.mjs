// profile/cards/arcade.mjs
import { svgDocument, esc } from "../../lib/grid.js";
import { embedFontFace } from "../../lib/font.js";

const WIDTH = 1280, HEIGHT = 238;

export async function buildArcadeCard({ colors, config }) {
  const { title, description, steps, activeStep } = config.quest;
  const fontFace = await embedFontFace(
    `Pixel Quest Side quest Current quest ${title} ${description} ${steps.join(" ")} Currently in the ${activeStep.toLowerCase()} phase`
  );
  const routeX = 790, routeY = 132, stepGap = 142, stepW = 116;
  const activeIndex = steps.indexOf(activeStep);

  const route = steps.map((step, index) => {
    const x = routeX + index * stepGap;
    const active = index === activeIndex;
    const fill = active ? colors.squares[4] : colors.card;
    const textFill = active ? colors.card : colors.textSecondary;
    const connector = index < steps.length - 1
      ? `<line x1="${x + stepW}" y1="${routeY + 18}" x2="${x + stepGap - 8}" y2="${routeY + 18}" stroke="${colors.border}" stroke-width="3" stroke-linecap="round"/>`
      : "";
    return `
      ${connector}
      <rect x="${x}" y="${routeY}" width="${stepW}" height="38" rx="10" fill="${fill}" stroke="${active ? colors.squares[4] : colors.border}" stroke-width="1.2"/>
      <text x="${x + stepW / 2}" y="${routeY + 24}" text-anchor="middle" font-size="11" font-weight="700" letter-spacing="0.6" fill="${textFill}">${esc(step)}</text>
    `;
  }).join("");

  const chips = ["SAAS", "REACT", "FULL STACK"].map((label, index) => {
    const x = 228 + [0, 94, 190][index];
    const width = [80, 82, 112][index];
    return `
      <rect x="${x}" y="187" width="${width}" height="24" rx="12" fill="${colors.border}"/>
      <text x="${x + width / 2}" y="203" text-anchor="middle" font-size="10" font-weight="700" letter-spacing="0.4" fill="${colors.textSecondary}">${label}</text>
    `;
  }).join("");

  const content = `
    <rect x="0" y="0" width="${WIDTH}" height="${HEIGHT}" rx="14" fill="${colors.card}" stroke="${colors.border}"/>
    <text x="30" y="38" font-size="19" font-weight="700" fill="${colors.text}">Pixel quest</text>
    <text x="${WIDTH - 30}" y="38" text-anchor="end" font-size="12" fill="${colors.textSecondary}">SIDE QUEST / 001</text>

    <rect x="30" y="62" width="166" height="146" rx="12" fill="${colors.border}" opacity="0.45"/>
    <path d="M8 43C13 19 18 14 32 14h17l11 9h16l11-9h16c14 0 19 5 24 29l8 32c3 12-11 18-19 8l-16-19H41L25 83C17 93 3 87 5 75z"
      transform="translate(42 89)" fill="${colors.squares[1]}" stroke="${colors.squares[4]}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M58 120v18m-9-9h18" stroke="${colors.squares[4]}" stroke-width="5" stroke-linecap="round"/>
    <circle cx="158" cy="122" r="5" fill="${colors.squares[4]}"/>
    <circle cx="174" cy="138" r="5" fill="${colors.squares[3]}"/>

    <text x="228" y="91" font-size="11" font-weight="700" letter-spacing="1.2" fill="${colors.textSecondary}">CURRENT QUEST</text>
    <text x="228" y="128" font-size="23" font-weight="700" fill="${colors.text}">${esc(title)}</text>
    <text x="228" y="155" font-size="13" fill="${colors.textSecondary}">${esc(description)}</text>
    ${chips}

    <text x="${routeX}" y="91" font-size="11" font-weight="700" letter-spacing="1.2" fill="${colors.textSecondary}">BUILD LOOP</text>
    ${route}
    <text x="${routeX}" y="194" font-size="12" fill="${colors.textSecondary}">Currently in the ${esc(activeStep.toLowerCase())} phase</text>
  `;

  return svgDocument({ width: WIDTH, height: HEIGHT, fontFace, content, title: `Pixel quest — ${title}` });
}
