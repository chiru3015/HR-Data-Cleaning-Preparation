// Preflight: confirm the configured deployment is publicly reachable before
// any recording starts. Fails loudly on Vercel SSO / login walls.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
const BASE_URL = process.env.POLICYPRO_URL || cfg.baseUrl;

function loadChromium() {
  const candidates = [process.env.PLAYWRIGHT_MODULE, 'playwright', cfg.patchrightPath].filter(Boolean);
  for (const candidate of candidates) {
    try {
      const mod = require(candidate);
      if (mod.chromium) return mod.chromium;
    } catch { /* try next */ }
  }
  throw new Error('Neither playwright nor the installed patchright fork could be loaded.');
}

if (!BASE_URL) {
  console.error('ERROR: No URL configured. Set POLICYPRO_URL or edit config.json -> baseUrl.');
  process.exit(2);
}

const chromium = loadChromium();
const browser = await chromium.launch({
  headless: true,
  ...(fs.existsSync(cfg.chromiumPath) ? { executablePath: cfg.chromiumPath } : {})
});
const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
const page = await context.newPage();
const problems = [];

try {
  const response = await page.goto(BASE_URL, { waitUntil: 'domcontentloaded', timeout: 45000 });
  const url = page.url();
  const text = await page.locator('body').innerText().catch(() => '');

  console.log(`HTTP       ${response?.status() ?? 'n/a'}`);
  console.log(`Final URL  ${url}`);
  console.log(`Body chars ${text.length}`);

  if (/vercel\.com\/(login|sso-api)|vercel\.com\/api-auth/.test(url)) {
    problems.push('Redirected to a Vercel login/SSO page.');
  }
  if (/Log in to Vercel|Continue with Email|Continue with GitHub/i.test(text)) {
    problems.push('Page content is a Vercel login screen.');
  }
  if (!/PolicyPro|Sign in/i.test(text)) {
    problems.push('Expected PolicyPro application content was not found.');
  }
  if (response && response.status() >= 400) {
    problems.push(`HTTP status ${response.status()}.`);
  }
} catch (error) {
  problems.push(`Navigation failed: ${error.message}`);
} finally {
  await context.close();
  await browser.close();
}

if (problems.length) {
  console.error('\nPREFLIGHT FAILED — do not record:');
  problems.forEach((p) => console.error(` - ${p}`));
  process.exit(1);
}

console.log('\nPREFLIGHT PASSED — public deployment reachable without authentication.');
