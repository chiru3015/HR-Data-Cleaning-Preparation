// Renders the opening and closing cards as 1920x1080 PNGs using Playwright.
// These are video-production assets only; they are not part of the web app.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
const OUT = path.join(ROOT, 'cards');
fs.mkdirSync(OUT, { recursive: true });

function loadChromium() {
  for (const candidate of [process.env.PLAYWRIGHT_MODULE, 'playwright', cfg.patchrightPath].filter(Boolean)) {
    try {
      const mod = require(candidate);
      if (mod.chromium) return mod.chromium;
    } catch { /* try next */ }
  }
  throw new Error('Neither playwright nor the installed patchright fork could be loaded.');
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const shield = `<svg width="96" height="96" viewBox="0 0 24 24" fill="none" stroke="#D1FAE5" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>`;

const baseCss = `
  * { box-sizing: border-box; }
  html, body { margin:0; padding:0; width:${cfg.width}px; height:${cfg.height}px; overflow:hidden; }
  body { font-family:'Segoe UI', 'Helvetica Neue', Arial, sans-serif; }
  .wrap { position:relative; width:100%; height:100%; display:flex; flex-direction:column;
          align-items:center; justify-content:center; text-align:center; color:#fff; }
  .grid { position:absolute; inset:0; opacity:.10;
          background-image:linear-gradient(rgba(255,255,255,.5) 1px, transparent 1px),
                           linear-gradient(90deg, rgba(255,255,255,.5) 1px, transparent 1px);
          background-size:72px 72px; }
  .glow { position:absolute; width:900px; height:900px; border-radius:50%;
          border:1px solid rgba(255,255,255,.10); top:-430px; right:-280px;
          box-shadow:0 0 0 110px rgba(255,255,255,.025), 0 0 0 220px rgba(255,255,255,.018); }
  .content { position:relative; z-index:1; }
  .kicker { font-size:19px; font-weight:700; letter-spacing:.32em; text-transform:uppercase;
            color:#A7F3D0; margin-bottom:26px; }
  h1 { font-size:72px; line-height:1.12; letter-spacing:-.035em; font-weight:700;
       margin:0 auto; max-width:1450px; }
  .rule { width:120px; height:4px; border-radius:4px; background:#A7F3D0; margin:34px auto 28px; }
  .sub { font-size:24px; color:#D1FAE5; font-weight:500; letter-spacing:.01em; }
  .foot { position:absolute; bottom:52px; font-size:17px; color:rgba(255,255,255,.65); letter-spacing:.06em; }
  .badge { display:inline-flex; align-items:center; gap:12px; margin-bottom:32px;
           padding:14px 26px; border-radius:999px; background:rgba(255,255,255,.10);
           border:1px solid rgba(255,255,255,.18); font-size:18px; font-weight:600; letter-spacing:.05em; }
`;

const titleHtml = `<!doctype html><html><head><meta charset="utf-8"><style>
  ${baseCss}
  body { background:linear-gradient(145deg,#064e3b 0%,#047857 46%,#059669 100%); }
</style></head><body><div class="wrap"><div class="grid"></div><div class="glow"></div>
  <div class="content">
    <div class="content-badge">${shield}</div>
    <div class="kicker">Data Alcott Systems · Internship Demonstration</div>
    <h1>${esc(cfg.title)}</h1>
    <div class="rule"></div>
    <div class="sub">Task ID: ${esc(cfg.taskId)} &nbsp;·&nbsp; Student Code: ${esc(cfg.studentCode)}</div>
  </div>
  <div class="foot">A complete walkthrough of the working application</div>
</div></body></html>`;

const closingHtml = `<!doctype html><html><head><meta charset="utf-8"><style>
  ${baseCss}
  body { background:radial-gradient(circle at 50% 18%, #12324a 0%, #0b1220 58%, #070d18 100%); }
  h1 { font-size:62px; }
  .accent { color:#34D399; }
</style></head><body><div class="wrap"><div class="grid"></div><div class="glow"></div>
  <div class="content">
    <div class="kicker">End of demonstration</div>
    <h1>Developed by <span class="accent">${esc(cfg.developer)}</span></h1>
    <div class="rule"></div>
    <div class="sub">Task ID: ${esc(cfg.taskId)}</div>
    <div class="sub" style="margin-top:10px">Student Code: ${esc(cfg.studentCode)}</div>
  </div>
  <div class="foot">PolicyPro · Insurance Policy Management System</div>
</div></body></html>`;

const chromium = loadChromium();
const browser = await chromium.launch({
  headless: true,
  ...(fs.existsSync(cfg.chromiumPath) ? { executablePath: cfg.chromiumPath } : {})
});
const page = await browser.newPage({ viewport: { width: cfg.width, height: cfg.height }, deviceScaleFactor: 1 });

for (const [name, html] of [['title', titleHtml], ['closing', closingHtml]]) {
  await page.setContent(html, { waitUntil: 'load' });
  const file = path.join(OUT, `${name}.png`);
  await page.screenshot({ path: file });
  console.log(`Created ${file}`);
}

await browser.close();
