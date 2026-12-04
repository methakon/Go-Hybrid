
// Minimal main.ts for make.fun Token Radar
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { buildDossier } from './vendor/makefun-board.ts';

const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

writeFileSync(join(out, 'board.json'), '[]');
writeFileSync(join(out, 'dossier.json'), buildDossier(out, { text_max_bytes: 65536, screenshots: { max: 4, max_bytes: 524288 }, dashboard: { max_files: 400, max_bytes: 4194304 } }));
console.log('Minimal Token Radar entry created.');
