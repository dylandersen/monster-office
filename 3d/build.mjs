import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { monsterList } from '../avatar/monsters.js';

const folder = fileURLToPath(new URL('.', import.meta.url));
const macBlender = '/Applications/Blender.app/Contents/MacOS/Blender';
const blender = process.env.BLENDER_BIN || (existsSync(macBlender) ? macBlender : 'blender');
const work = mkdtempSync(join(tmpdir(), 'monster-office-'));
const designs = join(work, 'designs.json');

try {
  writeFileSync(designs, JSON.stringify(monsterList));
  const result = spawnSync(blender, [
    '--background', '--factory-startup', '--python-exit-code', '1',
    '--python', join(folder, 'build.py'), '--',
    '--designs', designs, '--output', folder,
  ], { stdio: 'inherit' });
  if (result.error) throw result.error;
  process.exitCode = result.status ?? 1;
} finally {
  rmSync(work, { recursive: true });
}
