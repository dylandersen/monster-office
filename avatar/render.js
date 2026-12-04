import { getMonster } from './monsters.js';

export const states = Object.freeze(['default', 'thinking', 'working', 'sleeping']);
export const stateLabels = Object.freeze({ default: 'Idle', thinking: 'Thinking', working: 'Working', sleeping: 'Sleeping' });

const INK = '#242334';
const ART_SCALE = 3;
const artCache = new Map();
const inlineFrames = new WeakMap();
let paperGrain;

function mix(first, second, amount) {
  const a = Number.parseInt(first.slice(1), 16);
  const b = Number.parseInt(second.slice(1), 16);
  const channels = [16, 8, 0].map((shift) => {
    const start = (a >> shift) & 255;
    const end = (b >> shift) & 255;
    return Math.round(start + (end - start) * amount);
  });
  return `rgb(${channels.join(' ')})`;
}

function makeGrain() {
  const tile = document.createElement('canvas');
  tile.width = tile.height = 80;
  const ctx = tile.getContext('2d');
  const pixels = ctx.createImageData(80, 80);

  let seed = 1049;
  for (let index = 0; index < pixels.data.length; index += 4) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const white = (seed & 65536) !== 0;
    pixels.data[index] = pixels.data[index + 1] = pixels.data[index + 2] = white ? 255 : 20;
    pixels.data[index + 3] = (seed >>> 24) % 51;
  }

  ctx.putImageData(pixels, 0, 0);
  return tile;
}

function paintPart(ctx, outline, palette) {
  const [light, base, dark] = palette;
  const shape = new Path2D(outline);
  const color = ctx.createLinearGradient(23, 16, 72, 96);
  color.addColorStop(0, light);
  color.addColorStop(0.46, base);
  color.addColorStop(0.82, mix(base, dark, 0.35));
  color.addColorStop(1, dark);

  ctx.fillStyle = color;
  ctx.fill(shape);

  ctx.save();
  ctx.clip(shape);

  const sheen = ctx.createRadialGradient(30, 25, 2, 35, 35, 49);
  sheen.addColorStop(0, 'rgb(255 255 255 / 0.29)');
  sheen.addColorStop(0.52, 'rgb(255 255 255 / 0.11)');
  sheen.addColorStop(1, 'rgb(255 255 255 / 0)');
  ctx.fillStyle = sheen;
  ctx.fillRect(0, 0, 100, 100);

  const bounce = ctx.createRadialGradient(23, 23, 30, 23, 23, 91);
  bounce.addColorStop(0, 'rgb(41 26 64 / 0)');
  bounce.addColorStop(0.7, 'rgb(41 26 64 / 0.065)');
  bounce.addColorStop(1, 'rgb(41 26 64 / 0.16)');
  ctx.fillStyle = bounce;
  ctx.fillRect(0, 0, 100, 100);

  const edge = ctx.createLinearGradient(20, 15, 78, 91);
  edge.addColorStop(0, 'rgb(255 255 255 / 0.48)');
  edge.addColorStop(0.55, 'rgb(255 255 255 / 0.03)');
  edge.addColorStop(1, 'rgb(30 15 45 / 0.23)');
  ctx.strokeStyle = edge;
  ctx.lineWidth = 3.5;
  ctx.lineJoin = 'round';
  ctx.stroke(shape);

  paperGrain ??= makeGrain();
  const grain = ctx.createPattern(paperGrain, 'repeat');
  grain.setTransform(new DOMMatrix().scale(1 / ART_SCALE));
  ctx.fillStyle = grain;
  ctx.globalAlpha = 0.28;
  ctx.fillRect(0, 0, 100, 100);
  ctx.restore();

  ctx.strokeStyle = dark;
  ctx.globalAlpha = 0.30;
  ctx.lineWidth = 0.65;
  ctx.stroke(shape);
  ctx.globalAlpha = 1;
}

function getArtwork(monster) {
  if (artCache.has(monster.id)) return artCache.get(monster.id);

  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 100 * ART_SCALE;
  const ctx = canvas.getContext('2d');
  ctx.scale(ART_SCALE, ART_SCALE);

  const [light, body, dark] = monster.colors;
  const { accent } = monster;
  const colors = { light, body, dark, accent, cream: '#fff8e8' };
  const material = {
    body: monster.colors,
    accent: [mix(accent, '#fff3d9', 0.47), accent, mix(accent, '#282741', 0.55)],
  };

  for (const [outline, role] of monster.back ?? []) paintPart(ctx, outline, material[role]);
  paintPart(ctx, monster.body, material.body);
  for (const [outline, role] of monster.front ?? []) paintPart(ctx, outline, material[role]);

  for (const [outline, color, opacity] of monster.marks ?? []) {
    ctx.fillStyle = colors[color];
    ctx.globalAlpha = opacity;
    ctx.fill(new Path2D(outline));
  }

  artCache.set(monster.id, canvas);
  return canvas;
}

function drawEyes(ctx, gap, open, sleep) {
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = INK;

  const halfWidth = (1 - open) * (4.2 + sleep * 0.6);
  const center = 3.3 - open * 5.5;
  const arc = sleep * 3.1;
  ctx.lineWidth = 3.1 + open * 3.7;

  for (const x of [-gap, gap]) {
    ctx.beginPath();
    ctx.moveTo(x - halfWidth, center + (1 - open));
    ctx.quadraticCurveTo(x, center - open * 5.6 - arc, x + halfWidth, center + (1 - open));
    ctx.stroke();
  }
}

function drawMouth(ctx, kind, work, sleep) {
  ctx.fillStyle = INK;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 1.9;
  ctx.lineCap = 'round';

  if (sleep > 0.5 || kind === 'surprise') {
    ctx.beginPath();
    ctx.ellipse(0, 11, 1.9 + work * 1.6, 2.15 + work * 1.5, 0, 0, Math.PI * 2);
    ctx.fill();
    return;
  }

  if (work > 0.45 || kind === 'tooth' || kind === 'fang') {
    const width = 4.1 + work * 1.9;
    ctx.beginPath();
    ctx.moveTo(-width, 9);
    ctx.quadraticCurveTo(0, 11, width, 9);
    ctx.quadraticCurveTo(width - 1.2, 14.6 + work * 2, 0, 14.6 + work * 1.2);
    ctx.quadraticCurveTo(-width + 1.2, 14.6 + work * 2, -width, 9);
    ctx.fill();

    if (kind === 'tooth' || kind === 'fang') {
      ctx.fillStyle = '#fff8e8';
      ctx.beginPath();
      ctx.moveTo(-width + 1.4, 10);
      ctx.lineTo(-width + 3.6, 10.3);
      ctx.lineTo(kind === 'fang' ? -width + 2.4 : -width + 3.2, 12.5);
      ctx.lineTo(-width + 1.7, 11.9);
      ctx.fill();
    }
    return;
  }

  ctx.beginPath();
  ctx.moveTo(-3.1, 10.1);
  ctx.quadraticCurveTo(0, 13.5, 3.1, 10.1);
  ctx.stroke();
}

export function normalizeState(state) {
  return states.includes(state) ? state : 'default';
}

export function stillPose(state) {
  return {
    elapsed: 0, seed: 0, animated: false, gazeX: 0, gazeY: 0,
    think: Number(state === 'thinking'), work: Number(state === 'working'), sleep: Number(state === 'sleeping'),
  };
}

function inlineFrame(canvas) {
  if (inlineFrames.has(canvas)) return inlineFrames.get(canvas);
  const { width, height } = canvas;
  const { data } = canvas.getContext('2d').getImageData(0, 0, width, height);
  let left = width;
  let right = 0;
  let top = height;
  let bottom = 0;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (data[(y * width + x) * 4 + 3] < 24) continue;
      left = Math.min(left, x);
      right = Math.max(right, x + 1);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y + 1);
    }
  }
  const frame = {
    x: (left + right) / (2 * ART_SCALE),
    y: (top + bottom) / (2 * ART_SCALE),
    scale: (90 * ART_SCALE) / Math.max(right - left, bottom - top),
  };
  inlineFrames.set(canvas, frame);
  return frame;
}

/** Paint a transparent, square portrait into a 2D context using its current transform. */
export function drawAvatar(ctx, options = {}) {
  const { type = 'moss', size = 64, state = 'default', pose = stillPose(state), inline = false } = options;
  const monster = getMonster(type);
  const art = getArtwork(monster);
  const frame = inline ? inlineFrame(art) : null;
  const { elapsed, seed, animated, gazeX, gazeY, think = 0, work, sleep } = pose;
  const beat = elapsed * 2 + seed;
  const breath = animated ? Math.sin(beat * (1 - sleep * 0.45)) : 0;
  const hop = animated ? Math.pow(Math.max(0, Math.sin(elapsed * 5 + seed)), 2) * work : 0;
  const tilt = animated ? Math.sin(beat * 1.4) * (0.022 + work * 0.055) : 0;
  const blinkCycle = (elapsed + seed * 1.42) % 4.9;
  const blink = animated && blinkCycle < 0.19 ? Math.sin((blinkCycle / 0.19) * Math.PI) : 0;

  ctx.save();
  ctx.scale(size / 100, size / 100);

  if (frame) {
    const { x, y, scale } = frame;
    ctx.translate(50, 50);
    ctx.scale(scale, scale);
    ctx.translate(-x, -y);
  } else {
    ctx.save();
    ctx.translate(50, 88);
    ctx.scale(1.75, 0.27);
    const shadow = ctx.createRadialGradient(0, 0, 0, 0, 0, 25);
    shadow.addColorStop(0, `rgb(34 40 37 / ${0.24 - hop * 0.13})`);
    shadow.addColorStop(0.66, 'rgb(34 40 37 / 0.07)');
    shadow.addColorStop(1, 'rgb(34 40 37 / 0)');
    ctx.fillStyle = shadow;
    ctx.fillRect(-25, -25, 50, 50);
    ctx.restore();
  }

  const pivotX = frame?.x ?? 50;
  const pivotY = frame?.y ?? 82;
  ctx.translate(pivotX, pivotY - hop * (inline ? 2 : 7) + sleep * 2);
  const pondering = animated ? Math.sin(elapsed * 1.6 + 1.35) : 1;
  ctx.rotate((tilt + think * pondering * 0.10 - sleep * 0.065) * (inline ? 0.62 : 1));
  ctx.scale(1 + breath * 0.012 - hop * 0.026, 1 - breath * 0.012 + hop * 0.03 - sleep * 0.025);
  ctx.translate(-pivotX, -pivotY);
  ctx.drawImage(art, 0, 0, 100, 100);

  const [faceX, faceY, gap] = monster.face;
  const glance = animated ? Math.sin(beat * 0.8) * (1 - sleep) * 1.65 : 0;
  ctx.translate(faceX + glance + gazeX * 3.4, faceY + gazeY * 2.1 - work * 0.8);
  ctx.save();
  ctx.translate(think * pondering * 2, -think * (2 + pondering));
  drawEyes(ctx, gap, (1 - sleep) * (1 - blink * 0.97) * (1 - think * 0.23), sleep);
  ctx.restore();
  drawMouth(ctx, monster.mouth, work, sleep);
  ctx.restore();
}

export function avatarPNG(type, options = {}) {
  const { state = 'default', size = 256, inline = false } = options;
  if (!Number.isInteger(size) || size < 1 || size > 4096) {
    throw new RangeError('PNG size must be an integer between 1 and 4096.');
  }

  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  drawAvatar(canvas.getContext('2d'), { type, state: normalizeState(state), size, inline });
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => {
      if (blob) resolve(blob);
      else reject(new Error('The browser could not encode the avatar PNG.'));
    }, 'image/png');
  });
}
