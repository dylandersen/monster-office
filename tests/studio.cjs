// Node 22.15+ and jsdom. Exercise the real Studio imports and software
// triangle renderer without a browser, network connection or graphics device.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { registerHooks } = require('node:module');
const { JSDOM } = require('jsdom');

const entry = pathToFileURL(path.join(__dirname, '../3d/index.html'));
const html = fs.readFileSync(entry, 'utf8');
const { imports } = JSON.parse(html.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1]);
const url = name => new URL(name,entry).href;
const pinned = new Map(Object.entries(imports).map(([name,file]) => [url(name),url(file)]));
const runtime = url('./vendor/stage-runtime.js');
const script = html.match(/import\('(.+?)'\)/)[1];
assert.ok(pinned.has(runtime));
registerHooks({
  resolve(specifier,context,next) {
    const result = next(specifier,context);
    if (pinned.has(result.url)) return {...result,url:pinned.get(result.url)};
    return result;
  },
  load(name,context,next) {
    if (name === runtime) throw Error('Reused obsolete Studio runtime');
    return next(name,context);
  },
});

function setup() {
  const {window} = new JSDOM(html,{ url:'https://studio.invalid/3d/?type=moss',pretendToBeVisual:true });
  for (const key of ['document','history','Option','HTMLElement','customElements','CustomEvent','Event']) {
    global[key] = window[key];
  }
  global.window = window;
  global.CSS = {supports:()=>true};
  global.matchMedia = () => ({matches:false, addEventListener(){}, removeEventListener(){}});
  global.requestAnimationFrame = () => 1;
  global.cancelAnimationFrame = () => {};
  global.IntersectionObserver = global.ResizeObserver = class { observe(){} disconnect(){} };
  global.fetch = () => { throw Error('Unexpected network access'); };
  window.HTMLCanvasElement.prototype.getContext = function(type) {
    if (type !== '2d') return null;
    return {
      canvas:this, createRadialGradient:()=>({addColorStop(){}}), fillRect(){},
      createImageData:(width,height)=>({width,height,data:new Uint8ClampedArray(width*height*4)}),
      putImageData:frame=>this.pixels=frame.data,
    };
  };
  const portrait = document.getElementById('portrait');
  Object.defineProperties(portrait,{clientWidth:{value:240},clientHeight:{value:240}});
  portrait.setPointerCapture = () => {};
  return portrait;
}

function pointer(target,type,x,y) {
  const event = new window.MouseEvent(type,{clientX:x,clientY:y,button:0});
  Object.defineProperties(event,{pointerId:{value:1},isPrimary:{value:true}});
  target.dispatchEvent(event);
}

function waitForModel(portrait) {
  return new Promise((resolve,reject) => {
    const timeout = setTimeout(()=>reject(Error('Model timeout')),5000);
    function listen({detail}) {
      if (detail.state==='loading') return;
      clearTimeout(timeout);
      portrait.removeEventListener('monster-preview',listen);
      resolve(detail);
    }
    portrait.addEventListener('monster-preview',listen);
  });
}

async function main() {
  const portrait = setup();
  const { GLTFLoader } = await import(pinned.get(runtime));
  GLTFLoader.prototype.loadAsync = function (file) {
    const local = new URL(file);
    assert.equal(local.protocol,'file:');
    assert.ok(local.searchParams.has('v'));
    const data = fs.readFileSync(local);
    return this.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'');
  };
  const opening = waitForModel(portrait);
  const log = console.error;
  try {
    console.error = (...args) => {
      if (!args.join(' ').includes('WebGL context')) log(...args);
    };
    await import(url(script));
    assert.deepEqual(await opening,{state:'ready',id:'moss',software:true});
  } finally { console.error = log; }

  const pixels = () => Buffer.from(portrait.shadowRoot.querySelector('canvas').pixels);
  const front = pixels();
  assert.ok(front.some(v=>v!==0));
  pointer(portrait,'pointerdown',98,100);
  pointer(portrait,'pointermove',154,100);
  const side = pixels();
  assert.ok(!front.equals(side),'Drag must turn the model');
  assert.equal(document.getElementById('toggle-spin').getAttribute('aria-pressed'),'false');
  pointer(portrait,'pointermove',154,137);
  assert.ok(!pixels().equals(side),'Vertical drag must tilt the model');
  pointer(portrait,'pointerup',154,137);
  const tilted = pixels();
  pointer(portrait,'pointermove',166,140);
  assert.ok(pixels().equals(tilted),'Pointer must release');
  portrait.dispatchEvent(new window.KeyboardEvent('keydown',{key:'Home'}));
  assert.ok(pixels().equals(front),'Home restores the front');
  portrait.dispatchEvent(new window.KeyboardEvent('keydown',{key:'ArrowLeft'}));
  assert.ok(!pixels().equals(front),'Keyboard must turn the model');
  document.getElementById('reset-view').click();
  const { avatarStates, AvatarMotion } = await import(pinned.get(url('./motion.js')));
  assert.deepEqual([...document.querySelectorAll('[data-mode]')].map(b=>b.dataset.mode),['turntable', ...avatarStates]);
  const signatures = new Set();
  for (const state of avatarStates) {
    document.querySelector('[data-mode="'+state+'"]').click();
    assert.equal(portrait.getAttribute('state'),state);
    assert.equal(new URL(window.location.href).searchParams.get('state'),state);
    portrait.paint(.49);
    signatures.add(require('node:crypto').hash('sha256',pixels()));
  }
  assert.equal(signatures.size,7);
  console.log('Studio rendered real triangles with WebGL unavailable. Drag, tilt, keyboard, reset and all seven activity previews passed.');

  const {createActor} = await import(pinned.get(url('./clay.js')));
  const {monsterList} = await import(pinned.get(url('../avatar/monsters.js')));
  for (const {id} of monsterList) {
    const actor = await createActor(id,true);
    assert.ok(actor.motion instanceof AvatarMotion);
    for (const state of avatarStates) {
      actor.motion.configure({state,seated:true,inline:true,animated:true});
      for (let frame=0; frame<300; frame++) {
        actor.update(1/60);
        const { position, rotation, scale } = actor.hopper;
        assert.ok(Math.abs(position.x)<=.02 && position.y>=0 && position.y<=.02, state);
        assert.ok(Math.abs(rotation.x)<=.11 && Math.abs(rotation.z)<=.08,state);
        assert.ok(Math.abs(scale.x-1)<=.03 && Math.abs(scale.y-1)<=.05 && Math.abs(scale.z-1)<=.03,state);
        const spin = actor.hopper.children[0];
        assert.ok(Math.abs(spin.rotation.y)<=.16,state);
      }
    }
    actor.dispose();
  }
  console.log('Verified seated motion limits across 30 characters and seven states.');
  window.close();
}
main().catch(error=>{console.error(error);process.exitCode=1;});
