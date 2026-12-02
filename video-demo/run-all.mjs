// One-command pipeline: preflight → cards → recording → FFmpeg export → verify.

import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const scripts = ['verify.mjs', 'make-cards.mjs', 'record.mjs', 'assemble.mjs', 'verify-video.mjs'];

for (const script of scripts) {
  console.log(`\n===== ${script} =====`);
  const result = spawnSync(process.execPath, [path.join(ROOT, script)], {
    stdio: 'inherit',
    windowsHide: true,
    cwd: ROOT
  });
  if (result.status !== 0) {
    console.error(`\nPipeline stopped at ${script} (exit ${result.status}).`);
    process.exit(result.status || 1);
  }
}

console.log('\nPipeline complete: PolicyPro_Demo.mp4 generated and verified.');
