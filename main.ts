// News-image entry for Friday 4 December 2026: the poster is entry.png
// beside this file, drawn by build_poster.py in this session from news
// first reported on 4 December 2026 (see sources.txt). The program just
// copies it to the output directory the grader provides.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);

// Gate limits from the competition rules: at most 1 MiB, at most 1024x1024.
const bytes = statSync(src).size;
const head = readFileSync(src).subarray(0, 24);
const isPng = head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47;
const width = isPng ? head.readUInt32BE(16) : 0;
const height = isPng ? head.readUInt32BE(20) : 0;
if (!isPng) throw new Error('entry.png is not a PNG file');
if (bytes > 1048576) throw new Error(`entry.png is ${bytes} bytes, over the 1 MiB cap`);
if (width > 1024 || height > 1024) throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
// The gate also refuses a truncated PNG, so confirm the file ends with
// a whole IEND chunk before copying it out.
const tail = readFileSync(src).subarray(bytes - 12);
const iend = Buffer.from([0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44]);
if (!tail.subarray(0, 8).equals(iend)) throw new Error('entry.png has no IEND chunk: file looks truncated');

copyFileSync(src, join(outDir, 'entry.png'));
// The program is deterministic by construction: it copies one fixed file
// and nothing else, so two runs always write the same bytes.
const written = statSync(join(outDir, 'entry.png')).size;
if (written !== bytes) throw new Error(`copied ${written} bytes, expected ${bytes}`);
console.log(`copied entry.png (${bytes} bytes, ${width}x${height}) to ${outDir}`);
