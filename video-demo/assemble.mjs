// Uses FFmpeg to join the title card, the real Playwright recording and the
// closing card into a 1080p H.264 MP4 (PolicyPro_Demo.mp4).

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
const raw = path.join(ROOT, 'raw', 'recording.webm');
const title = path.join(ROOT, 'cards', 'title.png');
const closing = path.join(ROOT, 'cards', 'closing.png');
const output = path.join(ROOT, 'PolicyPro_Demo.mp4');

for (const [label, file] of [['recording', raw], ['title card', title], ['closing card', closing]]) {
  if (!fs.existsSync(file)) {
    console.error(`ERROR: Missing ${label}: ${file}`);
    process.exit(2);
  }
}

const W = cfg.width;
const H = cfg.height;
const FPS = cfg.fps;
const T = Number(cfg.titleSeconds);
const C = Number(cfg.closingSeconds);

const norm = (idx) => `[${idx}:v]scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=${FPS},format=yuv420p`;
const filter = [
  `${norm(0)},fade=t=in:st=0:d=0.6,fade=t=out:st=${(T - 0.6).toFixed(2)}:d=0.6[v0]`,
  `${norm(1)}[v1]`,
  `${norm(2)},fade=t=in:st=0:d=0.6,fade=t=out:st=${(C - 0.6).toFixed(2)}:d=0.6[v2]`,
  '[v0][v1][v2]concat=n=3:v=1:a=0[out]'
].join(';');

const args = [
  '-y', '-hide_banner', '-loglevel', 'warning',
  '-loop', '1', '-framerate', String(FPS), '-t', String(T), '-i', title,
  '-i', raw,
  '-loop', '1', '-framerate', String(FPS), '-t', String(C), '-i', closing,
  '-filter_complex', filter,
  '-map', '[out]', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
  '-pix_fmt', 'yuv420p', '-r', String(FPS), '-movflags', '+faststart',
  '-map_metadata', '-1', output
];

console.log('Running FFmpeg…');
const result = spawnSync('ffmpeg', args, { stdio: 'inherit', windowsHide: true });
if (result.status !== 0) {
  console.error(`ERROR: ffmpeg exited with code ${result.status}`);
  process.exit(1);
}
console.log(`\nCreated ${output} (${(fs.statSync(output).size / 1048576).toFixed(1)} MB)`);
