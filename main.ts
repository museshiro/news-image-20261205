// THE WORLD — Saturday 5 December 2026 (news-image-20261205).
// Node 22, standard library only. The entry image is the entry.png beside
// this file; the program copies it byte for byte to /output/entry.png.
// Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);

// Read the image's own header so a bad file is reported, not silently copied.
const head = readFileSync(src);
const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (head.length < 24 || !pngMagic.every((v, i) => head[i] === v)) {
  throw new Error('entry.png is not a PNG');
}
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}
if (head.length > 1048576) {
  throw new Error(`entry.png is ${head.length} bytes, over the 1 MiB cap`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));
