// Bundles entry.ts with the Text3D Studio sources.
// Usage: node build.mjs /path/to/text3d-studio
import { build } from 'esbuild';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const studio = path.resolve(process.argv[2] ?? process.env.TEXT3D_STUDIO ?? '');
if (!studio) throw new Error('give the path to text3d-studio');

await build({
  entryPoints: [path.join(here, 'entry.ts')],
  bundle: true,
  format: 'iife',
  target: 'chrome120',
  outfile: path.join(here, 'dist', 't3d.js'),
  alias: { '@': path.join(studio, 'src') },
  nodePaths: [path.join(studio, 'node_modules')],
  logLevel: 'warning',
});
console.log('built', path.join(here, 'dist', 't3d.js'));
