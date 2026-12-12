// Build a double-clickable copy with no network, module server or CDN dependency.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { monsterList } from '../avatar/monsters.js';

const { build } = createRequire(import.meta.url)('esbuild');
const root = new URL('../', import.meta.url);
const text = name => readFileSync(new URL(name, root), 'utf8');
const base64 = name => readFileSync(new URL(name, root)).toString('base64');
const html = text('office/index.html');
const boot = html.match(/<script>([\s\S]+?)<\/script>/)[1];
const files = Object.fromEntries(monsterList.flatMap(({id})=>[id,'small/'+id]).map(id=>[id,base64('3d/models/'+id+'.glb')]));
const result = await build({
  stdin: { contents: boot, resolveDir: fileURLToPath(new URL('office/',root)) },
  bundle: true, format: 'iife', write: false, minify: true, target: 'es2021',
  plugins: [{
    name:'embedded-models',
    setup(builder) {
      builder.onLoad({filter:/[/\\]3d[/\\]model-source\.js$/}, () => ({
        contents: `
          const files = ${JSON.stringify(files)};
          export function loadModel(loader, id) {
            const data = atob(files[id]);
            const bytes = new Uint8Array(data.length);
            for (let i=0; i<data.length; i++) bytes[i]=data.charCodeAt(i);
            return loader.parseAsync(bytes.buffer,'');
          }`,
      }));
    },
  }],
});
const css = (text('styles.css')+'\n'+text('office/office.css')).replace(
  /url\('\.\/(fonts\/[\w-]+\.woff2)'\)/g, (_,file) => 'url(data:font/woff2;base64,'+base64(file)+')');
const licenses = ['LICENSE','3d/vendor/THREE-LICENSE.txt','fonts/bricolage-grotesque-OFL.txt',
  'fonts/dm-sans-OFL.txt','fonts/young-serif-OFL.txt'].map(text).join('\n');
const standalone = html
  .replace(/<link rel="icon"[\s\S]*?<\/head>/, () =>
    '<link rel="icon" href="data:image/png;base64,'+base64('favicon.png')+'">\n'+
    '<style>/*\n'+licenses+'\n*/\n'+css+'</style>\n</head>')
  .replace('class="brand" href="../"', 'class="brand" href=""')
  .replace(/<nav[\s\S]*?<\/nav>/,'<div></div>')
  .replace(boot, () => result.outputFiles[0].text.replace(/[ \t]+$/gm, '').replace(/^ +(?=\t)/gm, ''));
writeFileSync(new URL('downloads/monster-office-workroom.html',root),standalone);
