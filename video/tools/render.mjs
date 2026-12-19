// Render completo: N navegadores en paralelo, cada uno con un tramo de frames -> JPG en frames/
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { serve } from './server.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const FPS = 30, workers = parseInt(process.env.WORKERS || '3'), scale = process.env.SCALE || '1';
const dur = JSON.parse(fs.readFileSync(path.join(root, (process.env.AUDIO || 'audio') + '/timeline.json'))).duration;
const total = Math.ceil(dur * FPS); const outDir = path.join(root, process.env.FRAMES || 'frames'); fs.mkdirSync(outDir, { recursive: true });
const srv = await serve(root); const port = srv.address().port; const t0 = Date.now(); let done = 0;
async function worker(w) {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage(); page.on('pageerror', (e) => console.log('[error]', e.message));
  await page.goto(`http://127.0.0.1:${port}/?scale=${scale}&${process.env.Q || ''}`); await page.waitForFunction('window.ready === true', null, { timeout: 120000 });
  for (let f = w; f < total; f += workers) {
    const file = path.join(outDir, `f${String(f).padStart(5, '0')}.jpg`);
    if (fs.existsSync(file)) { done++; continue; }
    const url = await page.evaluate((t) => window.renderFrame(t, 0.94), f / FPS);
    fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
    if (++done % 60 === 0) console.log(`${done}/${total} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  await browser.close();
}
await Promise.all([...Array(workers).keys()].map(worker));
srv.close(); console.log('listo', total, 'frames en', ((Date.now() - t0) / 1000).toFixed(0), 's');
