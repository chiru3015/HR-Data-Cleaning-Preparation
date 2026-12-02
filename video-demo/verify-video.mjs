// Confirms the exported MP4 is a valid, fully decodable 1080p H.264 file
// with a plausible demonstration duration. Extracts a frame for visual check.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
const file = path.join(ROOT, 'PolicyPro_Demo.mp4');

if (!fs.existsSync(file)) {
  console.error('ERROR: PolicyPro_Demo.mp4 does not exist.');
  process.exit(2);
}

function run(command, args) {
  const r = spawnSync(command, args, { encoding: 'utf8', windowsHide: true });
  return { status: r.status, stdout: r.stdout || '', stderr: r.stderr || '' };
}

const probe = run('ffprobe', [
  '-v', 'error', '-select_streams', 'v:0',
  '-show_entries', 'stream=codec_name,width,height,r_frame_rate,duration,nb_frames',
  '-show_entries', 'format=duration,size,format_name',
  '-of', 'json', file
]);
if (probe.status !== 0) {
  console.error('ERROR: ffprobe could not read the file.', probe.stderr);
  process.exit(1);
}
const info = JSON.parse(probe.stdout);
const stream = info.streams?.[0] || {};
const duration = Number(info.format?.duration || stream.duration || 0);
const problems = [];

console.log(`Codec      ${stream.codec_name}`);
console.log(`Resolution ${stream.width}x${stream.height}`);
console.log(`Frame rate ${stream.r_frame_rate}`);
console.log(`Duration   ${duration.toFixed(1)}s (${Math.floor(duration / 60)}m ${Math.round(duration % 60)}s)`);
console.log(`Size       ${(Number(info.format?.size || 0) / 1048576).toFixed(1)} MB`);

if (stream.codec_name !== 'h264') problems.push('Not H.264.');
if (stream.width !== cfg.width || stream.height !== cfg.height) problems.push('Not 1080p.');
if (duration < 180 || duration > 300) problems.push('Duration is outside the 3–5 minute target.');

// Full decode check: proves the file actually plays end to end.
const decode = run('ffmpeg', ['-v', 'error', '-i', file, '-f', 'null', '-']);
if (decode.status !== 0) problems.push(`Full decode failed: ${decode.stderr.trim().slice(0, 300)}`);

// Extract a representative frame for a human visual check.
const frame = path.join(ROOT, 'raw', 'final-check-frame.png');
const snap = run('ffmpeg', ['-y', '-v', 'error', '-ss', String(Math.min(60, duration / 2)), '-i', file, '-frames:v', '1', frame]);
if (snap.status !== 0 || !fs.existsSync(frame)) problems.push('Could not extract a verification frame.');

if (problems.length) {
  console.error('\nVIDEO VERIFICATION FAILED:');
  problems.forEach((p) => console.error(` - ${p}`));
  process.exit(1);
}

console.log('\nVIDEO VERIFICATION PASSED — MP4 plays end to end at 1080p.');
console.log(`Visual check frame: ${frame}`);
