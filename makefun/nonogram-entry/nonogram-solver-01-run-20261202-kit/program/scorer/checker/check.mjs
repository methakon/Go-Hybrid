// nonogram-solver-01's checker (scripts/releases/new-solver-home.ts's contract): an instance is one nonogram,
// puzzle.txt its clues (generator/subject/generate.mjs's header); the entry's answer is solution.txt, the grid: one
// line a row, top to bottom, each of exactly width cells, '#' filled and '.' empty, a newline after each line and the
// last one's optional. Any grid that satisfies every row's and every column's clue earns 1,000 points (a puzzle may
// have more than one solution, and any of them counts, the planted one or another), and any other grid 0: there is
// no time term. A grid of the wrong size or with another character makes the answer invalid.

/** The clues puzzle.txt holds: {width, height, rows, cols}. */
function readPuzzle(text) {
  const lines = text.trim().split('\n');
  const [width, height] = lines[0].split(' ').map(Number);
  const clue = (l) => (l.trim() === '0' ? [] : l.trim().split(' ').map(Number));
  return { width, height, rows: lines.slice(1, 1 + height).map(clue), cols: lines.slice(1 + height, 1 + height + width).map(clue) };
}

/** A line's block lengths. */
function clueOf(cells) {
  const out = [];
  let run = 0;
  for (const c of cells) {
    if (c) run++;
    else if (run > 0) {
      out.push(run);
      run = 0;
    }
  }
  if (run > 0) out.push(run);
  return out;
}

const same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);

export function points(files, key, outputs) {
  const p = readPuzzle(files['puzzle.txt']);
  if (p.width !== key.width || p.height !== key.height) throw new Error('puzzle.txt and the key disagree on the size');
  const lines = outputs['solution.txt'].split('\n');
  if (lines.at(-1) === '') lines.pop();
  if (lines.length !== p.height) return { points: 0, valid: false, detail: `solution.txt holds ${lines.length} rows, not ${p.height}` };
  const grid = [];
  for (let y = 0; y < p.height; y++) {
    if (!new RegExp(`^[#.]{${p.width}}$`).test(lines[y])) return { points: 0, valid: false, detail: `solution.txt row ${y + 1} is not ${p.width} cells of '#' and '.'` };
    grid.push([...lines[y]].map((c) => c === '#'));
  }
  const badRows = p.rows.filter((c, y) => !same(clueOf(grid[y]), c)).length;
  const badCols = p.cols.filter((c, x) => !same(clueOf(grid.map((row) => row[x])), c)).length;
  if (badRows === 0 && badCols === 0) return { points: 1000, valid: true, detail: 'every clue satisfied' };
  return { points: 0, valid: true, detail: `${badRows} rows and ${badCols} columns break their clues` };
}
