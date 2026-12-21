// Renderiza fotogramas sueltos para revisar: node tools/stills.mjs outdir scale t1 t2 ...
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'node:fs';
import path from 'node:path';
import { serve } from './server.mjs';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [outDir, scale, ...times] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const srv = await serve(root); const port = srv.address().port;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
page.on('console', (m) => console.log('[page]', m.text()));
page.on('pageerror', (e) => console.log('[error]', e.message));
await page.goto(`http://127.0.0.1:${port}/?scale=${scale}&${process.env.Q || ''}`);
await page.waitForFunction('window.ready === true', null, { timeout: 120000 });
const cams = process.env.CAMS ? JSON.parse(process.env.CAMS) : null;
for (const [ix, t] of times.entries()) {
  const t0 = Date.now();
  const url = await page.evaluate((a) => window.renderFrame(a.t, 0.9, a.cam), { t: parseFloat(t), cam: cams ? cams[ix] : undefined });
  fs.writeFileSync(path.join(outDir, `${String(ix).padStart(2, '0')}_t${t}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
  console.log('t', t, Date.now() - t0, 'ms');
}
await browser.close(); srv.close();
