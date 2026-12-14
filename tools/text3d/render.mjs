// Renders Text3D Studio jobs to transparent PNG frames with headless Chromium.
// Usage: node render.mjs jobs.json outDir
//   jobs.json = [{ name, text, preset, font, weight, size, width, height, duration, fps, animations, overrides }]
// Fonts: every .ttf in ../../assets/fonts is registered under its file name (e.g. "Fredoka-Bold").
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)('playwright'); // global install (NODE_PATH) or local
const [jobsFile, outDir] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8'));
const fontDir = path.resolve(here, '../../assets/fonts');
const fonts = fs.readdirSync(fontDir).filter((f) => f.endsWith('.ttf'));

const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent('<html><body></body></html>');
for (const f of fonts) {
  const b64 = fs.readFileSync(path.join(fontDir, f)).toString('base64');
  await page.evaluate(async ([name, data]) => {
    const face = new FontFace(name, `url(data:font/ttf;base64,${data})`);
    await face.load();
    document.fonts.add(face);
  }, [f.replace('.ttf', ''), b64]);
}
await page.addScriptTag({ content: fs.readFileSync(path.join(here, 'dist', 't3d.js'), 'utf8') });

for (const job of jobs) {
  const dir = path.join(outDir, job.name);
  fs.mkdirSync(dir, { recursive: true });
  const frames = await page.evaluate((j) => window.T3D.render(j), job);
  frames.forEach((url, i) => {
    fs.writeFileSync(path.join(dir, `f_${String(i).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  });
  console.log(job.name, frames.length, 'frames ->', dir);
}
await browser.close();
