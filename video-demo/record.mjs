// Records a real, scripted walkthrough of the PUBLIC PolicyPro deployment.
// Uses a fresh browser context with Playwright video recording at 1920x1080.
// No credentials are typed: the public "Use demo account" button is used.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
const BASE_URL = process.env.POLICYPRO_URL || cfg.baseUrl;
const RAW = path.join(ROOT, 'raw');
const STILLS = path.join(RAW, 'stills');
fs.mkdirSync(STILLS, { recursive: true });

if (!BASE_URL) {
  console.error('ERROR: Set POLICYPRO_URL or config.json -> baseUrl first.');
  process.exit(2);
}

function loadChromium() {
  for (const candidate of [process.env.PLAYWRIGHT_MODULE, 'playwright', cfg.patchrightPath].filter(Boolean)) {
    try {
      const mod = require(candidate);
      if (mod.chromium) return mod.chromium;
    } catch { /* try next */ }
  }
  throw new Error('Neither playwright nor the installed patchright fork could be loaded.');
}

const chromium = loadChromium();
const browser = await chromium.launch({
  headless: true,
  ...(fs.existsSync(cfg.chromiumPath) ? { executablePath: cfg.chromiumPath } : {})
});
const context = await browser.newContext({
  viewport: { width: cfg.width, height: cfg.height },
  deviceScaleFactor: 1,
  recordVideo: { dir: RAW, size: { width: cfg.width, height: cfg.height } },
  acceptDownloads: true,
  colorScheme: 'light'
});
const page = await context.newPage();
const video = page.video();
const log = { baseUrl: BASE_URL, startedAt: new Date().toISOString(), steps: [], failures: [] };
const short = cfg.shortPauseMs;
const pauseMs = cfg.pauseMs;
const long = cfg.longPauseMs;

const pause = (ms) => page.waitForTimeout(ms);

async function overlay() {
  if (!cfg.captions) return;
  await page.evaluate(() => {
    if (!document.getElementById('demo-caption')) {
      const el = document.createElement('div');
      el.id = 'demo-caption';
      el.style.cssText = 'position:fixed;left:28px;bottom:26px;z-index:2147483647;' +
        'max-width:900px;padding:13px 22px;border-radius:10px;' +
        'background:rgba(8,20,32,.86);color:#fff;font:600 20px/1.4 "Segoe UI",Arial,sans-serif;' +
        'border-left:4px solid #34d399;box-shadow:0 8px 26px rgba(0,0,0,.28);pointer-events:none;' +
        'backdrop-filter:blur(6px);';
      document.body.appendChild(el);
    }
    if (!document.getElementById('demo-badge')) {
      const badge = document.createElement('div');
      badge.id = 'demo-badge';
      badge.style.cssText = 'position:fixed;right:28px;bottom:26px;z-index:2147483647;' +
        'padding:9px 15px;border-radius:999px;background:rgba(5,150,105,.94);color:#fff;' +
        'font:700 14px/1 "Segoe UI",Arial,sans-serif;letter-spacing:.04em;pointer-events:none;';
      badge.textContent = '●  PolicyPro — Live Demonstration';
      document.body.appendChild(badge);
    }
  });
}

async function caption(text) {
  if (!cfg.captions) return;
  await page.evaluate((t) => {
    const el = document.getElementById('demo-caption');
    if (el) el.textContent = t;
  }, text);
}

async function step(name, captionText, fn, hold = pauseMs) {
  try {
    await caption(captionText);
    await fn();
    await pause(hold);
    await page.screenshot({ path: path.join(STILLS, `${String(log.steps.length + 1).padStart(2, '0')}-${name}.png`) });
    log.steps.push({ name, ok: true });
    console.log(`✓ ${name}`);
  } catch (error) {
    log.steps.push({ name, ok: false, error: error.message });
    log.failures.push({ name, error: error.message });
    console.error(`✗ ${name}: ${error.message}`);
    throw error;
  }
}

const gotoHash = async (hash) => {
  await page.evaluate((h) => { location.hash = h; }, hash);
  await page.waitForTimeout(450);
};

const clickNav = async (label) => {
  await page.locator(`a.side-link[href="#/${label}"]`).first().click();
  await page.waitForTimeout(450);
};

try {
  // ---------------------------------------------------------------- preflight
  await step('00-public-access', 'Verifying the public deployment is reachable', async () => {
    const res = await page.goto(BASE_URL, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await overlay();
    const url = page.url();
    const text = await page.locator('body').innerText();
    if (/vercel\.com\/(login|sso-api)/.test(url) || /Log in to Vercel/i.test(text)) {
      throw new Error('Deployment is behind authentication; recording aborted.');
    }
    if (!/PolicyPro|Sign in/i.test(text)) throw new Error('PolicyPro content not found.');
    if (res && res.status() >= 400) throw new Error(`HTTP ${res.status()}`);
  }, short);

  // ------------------------------------------------------------------ sign in
  await step('01-sign-in', 'Signing in with the public demo account', async () => {
    await page.locator('[data-action="demo-login"]').click();
    await page.locator('.stats-grid').waitFor({ timeout: 15000 });
  }, short);

  // ----------------------------------------------------------------- dashboard
  await step('02-dashboard', 'Dashboard — all figures derived from stored records', async () => {
    const stats = await page.locator('.stat-card .stat-value').allInnerTexts();
    log.dashboardStats = stats;
    if (stats.length !== 4) throw new Error(`Expected 4 dashboard cards, found ${stats.length}`);
  }, 12000);

  // -------------------------------------------------------------- policy list
  await step('03-policy-list', 'Policy register — search, filters and sorting', async () => {
    await clickNav('policies');
    await page.locator('#policy-results tbody tr').first().waitFor({ timeout: 10000 });
  }, 10000);
  await step('04-search', 'Search by policyholder name', async () => {
    await page.fill('#policy-search', 'Sharma');
    await page.waitForTimeout(500);
    const rows = await page.locator('#policy-results tbody tr').count();
    if (rows < 1) throw new Error('Search returned no rows for "Sharma".');
  }, pauseMs);
  await step('05-filters', 'Status filter and premium sorting', async () => {
    await page.fill('#policy-search', '');
    await page.selectOption('#policy-status', 'Active');
    await page.waitForTimeout(400);
    await page.selectOption('#policy-sort', 'premium');
    await page.waitForTimeout(400);
    await page.locator('[data-action="clear-filters"]').click();
    await page.waitForTimeout(400);
  }, pauseMs);

  // ----------------------------------------------------------- policy creation
  await step('06-create-form', 'Policy creation — structured, validated form', async () => {
    await page.locator('.topbar-new').click();
    await page.locator('form[data-form="policy"]').waitFor({ timeout: 10000 });
    const due = new Date();
    due.setDate(due.getDate() + 30);
    await page.selectOption('#type', 'Auto');
    await page.selectOption('#status', 'Active');
    await page.fill('#holderName', 'Jordan Ellis');
    await page.fill('#holderEmail', 'jordan.ellis@example.com');
    await page.fill('#holderPhone', '+1 415 555 0142');
    await page.fill('#holderAddress', '88 Harbor View, San Francisco, CA');
    await page.fill('#sumAssured', '85000');
    await page.fill('#deductible', '1000');
    await page.fill('#amount', '720');
    await page.selectOption('#frequency', 'Annual');
    await page.selectOption('#premiumStatus', 'Paid');
    await page.fill('#dueDate', due.toISOString().slice(0, 10));
    await page.fill('#addons', 'Roadside assistance, Rental reimbursement');
    await page.fill('#description', 'Comprehensive cover for a 2023 mid-size SUV.');
    await page.fill('#notes', 'Demonstration policy created during the recorded walkthrough.');
  }, 11000);
  await step('07-create-submit', 'Saving creates a real policy number and detail page', async () => {
    await page.locator('form[data-form="policy"] button[type="submit"]').click();
    await page.locator('.policy-hero').waitFor({ timeout: 15000 });
    log.createdPolicyHash = await page.evaluate(() => location.hash);
  }, long);

  // -------------------------------------------------------------- policy detail
  await step('08-detail', 'Policy detail — cover, premium, add-ons and activity', async () => {
    const heading = await page.locator('h1').first().innerText();
    log.createdPolicyNumber = heading;
    if (!/^PP-/.test(heading)) throw new Error(`Unexpected policy number: ${heading}`);
  }, 10000);

  // --------------------------------------------------------------- endorsement
  await step('09-endorsement', 'Endorsement — approved add-on updates cover and premium', async () => {
    await page.locator('[data-action="add-endorsement"]').click();
    await page.locator('.modal form[data-modal-form]').waitFor({ timeout: 10000 });
    await page.selectOption('#modal-type', 'Add-on');
    await page.fill('#modal-premiumImpact', '80');
    await page.fill('#modal-addonName', 'Windshield cover');
    await page.selectOption('#modal-status', 'Approved');
    await page.fill('#modal-description', 'Added windshield cover after customer request.');
    await page.locator('.modal button[type="submit"]').click();
    await page.locator('.modal').waitFor({ state: 'hidden', timeout: 10000 });
  }, 10000);

  // ---------------------------------------------------------- renewals/reminder
  await step('10-renewals', 'Renewals — upcoming expirations and completed terms', async () => {
    await clickNav('renewals');
    if (await page.locator('[data-action="remind"]').count() === 0) {
      throw new Error('No renewal reminder buttons were present.');
    }
  }, 9000);
  await step('11-reminder', 'Simulated reminder is recorded (no email is sent)', async () => {
    await page.locator('[data-action="remind"]').first().click();
    await page.waitForTimeout(350);
  }, pauseMs);
  await step('12-renew', 'Renewal updates dates and premium', async () => {
    await clickNav('policies');
    await page.fill('#policy-search', 'Jordan Ellis');
    await page.waitForTimeout(450);
    await page.locator('#policy-results tbody tr a.link-strong').first().click();
    await page.locator('.policy-hero').waitFor({ timeout: 10000 });
    await page.locator('[data-action="renew"]').first().click();
    await page.locator('.modal form[data-modal-form]').waitFor({ timeout: 10000 });
    await page.locator('.modal button[type="submit"]').click();
    await page.locator('.modal').waitFor({ state: 'hidden', timeout: 10000 });
  }, long);

  // -------------------------------------------------------------- cancellation
  await step('13-cancellation', 'Cancellation — reason and effective date update status', async () => {
    await page.locator('.danger-zone [data-action="cancel"]').click();
    await page.locator('.modal form[data-modal-form]').waitFor({ timeout: 10000 });
    await page.selectOption('#modal-reason', 'Customer request');
    await page.fill('#modal-note', 'Customer sold the vehicle and requested cancellation.');
    await page.locator('.modal button[type="submit"]').click();
    await page.locator('.modal').waitFor({ state: 'hidden', timeout: 10000 });
  }, long);

  // ----------------------------------------------------------- premium tracking
  await step('14-premiums', 'Premium tracking — ledger, billing status and payments', async () => {
    await clickNav('premiums');
    await page.locator('[data-action="pay-one"]').first().waitFor({ timeout: 10000 });
  }, 9000);
  await step('15-payment', 'Recording a simulated payment updates the ledger', async () => {
    await page.locator('[data-action="pay-one"]').first().click();
    await page.locator('.modal form[data-modal-form]').waitFor({ timeout: 10000 });
    await page.fill('#modal-amount', '640');
    await page.selectOption('#modal-method', 'Card');
    await page.selectOption('#modal-status', 'Paid');
    await page.fill('#modal-note', 'Demo payment captured in the ledger.');
    await page.locator('.modal button[type="submit"]').click();
    await page.locator('.modal').waitFor({ state: 'hidden', timeout: 10000 });
  }, long);

  // -------------------------------------------------------------------- reports
  await step('16-reports', 'Reports — policy register, renewals and premiums', async () => {
    await clickNav('reports');
    await page.locator('#report-content .report-table').waitFor({ timeout: 10000 });
  }, 10000);
  await step('17-report-tabs', 'Switching between the three report types', async () => {
    await page.locator('[data-tab="renewal"]').click();
    await page.waitForTimeout(400);
    await page.locator('[data-tab="premium"]').click();
    await page.waitForTimeout(400);
  }, pauseMs);
  await step('18-csv-export', 'CSV export downloads a real report file', async () => {
    const [download] = await Promise.all([
      page.waitForEvent('download', { timeout: 10000 }),
      page.locator('#report-content [data-action="export"]').click()
    ]);
    log.csvDownload = download.suggestedFilename();
  }, pauseMs);

  // ------------------------------------------------------------------ dark mode
  await step('19-dark-mode', 'Dark mode — applied instantly and saved locally', async () => {
    await page.locator('[data-shell="theme-toggle"]').click();
    await page.waitForTimeout(350);
    await clickNav('appearance');
    const pressed = await page.locator('button[data-action="set-theme"][data-theme="dark"]').getAttribute('aria-pressed');
    if (pressed !== 'true') throw new Error('Dark theme was not stored as selected.');
  }, long);
  await step('20-theme-back', 'Returning to the light theme preference', async () => {
    await page.locator('button[data-action="set-theme"][data-theme="light"]').click();
    await page.waitForTimeout(350);
  }, short);

  // ----------------------------------------------------------- mobile responsive
  await step('21-mobile-dashboard', 'Mobile 390px — compact header and stacked metrics', async () => {
    await page.setViewportSize({ width: 390, height: 844 });
    await gotoHash('#/dashboard');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    if (overflow) throw new Error('Horizontal page overflow at 390px.');
  }, 10000);
  await step('22-mobile-drawer', 'Mobile navigation drawer opens and closes', async () => {
    await page.locator('[data-shell="toggle-sidebar"]').click();
    await page.waitForTimeout(400);
    const open = await page.evaluate(() => document.getElementById('sidebar').classList.contains('is-open'));
    if (!open) throw new Error('Drawer did not open.');
    await page.locator('[data-shell="close-sidebar"]').click();
    await page.waitForTimeout(300);
  }, pauseMs);
  await step('23-mobile-policies', 'Mobile policy register — table becomes labelled cards', async () => {
    await page.locator('[data-shell="toggle-sidebar"]').click();
    await page.waitForTimeout(350);
    await page.locator('a.side-link[href="#/policies"]').first().click();
    await page.waitForTimeout(500);
  }, 10000);
  await step('24-mobile-form', 'Mobile form — full-width controls and touch targets', async () => {
    await page.locator('#view .page-actions a[href="#/policies/new"]').click();
    await page.locator('form[data-form="policy"]').waitFor({ timeout: 10000 });
  }, long);

  await caption('Recording complete');
  await pause(600);
} catch (error) {
  console.error('\nRECORDING FAILED:', error.message);
  process.exitCode = 1;
} finally {
  log.finishedAt = new Date().toISOString();
  fs.writeFileSync(path.join(RAW, 'recording-log.json'), JSON.stringify(log, null, 2));
  await context.close();
  const recordedPath = await video.path();
  if (recordedPath && fs.existsSync(recordedPath)) {
    const target = path.join(RAW, 'recording.webm');
    fs.copyFileSync(recordedPath, target);
    console.log(`\nRaw video saved: ${target} (${(fs.statSync(target).size / 1048576).toFixed(1)} MB)`);
  } else {
    console.error('ERROR: Playwright did not produce a video file.');
    process.exitCode = 1;
  }
  await browser.close();
  console.log(`Steps: ${log.steps.filter((s) => s.ok).length} passed, ${log.failures.length} failed.`);
}
