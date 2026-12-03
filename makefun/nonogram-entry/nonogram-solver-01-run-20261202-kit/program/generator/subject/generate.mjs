// nonogram-solver-01's generator (scripts/releases/new-solver-home.ts's contract): instance k of a set is one
// nonogram, its size and density drawn from instance k's tier (TIERS: a set holds 2 small dense puzzles, 2 a little
// larger, 2 of 40 to 50 a side and 4 of 60 to 70). A grid is planted cell by cell at the drawn density, and its clues
// are computed from it, so every puzzle has at least one solution, the planted grid. It is kept only when line
// solving alone (every line solved exactly, to a fixed point) leaves cells unknown; otherwise another grid is drawn.
// Uniqueness is not asked: a puzzle may have more than one solution, and the checker scores any grid that satisfies
// every clue. No corpus: every puzzle is drawn.
//
// puzzle.txt: "<width> <height>", then one line of block lengths a row, top to bottom, then one a column, left to
// right, the lengths separated by one space and an empty line's clue "0". The key is {width, height}: the checker
// checks the clues, not a stored grid.

import { cluesOf, EMPTY, FILLED, lineSolve, makePuzzle } from './nonogram.mjs';

/** Each instance's tier, in order: the sides' range and the planted density's range. */
export const TIERS = [
  ...Array(2).fill({ side: [15, 25], density: [0.58, 0.66] }),
  ...Array(2).fill({ side: [20, 30], density: [0.58, 0.64] }),
  ...Array(2).fill({ side: [40, 50], density: [0.5, 0.56] }),
  ...Array(4).fill({ side: [60, 70], density: [0.49, 0.53] }),
];
/** The grids an instance may draw before it gives up (a line-solvable grid is drawn again). */
export const ATTEMPTS = 400;

/** The puzzle text (the header) of a puzzle's clues. */
export function puzzleText(p) {
  const line = (clue) => (clue.length === 0 ? '0' : clue.join(' '));
  return [`${p.width} ${p.height}`, ...p.rows.map(line), ...p.cols.map(line)].join('\n') + '\n';
}

export function generate(rng, index) {
  const tier = TIERS[index];
  for (let attempt = 0; attempt < ATTEMPTS; attempt++) {
    const width = rng.int(tier.side[0], tier.side[1]);
    const height = rng.int(tier.side[0], tier.side[1]);
    const density = tier.density[0] + (tier.density[1] - tier.density[0]) * rng.float();
    const cells = new Int8Array(width * height);
    for (let i = 0; i < cells.length; i++) cells[i] = rng.chance(density) ? FILLED : EMPTY;
    const { rows, cols } = cluesOf(cells, width, height);
    const puzzle = makePuzzle(width, height, rows, cols);
    if (lineSolve(puzzle, new Int8Array(width * height)).status === 'solved') continue;
    return { files: { 'puzzle.txt': puzzleText(puzzle) }, key: { width, height } };
  }
  throw new Error('instance ' + index + ': no grid that line solving leaves unsolved in ' + ATTEMPTS + ' grids');
}
