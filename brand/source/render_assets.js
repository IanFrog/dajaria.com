// Renders PNG versions of the brand assets (engraved emblem) with headless Chromium (Playwright).
// Usage (from brand/source):  node render_assets.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const A = path.resolve(__dirname, '../../assets');
(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ deviceScaleFactor: 1 });
  const tmpDir = path.join(__dirname, 'tmp'); fs.mkdirSync(tmpDir, { recursive: true });
  async function renderSvg(file, out, w, h, transparent = true) {
    const tmp = path.join(tmpDir, 'r.html');
    fs.writeFileSync(tmp, `<html><body style="margin:0;background:transparent"><img src="file://${path.join(A, file)}" style="display:block;width:${w}px;height:${h}px"></body></html>`);
    await page.setViewportSize({ width: w, height: h });
    await page.goto('file://' + tmp);
    await page.waitForFunction(() => { const i = document.querySelector('img'); return i.complete && i.naturalWidth > 0; });
    await page.screenshot({ path: out, omitBackground: transparent, clip: { x: 0, y: 0, width: w, height: h } });
  }
  const svgSize = f => { const m = fs.readFileSync(path.join(A, f), 'utf8').match(/viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"/); return [+m[1], +m[2]]; };
  const [lw, lh] = svgSize('logo.svg');
  const W = 2400, H = Math.round(W * lh / lw);
  await renderSvg('logo.svg', path.join(A, 'logo.png'), W, H);
  await renderSvg('logo-white.svg', path.join(A, 'logo-white.png'), W, H);
  await renderSvg('logo-black.svg', path.join(A, 'logo-black.png'), W, H);
  await renderSvg('emblem-L.svg', path.join(A, 'emblem.png'), 1024, 1024);
  await renderSvg('emblem-L-white.svg', path.join(A, 'emblem-white.png'), 1024, 1024);
  await renderSvg('app-icon.svg', path.join(A, 'apple-touch-icon.png'), 180, 180, false);
  await renderSvg('app-icon.svg', path.join(A, 'icon-192.png'), 192, 192, false);
  await renderSvg('app-icon.svg', path.join(A, 'icon-512.png'), 512, 512, false);
  for (const s of [16, 32, 48]) await renderSvg('favicon.svg', path.join(tmpDir, `fav-${s}.png`), s, s, false);
  await page.setViewportSize({ width: 1200, height: 630 });
  await page.goto('file://' + path.join(__dirname, 'og.html'));
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(A, 'og-image.png') });
  await b.close();
  console.log('png assets rendered');
})();
