import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = '/Volumes/workspace/ai/物理学';
const OUT_DIR = path.join(ROOT, '3D打印版-供弹可发射改装版');
const WEB_DIR = path.join(ROOT, 'src_print_functional', 'web');
const QA_DIR = path.join(ROOT, '.qa', 'print_functional');

const code = (await build({
  entryPoints: [path.join(WEB_DIR, 'viewer_functional.js')],
  platform: 'browser',
  bundle: true,
  minify: true,
  write: false,
  format: 'iife',
  target: 'es2021',
  nodePaths: [path.join(ROOT, 'node_modules')],
})).outputFiles[0].text;

const glbPath = path.join(OUT_DIR, '弹弓与弹夹-8mm供弹改装版.glb');
const glbBuf = fs.readFileSync(glbPath);

// Use cutaway preview image (fallback poster if WebGL unavailable)
const fallbackPath = path.join(QA_DIR, 'anim_preview', 'preview_f434.png');
const fallbackBuf = fs.readFileSync(fallbackPath);

const html = fs.readFileSync(path.join(WEB_DIR, 'shell_functional.html'), 'utf8')
  .replace('__MODEL__', glbBuf.toString('base64'))
  .replace('__POSTER__', fallbackBuf.toString('base64'))
  .replace('__APP__', () => code.replaceAll('</script', '<\\/script'))
  .concat('\n<!-- Three.js\n' + fs.readFileSync(path.join(ROOT, 'node_modules', 'three', 'LICENSE'), 'utf8') + '-->\n');

const outHtml = path.join(OUT_DIR, '弹弓与弹夹-8mm供弹互动演示.html');
fs.writeFileSync(outHtml, html, 'utf8');
console.log('BUILT OFFLINE INTERACTIVE 3D HTML:', outHtml, fs.statSync(outHtml).size, 'bytes');
