#!/usr/bin/env node
/**
 * Automated Engineering QA Gate for edu-live-studio HTML artifacts.
 *
 * Checks:
 *  1. Zero console.error / pageerror / failed local resource loads
 *  2. Supports both http(s):// URLs and offline file:// HTML paths
 *  3. Verifies primary <canvas> or <svg> has non-zero layout bounds
 *  4. Smoke-tests visible interactive buttons and range sliders
 *  5. Captures desktop (1440x900) and mobile (390x844) screenshots for visual audit
 *
 * Usage:
 *   node qa_gate.js <path/to/index.html | http://...> [--out /tmp/edu_live_qa]
 */

const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

function loadPlaywright() {
  for (const mod of ['playwright', 'playwright-core']) {
    try {
      return require(mod);
    } catch {
      // try next
    }
  }
  console.error('ERROR: Neither playwright nor playwright-core is installed.');
  process.exit(2);
}

async function main() {
  const args = process.argv.slice(2);
  const target = args.find((a) => !a.startsWith('--'));
  const outIdx = args.indexOf('--out');
  const outDir = outIdx >= 0 && args[outIdx + 1] ? args[outIdx + 1] : '/tmp/edu_live_qa';

  if (!target) {
    console.error('Usage: node qa_gate.js <html-path-or-url> [--out /tmp/edu_live_qa]');
    process.exit(1);
  }

  const url = /^https?:\/\//i.test(target) ? target : pathToFileURL(path.resolve(target)).href;
  fs.mkdirSync(outDir, { recursive: true });

  const pw = loadPlaywright();
  const browser = await pw.chromium.launch({
    headless: true,
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl'],
  });

  const problems = [];
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();

  page.on('pageerror', (err) => problems.push(`[pageerror] ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') problems.push(`[console.error] ${msg.text()}`);
  });
  page.on('requestfailed', (req) => {
    problems.push(`[requestfailed] ${req.url()} (${req.failure()?.errorText || 'unknown'})`);
  });

  await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(1200);

  const surface = await page.evaluate(() => {
    const els = [...document.querySelectorAll('canvas, svg')];
    const visible = els
      .map((el) => {
        const r = el.getBoundingClientRect();
        return { tag: el.tagName.toLowerCase(), w: Math.round(r.width), h: Math.round(r.height) };
      })
      .filter((r) => r.w >= 40 && r.h >= 40);
    return { count: els.length, visible };
  });

  if (surface.visible.length === 0) {
    problems.push('[visual] No visible <canvas> or <svg> >= 40x40px found on initial render.');
  }

  const desktopShot = path.join(outDir, 'desktop.png');
  await page.screenshot({ path: desktopShot, fullPage: false });

  const interactionReport = await page.evaluate(() => {
    const clicked = [];
    const btns = [...document.querySelectorAll('button')].filter((b) => {
      const r = b.getBoundingClientRect();
      return !b.disabled && r.width > 0 && r.height > 0;
    });
    for (const b of btns.slice(0, 5)) {
      b.click();
      clicked.push((b.textContent || b.getAttribute('aria-label') || 'button').trim().slice(0, 30));
    }
    const sliders = [...document.querySelectorAll('input[type="range"]')].filter((s) => {
      const r = s.getBoundingClientRect();
      return !s.disabled && r.width > 0 && r.height > 0;
    });
    for (const s of sliders.slice(0, 3)) {
      const min = parseFloat(s.min || '0');
      const max = parseFloat(s.max || '100');
      s.value = String((min + max) / 2);
      s.dispatchEvent(new Event('input', { bubbles: true }));
      s.dispatchEvent(new Event('change', { bubbles: true }));
    }
    return { buttonsTested: clicked, slidersTested: Math.min(3, sliders.length) };
  });

  await page.waitForTimeout(600);
  const afterInteractShot = path.join(outDir, 'desktop_after_interact.png');
  await page.screenshot({ path: afterInteractShot, fullPage: false });

  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(500);
  const mobileShot = path.join(outDir, 'mobile.png');
  await page.screenshot({ path: mobileShot, fullPage: false });

  await browser.close();

  const summary = {
    url,
    surface,
    interactionReport,
    screenshots: [desktopShot, afterInteractShot, mobileShot],
    problems,
  };
  console.log(JSON.stringify(summary, null, 2));

  if (problems.length > 0) {
    process.exit(1);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
