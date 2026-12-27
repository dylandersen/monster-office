// Node 22.15+ and jsdom. No server or graphics device is needed.
// Test the real module graph, furniture, model decoding and seating UI.
// Substitute the WebGL device at the point where Three submits its draw calls.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { registerHooks } = require('node:module');
const { JSDOM } = require('jsdom');
const { setImmediate: nextTurn } = require('node:timers/promises');
const root = path.join(__dirname,'..');
const read = file => fs.readFileSync(path.join(root,file),'utf8');
const html = read('office/index.html');
const page = pathToFileURL(path.join(root,'office/index.html'));
const { imports } = JSON.parse(html.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1]);
const map = new Map(Object.entries(imports).map(([a,b]) => [new URL(a,page).href,new URL(b,page).href]));
const runtime = new URL('../3d/vendor/stage-runtime.js',page).href;
const versioned = map.get(runtime);
assert.ok(versioned && versioned !== runtime,'The office must bypass cached Studio modules');
const entry = html.match(/import\('(.+?)'\)/)[1];

function setup(markup) {
  const { window } = new JSDOM(markup,{url:'https://example.invalid/',pretendToBeVisual:true,runScripts:'outside-only'});
  const { document } = window;
  window.matchMedia = () => ({matches:true,addEventListener(){}});
  window.CSS = {supports:()=>true};
  window.ResizeObserver = class { observe(){} disconnect(){} };
  window.HTMLCanvasElement.prototype.getContext = type => type === '2d' ?
    {createRadialGradient:()=>({addColorStop(){}}),fillRect(){}} : null;
  for (const id of ['scene','viewport']) {
    const el = document.getElementById(id);
    Object.defineProperties(el,{clientWidth:{value:960},clientHeight:{value:650}});
    el.getBoundingClientRect = () => new window.DOMRect(0,0,960,650);
  }
  const captures = new Map();
  window.Element.prototype.setPointerCapture = function(id) { captures.set(id,this); };
  window.Element.prototype.hasPointerCapture = function(id) { return captures.get(id)===this; };
  window.Element.prototype.releasePointerCapture = function(id) { captures.delete(id); };
  window.TextDecoder = TextDecoder;
  window.TextEncoder = TextEncoder;
  window.fetch = () => { throw Error('Unexpected network access'); };
  return window;
}

function checkSeating(doc,starter) {
  assert.equal(doc.querySelectorAll('.pick').length,60);
  assert.equal(doc.querySelectorAll('.seat:enabled').length,starter.people.length);
  assert.equal(doc.querySelector('#loading').hidden,true);
  const empty = doc.querySelector('.seat.empty[aria-label^="Desk"]');
  assert.ok(empty,'The starter office has a spare desk');
  doc.querySelector('.pick[data-id=ripple]').click();
  empty.click();
  assert.match(empty.ariaLabel,/Ripple.*working/);
  doc.querySelector('#undo').click();
  assert.equal(doc.querySelectorAll('.pick.placed').length,starter.people.filter(Boolean).length);
  doc.body.dispatchEvent(new doc.defaultView.KeyboardEvent('keydown',{key:'Escape',bubbles:true}));
  assert.ok(!doc.body.classList.contains('choosing'));
}

function pointer(el,type,x,y,pointerId=1,pointerType='mouse') {
  const win = el.ownerDocument.defaultView;
  const event = new win.MouseEvent(type,{clientX:x,clientY:y,bubbles:true,cancelable:true});
  Object.defineProperties(event,{
    pointerId:{value:pointerId},pointerType:{value:pointerType},isPrimary:{value:pointerId===1}
  });
  el.dispatchEvent(event);
}

async function checkEditing(win,draw,submissions,{starter,catalog,states,seatsFor,item,options,valid}) {
  const doc = win.document;
  const $ = selector => doc.querySelector(selector);
  const click = selector => $(selector).click();
  const key = key => doc.body.dispatchEvent(new win.KeyboardEvent('keydown',{key,bubbles:true,cancelable:true}));
  const saved = () => JSON.parse(win.localStorage.getItem('monster-office.room.v5'));
  const viewport = $('#viewport');
  const point = el => [parseFloat(el.style.left),parseFloat(el.style.top)];
  const initial = starter();
  assert.deepEqual(saved(),initial);
  const seats=seatsFor(initial.items);
  const roster=people=>people.filter(Boolean).map(p=>p.id).sort();
  const team=$('#team');
  for (const [scene,preferred] of [['focus',s=>s.desk],['standup',s=>s.meeting],['wrap',s=>!s.desk&&!s.meeting],['empty',()=>false]]) {
    team.value=scene;
    team.dispatchEvent(new win.Event('change'));
    draw();
    const {items,people}=saved();
    assert.deepEqual(items,initial.items);
    assert.deepEqual(roster(people),scene==='empty'?[]:roster(initial.people));
    assert.equal(seats.filter((seat,i)=>preferred(seat)&&people[i]).length,
      Math.min(seats.filter(preferred).length,roster(people).length),scene);
    assert.ok(people.every(p=>!p||states.includes(p.state)));
    click('#undo');
    draw();
    assert.deepEqual(saved(),initial);
  }
  console.log('Team scenes preserved the roster, prioritized the correct seats and supported undo');
  click('#items');
  assert.equal($('#items').getAttribute('aria-pressed'),'true');
  assert.equal($('#targets').hidden,false);
  assert.equal($('#inventory').hidden,false);
  assert.equal(doc.querySelectorAll('.object:enabled').length,initial.items.length);
  assert.equal(doc.querySelectorAll('.tile').length,Object.keys(catalog).length);
  const search = term => {
    $('#find').value = term;
    $('#find').dispatchEvent(new win.Event('input'));
  };
  search('sofa');
  assert.equal($('.tile:not([hidden])').dataset.kind,'sofa');
  search('xxx');
  assert.equal($('#no-match').hidden,false);
  search('');

  // Preserve all original placement checks. The new pool and other large
  // installations may require clearing some furniture in the furnished loft.
  for (const [type,[name]] of Object.entries(catalog)) {
    const tile = $('.tile[data-kind="'+type+'"]');
    assert.ok(tile.querySelector('img').getAttribute('src').startsWith('data:image/'),type+' thumbnail');
    tile.click();
    const {items,people} = saved();
    if(['lagoon','plumtree','scope','patisserie','automaton'].includes(type) && items.length===initial.items.length){
      assert.match($('#hint').textContent,/No space/);
      continue;
    }
    assert.equal(items.length,initial.items.length+1,'Add '+type);
    draw();
    assert.equal(items.at(-1).type,type);
    assert.equal($('#object-title').textContent,name);
    assert.equal($('#editor').hidden,false);
    assert.equal(doc.querySelectorAll('.object:enabled').length,items.length);
    assert.equal(doc.querySelectorAll('.seat').length,seatsFor(items).length);
    assert.deepEqual(people.filter(Boolean),initial.people.filter(Boolean));
    click('#undo');
    draw();
    assert.deepEqual(saved(),initial,'Undo '+type);
  }
  console.log('Checked placement and capacity for '+Object.keys(catalog).length+' item types');

  for(const [kind,choices] of Object.entries(options)){
    const piece=initial.items.find(o=>o.type===kind);
    const menu=$('#details');
    click('.object[data-key="'+piece.id+'"]');
    assert.equal(menu.options.length,choices.length);
    menu.selectedIndex=choices.length-1;
    menu.dispatchEvent(new win.Event('change'));
    draw();
    const edited=saved();
    assert.equal(edited.items.find(o=>o.id===piece.id).style,choices.length-1);
    assert.deepEqual(edited.people,initial.people);
    edited.items.find(o=>o.id===piece.id).style=choices.length;
    edited.people=edited.people.map(()=>null);
    assert.ok(!valid(edited,{}));
    click('#undo');
    draw();
    assert.deepEqual(saved(),initial);
  }
  // Isolate a single occupied workstation so rotation and movement have ample room.
  const fixture = {items:[item('desk',0,0,0,'oak',1)],people:[{id:'flit',state:'thinking'}]};
  await $('#import').onchange({target:{files:[{text:async()=>JSON.stringify(fixture)}]}});
  draw();
  assert.deepEqual(saved(),fixture);
  click('.object[data-key="1"]');
  click('[data-finish="pine"]');
  draw();
  assert.equal(saved().items[0].finish,'pine');
  assert.equal($('[data-finish="pine"]').getAttribute('aria-pressed'),'true');
  key('r');
  key('ArrowRight');
  draw();
  assert.equal(saved().items[0].turn,1);
  assert.equal(saved().items[0].x,.25);
  click('#copy');
  draw();
  const duplicated = saved();
  assert.equal(duplicated.items.length,2);
  assert.equal(duplicated.items[1].finish,'pine');
  assert.equal(duplicated.items[1].turn,1);
  assert.deepEqual(duplicated.people,[fixture.people[0],null]);
  key('Delete');
  draw();
  assert.equal(saved().items.length,1);
  click('#undo');
  draw();
  assert.deepEqual(saved(),duplicated);
  click('#redo');
  draw();

  const source = $('.object[data-key="1"]');
  const [x,y] = point(source);
  const before = point($('.seat'));
  const carriedActor=scene=>scene.children.find(o=>o.isGroup && o.children.some(c=>!c.isInstancedMesh));
  const rider=carriedActor(submissions.at(-1));
  const scale=rider.scale.toArray(), startX=rider.position.x;
  pointer(source,'pointerdown',x,y);
  pointer(viewport,'pointermove',x+80,y);
  assert.ok(source.hasPointerCapture(1));
  draw();
  const lifted=submissions.at(-1);
  assert.equal(lifted.name,'Drag preview');
  assert.equal(carriedActor(lifted),rider);
  assert.deepEqual(rider.scale.toArray(),scale);
  assert.ok(rider.position.x>startX);
  const group=lifted.children.find(o=>o.isGroup&&o.children[0]?.isInstancedMesh);
  assert.deepEqual(group.scale.toArray(),[1,1,1]);
  const first=group.position.clone();
  pointer(viewport,'pointermove',x+94,y+12);
  draw();
  assert.equal(submissions.at(-1),lifted);
  assert.ok(group.position.distanceTo(first)>.3);
  assert.deepEqual(group.scale.toArray(),[1,1,1]);
  assert.equal($('#guide').style.display,'block');
  assert.ok(!$('#guide').classList.contains('invalid'));
  pointer(source,'pointerup',x+80,y);
  assert.ok(!source.hasPointerCapture(1));
  assert.equal(group.parent,null);
  // Simulate the post-drag click that should be consumed without changing selection.
  viewport.click();
  draw();
  assert.ok($('#editor').hidden, 'Moving an item leaves the editor closed');
  click('.object[data-key="1"]');
  assert.ok(!$('#editor').hidden, 'One click opens the editor');
  const moved = saved();
  assert.ok(moved.items[0].x>.25);
  assert.deepEqual(moved.people,fixture.people);
  assert.ok(Math.abs(point($('.seat'))[0]-before[0]-80)<5,'Seat follows the desk');
  click('#delete');
  draw();
  assert.deepEqual(saved(),{items:[],people:[]});
  click('#undo');
  draw();
  assert.deepEqual(saved(),moved,'Undo restores a deleted desk together with its occupant');

  // An invalid drop must leave storage and the scene unchanged.
  const tile = $('.tile[data-kind="desk"]');
  const [tx,ty] = point($('.object'));
  pointer(tile,'pointerdown',980,100);
  pointer(viewport,'pointermove',tx,ty);
  assert.ok($('#guide').classList.contains('invalid'));
  pointer(tile,'pointerup',tx,ty);
  viewport.click();
  assert.deepEqual(saved(),moved);
  assert.equal(doc.querySelectorAll('.object').length,1);

  pointer(tile,'pointerdown',980,100);
  pointer(viewport,'pointermove',tx,ty);
  assert.ok($('#guide').classList.contains('invalid'));
  await new Promise(resolve=>setTimeout(resolve,520));
  assert.ok(!$('#guide').classList.contains('invalid'));
  assert.deepEqual(saved(),moved);
  pointer(tile,'pointerup',tx,ty);
  viewport.click();
  draw();
  assert.equal(saved().items.length,2);
  assert.ok($('#editor').hidden);
  click('#undo');
  draw();
  assert.deepEqual(saved(),moved);

  const plant = $('.tile[data-kind="plant"]');
  pointer(plant,'pointerdown',980,100);
  pointer(viewport,'pointermove',420,325);
  assert.ok(!$('#guide').classList.contains('invalid'));
  pointer(plant,'pointerup',420,325);
  viewport.click();
  draw();
  assert.ok($('#editor').hidden, 'Dropping a new item leaves the editor closed');
  assert.equal(saved().items.at(-1).type,'plant');
  assert.deepEqual(saved().people,moved.people);
  click('#undo');
  draw();
  assert.deepEqual(saved(),moved);
  click('#reset');
  click('#monsters');
  await nextTurn();
  draw();
  assert.deepEqual(saved(),initial);
  console.log('Layout import, recolor, keyboard rotate and nudge, duplicate, delete, drag and invalid drop passed');

  // Move Flit from a sofa to an empty desk using the projected hit targets.
  const from = initial.people.findIndex(p=>p?.id==='flit');
  const to = seatsFor(initial.items).findIndex((seat,i)=>seat.desk&&!initial.people[i]);
  const seat = i => $('.seat[data-index="'+i+'"]');
  const start = seat(from), end = seat(to);
  pointer(start,'pointerdown',...point(start));
  pointer(viewport,'pointermove',...point(end));
  assert.equal($('#ghost').hidden,true);
  const oldActors=submissions.at(-1).children.filter(o=>o.isGroup);
  const sizes=new Map(oldActors.map(o=>[o,o.scale.x]));
  draw();
  const moving=carriedActor(submissions.at(-1));
  assert.equal(submissions.at(-1).name,'Drag preview');
  assert.ok(sizes.has(moving),'The existing mesh was picked up');
  assert.equal(moving.scale.x,sizes.get(moving));
  assert.ok(end.classList.contains('over'));
  pointer(start,'pointerup',...point(end));
  viewport.click();
  draw();
  assert.equal(saved().people[from],null);
  assert.deepEqual(saved().people[to],{id:'flit',state:'working'});
  assert.equal($('#ghost').hidden,true);
  seat(to).click();
  for (const state of states) {
    const button = $('#inspector [data-state="'+state+'"]');
    button.click();
    draw();
    assert.equal(saved().people[to].state,state);
    assert.equal(button.getAttribute('aria-pressed'),'true');
  }
  click('#remove');
  draw();
  assert.equal(saved().people[to],null);
  click('#undo');
  await nextTurn();
  draw();
  assert.equal(saved().people[to].id,'flit');
  click('#reset');
  draw();

  // Start the two-finger gesture while the primary touch owns an active drag.
  const touch = (type,id,x) => pointer(viewport,type,x,325,id,'touch');
  touch('pointerdown',1,370);
  touch('pointermove',1,380);
  touch('pointerdown',2,580);
  touch('pointermove',2,680);
  touch('pointerup',2,680);
  touch('pointerup',1,380);
  draw();
  assert.equal($('#scale').textContent,'150%');
  assert.deepEqual(saved(),initial);
  click('#fit');
  draw();
  assert.equal($('#scale').textContent,'100%');
  console.log('Sofa-to-desk drag, all activities, seat removal, pinch zoom and camera reset passed');
}

async function main() {
  const win = setup(html);
  const errors = [];
  win.addEventListener('error',e=>errors.push(e.error));
  for (const key of ['document','HTMLElement','customElements','matchMedia','ResizeObserver','CSS','devicePixelRatio','localStorage']) {
    global[key] = win[key];
  }
  global.window = win;
  global.getComputedStyle = win.getComputedStyle.bind(win);
  global.fetch = win.fetch;
  const frames = [];
  global.requestAnimationFrame = callback => frames.push(callback);
  global.cancelAnimationFrame = () => {};
  let now = 0;
  const draw = () => {
    if (errors.length) throw errors[0];
    assert.ok(frames.length,'Expected one frame after a scene change');
    frames.shift()(now+=16);
    assert.ok(!win.document.body.classList.contains('illustrated'),'Unexpected renderer fallback');
  };
  const submissions = [];
  let fail = false;
  global.TestRenderer = class {
    constructor({canvas}) { this.domElement = canvas; this.shadowMap = {}; }
    clearDepth() {} setClearColor() {} setPixelRatio() {} setSize() {} setRenderTarget() {}
    dispose() {} forceContextLoss() {}
    render(scene,camera) {
      global.TestRenderer.camera=camera;
      if (fail) throw Error('Simulated graphics failure');
      submissions.push(scene);
    }
  };
  registerHooks({
    resolve(specifier,context,next) {
      const result = next(specifier,context);
      if (map.has(result.url)) return {...result,url:map.get(result.url)};
      return result;
    },
    load(url,context,next) {
      // A browser with a cached, incompatible Studio build would get no
      // BufferAttribute export if any import bypassed the version mapping.
      if (url === runtime) return {format:'module',shortCircuit:true,source:'export const obsolete = true;'};
      if (url === versioned) return {format:'module',shortCircuit:true,source:
        "export * from './stage-runtime.js?device-test'; export const WebGLRenderer = globalThis.TestRenderer;"};
      return next(url,context);
    }
  });
  const { GLTFLoader } = await import(versioned);
  GLTFLoader.prototype.loadAsync = function (url) {
    const data = fs.readFileSync(new URL(url));
    return this.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'');
  };
  const layout = await import(new URL('./layout.js',page).href);
  const initial = layout.starter();
  const occupied = initial.people.filter(Boolean).length;
  await import(new URL(entry,page).href);
  for (let n=0;n<50 && !frames.length;n++) await nextTurn();
  await nextTurn();
  assert.ok(frames.length,'Startup scheduled the first frame without a resize notification');
  draw();
  assert.equal(submissions.length,2);
  assert.ok(submissions[0].children.some(node=>node.isInstancedMesh));
  assert.equal(submissions[1].children.filter(node=>node.isGroup).length,occupied);
  checkSeating(win.document,initial);
  draw();
  await checkEditing(win,draw,submissions,layout);
  const camera=win.document.getElementById('tour');
  const visibleActors=()=>submissions.at(-1).children.filter(m=>m.isGroup);
  const full=m=>{let high=false;m.traverse(n=>{if(n.isMesh && !n.material.defines.SMALL)high=true;});return high;};
  assert.ok(visibleActors().every(m=>!full(m)));
  camera.value='desk';
  camera.dispatchEvent(new win.Event('change'));
  draw(); await nextTurn(); draw();
  assert.ok(visibleActors().some(m=>m.visible&&full(m)),'Visible models upgraded to full detail');
  // Drag a full-resolution actor off its chair at high zoom. Its render
  // parent changes, but the mesh, scale and projected distance stay exact.
  const seat=win.document.querySelector('.seat[data-index="0"]');
  const x=parseFloat(seat.style.left), y=parseFloat(seat.style.top);
  const actors=new Map(visibleActors().filter(a=>a.visible).map(a=>[a,a.scale.x]));
  pointer(seat,'pointerdown',x,y);
  pointer(seat,'pointermove',x+71,y-32);
  draw();
  const carried=submissions.at(-1).children.find(o=>o.isGroup);
  assert.ok(actors.has(carried)&&full(carried));
  assert.equal(carried.scale.x,actors.get(carried));
  const project=o=>o.position.clone().project(global.TestRenderer.camera);
  const anchor=project(carried);
  pointer(seat,'pointermove',x+110,y+12);
  draw();
  const displacement=project(carried).sub(anchor);
  assert.ok(Math.abs(displacement.x*480-39)<.01);
  assert.ok(Math.abs(displacement.y*325+44)<.01);
  assert.equal(carried.scale.x,actors.get(carried));
  pointer(seat,'pointercancel',x+110,y+12);
  draw();
  assert.ok(visibleActors().includes(carried));
  win.document.getElementById('fit').click();
  draw(); await nextTurn(); draw();
  assert.ok(visibleActors().every(m=>!full(m)),'Overview restored compact models');
  console.log('Detail upgrade at the desks and return to compact overview passed');
  win.document.getElementById('in').click();
  fail = true;
  const warn = console.warn;
  const failures = [];
  console.warn = (...args) => failures.push(args[1]?.message);
  frames.shift()(now+=16);
  assert.deepEqual(failures,['Simulated graphics failure']);
  assert.ok(win.document.body.classList.contains('illustrated'));
  checkSeating(win.document,initial);
  assert.deepEqual(errors,[]);
  console.log('Versioned renderer, furniture, '+occupied+' models, seating and render failure recovery passed');
  win.close();

  // A renderer that never delivers a frame should also release the loader.
  const stalled = setup(html);
  global.document = stalled.document;
  global.localStorage = stalled.localStorage;
  global.getComputedStyle = stalled.getComputedStyle.bind(stalled);
  const later = global.setTimeout;
  let expire;
  global.setTimeout = (fn,ms,...args) => {
    if (ms !== 8000) return later(fn,ms,...args);
    expire = fn;
  };
  await import(new URL(entry+'&stalled',page).href);
  global.setTimeout = later;
  assert.equal(stalled.document.querySelector('#loading').hidden,false);
  expire();
  console.warn = warn;
  await nextTurn();
  assert.equal(failures.at(-1),'3D startup timed out');
  assert.ok(stalled.document.body.classList.contains('illustrated'));
  checkSeating(stalled.document,initial);
  stalled.close();
  console.log('Stalled first frame recovery passed');

  const copy = setup(read('downloads/monster-office-workroom.html'));
  assert.equal(copy.document.querySelectorAll('script[src],link[rel=stylesheet]').length,0);
  const script = copy.document.querySelector('script').textContent;
  const models = fs.readdirSync(path.join(root,'3d/models/small')).filter(file=>file.endsWith('.glb'));
  assert.equal(models.length,60);
  for (const directory of ['3d/models/small','3d/models']) for (const model of models) {
    const encoded = fs.readFileSync(path.join(root,directory,model),'base64');
    assert.ok(script.includes(encoded),directory+'/'+model+' missing from standalone file');
  }
  const warnings = [];
  copy.console.error = copy.console.warn = message => warnings.push(String(message));
  copy.eval(script);
  await nextTurn();
  assert.ok(warnings.includes('Using the illustrated office.'));
  assert.ok(copy.document.body.classList.contains('illustrated'));
  assert.equal(copy.document.querySelectorAll('.seat bot-avatar').length,occupied);
  checkSeating(copy.document,initial);
  assert.equal(copy.document.querySelector('#retry').hidden,false);
  copy.close();
  console.log('Standalone fallback without WebGL passed');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
