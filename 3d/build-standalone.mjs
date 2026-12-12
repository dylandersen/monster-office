// Build an offline Studio with the same model controls and renderer as /3d/.
// All GLBs live in the HTML. Only the selected character is decoded.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { monsterList } from '../avatar/monsters.js';

const { build } = createRequire(import.meta.url)('esbuild');
const root = new URL('../', import.meta.url);
const text = file => readFileSync(new URL(file, root), 'utf8');
const base64 = file => readFileSync(new URL(file, root)).toString('base64');
const html = text('3d/index.html');
const boot = html.match(/<script>([\s\S]+?)<\/script>/)[1];
const models = {};
for (const { id } of monsterList) {
  for (const key of [id, 'small/' + id]) models[key] = base64('3d/models/' + key + '.glb');
}

const result = await build({
  stdin: { contents: boot, resolveDir: fileURLToPath(new URL('3d/', root)) },
  bundle: true, format: 'iife', write: false, minify: true, target: 'es2021',
  plugins: [{
    name: 'offline-studio',
    setup(builder) {
      // File URLs can reject history changes that modify the query string.
      // Keep state in the active document while the standalone file is open.
      builder.onLoad({filter: /[/\\]3d[/\\]studio\.js$/}, () => ({
        contents: 'const history = { replaceState() {} };\n' + text('3d/studio.js'),
      }));
      builder.onLoad({filter: /[/\\]3d[/\\]model-source\.js$/}, () => ({
        contents: `
          const models = ${JSON.stringify(models)};
          export function modelURL(id) {
            document.getElementById('model-download').download = id + '.glb';
            return 'data:model/gltf-binary;base64,' + models[id];
          }
          export function loadModel(loader, id) {
            if (Uint8Array.fromBase64) return loader.parseAsync(Uint8Array.fromBase64(models[id]).buffer, '');
            const data = atob(models[id]);
            const bytes = new Uint8Array(data.length);
            for (let i=0; i<data.length; i++) bytes[i]=data.charCodeAt(i);
            return loader.parseAsync(bytes.buffer, '');
          }`,
      }));
    },
  }],
});

const css = (text('styles.css')+'\n'+text('3d/studio.css')).replace(
  /url\('\.\/(fonts\/[\w-]+\.woff2)'\)/g, (_,file) => 'url(data:font/woff2;base64,'+base64(file)+')');
const licenses = ['LICENSE','3d/vendor/THREE-LICENSE.txt','fonts/bricolage-grotesque-OFL.txt',
  'fonts/dm-sans-OFL.txt','fonts/young-serif-OFL.txt'].map(text).join('\n');
const standalone = html
  .replace(/<link rel="icon"[\s\S]*?<\/head>/, () =>
    '<link rel="icon" href="data:image/png;base64,'+base64('favicon.png')+'">\n'+
    '<style>/*\n'+licenses+'\n*/\n'+css+'</style>\n</head>')
  .replace('<body>', '<body id="top">')
  .replaceAll('class="brand" href="../"', 'class="brand" href="#top"')
  .replace(/<nav[\s\S]*?<\/nav>/, '<nav aria-label="Main navigation"><a href="#turntable">3D Studio</a><a href="#chat-demo">Chat demo</a></nav>')
  .replace(/<a class="button header-download".*?<\/a>/, '<a class="button header-download" href="#roster">Monsters <span data-icon="down"></span></a>')
  .replace('href="./models/moss.glb" download','download')
  .replace(/<a href="\.\.\/office\/(?:\?v=4)?"[\s\S]*?<\/footer>/, '<a href="#top">Back to top</a>\n    </div>\n  </footer>')
  .replace(boot, () => result.outputFiles[0].text.replace(/[ \t]+$/gm, '').replace(/^ +(?=\t)/gm, ''));

writeFileSync(new URL('downloads/monster-office-studio.html',root), standalone);
