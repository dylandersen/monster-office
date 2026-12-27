import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { monsterList } from '../../avatar/monsters.js';

const pkg = new URL('./', import.meta.url);
const root = new URL('../../', pkg);
const dist = new URL('dist/', pkg);
const models = new URL('3d/models/', dist);

await mkdir(new URL('small/', models), { recursive: true });
await mkdir(new URL('3d/vendor/', dist), { recursive: true });
await mkdir(new URL('avatar/', dist), { recursive: true });
for (const file of [
  'avatar/element.js', 'avatar/index.js', 'avatar/monsters.js', 'avatar/render.js',
  '3d/element.js', '3d/motion.js', '3d/stage.js', '3d/acting.js', '3d/clay.js', '3d/software.js', '3d/vendor/stage-runtime.js', '3d/vendor/THREE-LICENSE.txt',
]) {
  await copyFile(new URL(file, root), new URL(file, dist));
}
await copyFile(new URL('LICENSE', root), new URL('LICENSE', pkg));

// Static import paths let app bundlers emit one lazy chunk per avatar.
// The self-contained GLBs need no public directory, custom loader or CDN.
const ids = monsterList.map(({ id }) => id);
const entries = [];
for (const id of ids.flatMap(id => [id, 'small/' + id])) {
  const bytes = await readFile(new URL(`3d/models/${id}.glb`, root));
  await writeFile(new URL(`${id}.js`, models), `export default '${bytes.toString('base64')}';\n`);
  entries.push(`  ${JSON.stringify(id)}: () => import('./models/${id}.js'),`);
}
const source = `const models = {
${entries.join('\n')}
};

export async function loadModel(loader, id) {
  const { default: encoded } = await models[id]();
  if (Uint8Array.fromBase64) return loader.parseAsync(Uint8Array.fromBase64(encoded).buffer, '');
  const binary = atob(encoded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return loader.parseAsync(bytes.buffer, '');
}
`;
await writeFile(new URL('3d/model-source.js', dist), source);
await writeFile(new URL('monster-types.d.ts', dist),
  `export type MonsterType = ${ids.map(id => JSON.stringify(id)).join(' | ')};\n`);
