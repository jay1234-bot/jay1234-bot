// profile/lib/pixelfont.js
// A tiny 5x7 block pixel font (only the letters the header actually needs,
// loaded on demand) used to spell the name out of squares.
export const GLYPHS = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  H: ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
  I: ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
  K: ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
  N: ["10001", "11001", "10101", "10101", "10011", "10001", "10001"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  S: ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
  " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
};

/** Builds the full column-major cell map for a word: array of {col,row,on} across all letters. */
export function wordToCells(word, letterGap = 1) {
  const letters = word.toUpperCase().split("");
  const cells = [];
  let colOffset = 0;
  for (const ch of letters) {
    const glyph = GLYPHS[ch] || GLYPHS[" "];
    for (let row = 0; row < 7; row++) {
      for (let col = 0; col < 5; col++) {
        cells.push({ col: colOffset + col, row, on: glyph[row][col] === "1" });
      }
    }
    colOffset += 5 + letterGap;
  }
  return { cells, totalCols: colOffset - letterGap };
}
