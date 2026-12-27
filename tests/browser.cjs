// Smoke test against a running copy of 3d/serve.py.
const assert = require('node:assert/strict');
const { chromium } = require('@playwright/test');
const base = process.env.MONSTER_URL || 'http://127.0.0.1:4173/';

async function checkRipple(page) {
  await page.goto(base+'?type=ripple');
  assert.equal(await page.locator('#monster-dialog[open] #detail-title').innerText(),'Ripple');
  const [download] = await Promise.all([page.waitForEvent('download'), page.locator('#download-png').click()]);
  assert.equal(download.suggestedFilename(),'monster-office-ripple-default.png');
  assert.equal(await download.failure(),null);
  await page.locator('.close-dialog').click();
  await page.locator('[data-monster="ripple"] bot-avatar').scrollIntoViewIfNeeded();
  const issues = await page.evaluate(async () => {
    const { avatarPNG, states } = await import('./avatar/render.js');
    const issues = [];
    for (const size of [32, 64, 120, 144, 512]) for (const state of states) for (const inline of [false,true]) {
      const image = await createImageBitmap(await avatarPNG('ripple', { size, state, inline }));
      const canvas = document.createElement('canvas');
      canvas.width = canvas.height = size;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(image, 0, 0);
      image.close();
      const pixels = ctx.getImageData(0,0,size,size).data;
      // Flood-fill the opaque illustration. The body must reach the tip,
      // and the high-contrast vertical seam from the old tail must be gone.
      const body = new Set();
      for (let i=0; i<size*size; i++) if (pixels[4*i+3]>127) body.add(i);
      const seed = body.values().next().value;
      const stack = [seed];
      body.delete(seed);
      while (stack.length) {
        const k = stack.pop();
        const neighbors = [k+size,k-size];
        if (k%size>0) neighbors.push(k-1);
        if (k%size<size-1) neighbors.push(k+1);
        for (const j of neighbors) if (body.delete(j)) stack.push(j);
      }
      if (body.size || seed === undefined) issues.push([state,size,inline]);
      if (size===512 && !inline && state==='default') {
        const tip = 4*(Math.round(89*5.12)*size + Math.round(89*5.12));
        if (pixels[tip+3] < 128) issues.push('tail tip missing');
        const blue = (x,y) => pixels[4*(Math.round(y*5.12)*size + Math.round(x*5.12))+2];
        if (Math.abs(blue(60,80)-blue(60,82))>48) issues.push('tail seam');
      }
    }
    return issues;
  });
  assert.deepEqual(issues,[]);
  console.log('Ripple passed all 40 exports');
}

async function checkResolution(page) {
  await page.goto(base);
  const files = [];
  const count = request => {
    const path = new URL(request.url()).pathname;
    if (path.endsWith('/ripple.glb')) files.push(path.slice(path.indexOf('models/')));
  };
  page.on('request',count);
  await page.evaluate(async () => {
    await import('./3d/element.js');
    const el = document.createElement('monster-avatar-3d');
    el.setAttribute('type','ripple');
    el.setAttribute('paused','');
    el.style.cssText='position:fixed;top:0;left:0';
    for (const size of [96,97,44]) {
      const ready = new Promise((resolve,reject) => {
        const listener = ({ detail }) => {
          if (detail.state==='loading') return;
          el.removeEventListener('monster-preview',listener);
          detail.state==='ready' ? resolve() : reject(new Error('Unexpected 2D fallback'));
        };
        el.addEventListener('monster-preview',listener);
        setTimeout(()=>reject(new Error('Model did not load at '+size+' px')),8000);
      });
      el.setAttribute('size',size);
      if (!el.isConnected) document.body.append(el);
      await ready;
    }
    el.remove();
  });
  page.off('request',count);
  assert.deepEqual(files,['models/small/ripple.glb','models/ripple.glb']);
  console.log('Compact and full model selection and reuse passed');
}

async function checkStage(page) {
  await page.goto(base+'3d/?type=ripple');
  const portrait = page.locator('#portrait');
  await portrait.locator('canvas:visible').waitFor();
  const result = await page.evaluate(async () => {
    const { monsterList } = await import('../avatar/monsters.js');
    const { MonsterStage } = await import('./stage.js');
    const canvas = document.createElement('canvas');
    const stage = new MonsterStage(canvas);
    const gl = canvas.getContext('webgl2');
    const pixels = new Uint8Array(4*128*128);
    const errors = [];
    let draws = 0, triangles = 0;
    const original = gl.drawElements.bind(gl);
    gl.drawElements = (...args) => { draws++; triangles = args[1]/3; return original(...args); };
    for (const {id} of monsterList) {
      let full;
      for (const small of [false,true]) {
        stage.setFraming('inline');
        stage.resize(64,64);
        await stage.load(id,small);
        for (const state of ['idle','thinking','working','listening','reading','waiting','celebrating',null]) {
          if (!state) stage.setFraming('portrait');
          stage.setMotion({state,inline:true,spin:!state,bounce:!state,blink:!state,animated:true});
          for (let j=0; j<9; j++) {
            draws=0;
            stage.paint(state ? .193 : 4/9);
            if (draws!==1) errors.push({id,draws});
            gl.readPixels(0,0,128,128,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
            let count=0, border=0;
            for (let k=0;k<128*128;k++) {
              if (pixels[k*4+3]<80) continue;
              count++;
              if (k<128 || k>=127*128 || k%128===0 || k%128===127) border++;
            }
            if (count<650 || border>0) errors.push({id,state,small,count,border});
          }
        }
        if (!small) full = triangles;
        else if (triangles>=full) errors.push({id,triangles,full});
      }
    }
    stage.dispose();
    return errors;
  });
  assert.deepEqual(result.slice(0,5),[]);
  console.log('All 120 models rendered in one draw per frame with no clipping');
}

async function checkOffice(page) {
  await page.goto(base+'office/');
  await page.locator('#loading').waitFor({state:'hidden'});
  assert.ok(await page.locator('#scene').isVisible(), 'Expected the 3D scene to open');
  assert.ok(await page.locator('#retry').isHidden(), 'Unexpected illustrated fallback');
  const seat = i => page.locator('.seat[data-index="'+i+'"]');
  const card = id => page.locator('.pick[data-id="'+id+'"]');
  const label = i => seat(i).getAttribute('aria-label');
  const count = () => page.locator('.pick.placed').count();
  assert.equal(await page.locator('.pick').count(),60);
  assert.equal(await count(),12);
  await card('pip').dragTo(seat(4));
  assert.match(await label(4),/Pip.*working/);
  await seat(4).dragTo(seat(0));
  assert.match(await label(0),/Pip/);
  assert.match(await label(4),/Moss/);
  await seat(4).click();
  await page.locator('#inspector [data-state="thinking"]').click();
  await page.locator('#close').click();
  assert.match(await label(4),/thinking/);
  await page.reload();
  await page.locator('#loading').waitFor({state:'hidden'});
  assert.match(await label(4),/Moss.*thinking/);
  await seat(4).click();
  await page.locator('#move').click();
  await seat(7).click();
  assert.match(await label(7),/Moss.*idle/);
  await seat(7).click();
  await page.locator('#remove').click();
  assert.equal(await count(),12);
  await page.locator('#undo').click();
  assert.equal(await count(),13);
  await seat(7).dragTo(page.locator('aside'));
  assert.equal(await count(),12);
  await page.locator('#find').fill('ripple');
  assert.equal(await page.locator('.pick:visible').count(),1);
  await card('ripple').press('Enter');
  await seat(4).press('Enter');
  assert.match(await label(4),/Ripple/);
  await page.locator('#reset').click();
  assert.equal(await count(),12);
  await page.locator('#present').click();
  assert.ok(await page.locator('aside').isHidden());
  await page.locator('#present').click();
  await page.locator('#in').click();
  await page.locator('#right').click();
  await page.locator('#fit').click();
  await page.locator('#pause').click();
  assert.equal(await page.locator('#pause').getAttribute('title'),'Play animation');
  await page.locator('#pause').click();
  console.log('Office drag, swap, activities, save, move, remove, undo, keyboard and camera checks passed');
}

async function checkBreak(page,event) {
  await page.goto(base+'office/?event='+event);
  const visitor=page.locator('.seat.on-break').filter({hasText:event==='sleep'?'sleeping':'meditating'});
  await visitor.waitFor({timeout:60000});
  await page.click('#pause');
  const home=page.locator('.seat.away[data-routine="'+event+'"]');
  const seat=i=>page.locator('.seat[data-index="'+i+'"]');
  const original=seat(await home.getAttribute('data-index'));
  const cushion=seat(await visitor.getAttribute('data-index'));
  const name=(await original.locator('b').textContent()).split(' · ')[0];
  assert.ok(await original.isHidden());
  assert.equal(await cushion.locator('span').count(),0);
  assert.equal(await cushion.locator('b').textContent(),name+' · '+(event==='sleep'?'sleeping':'meditating'));
  const pip=page.locator('.pick[data-id="pip"]');
  await pip.dragTo(cushion);
  assert.ok(await visitor.isVisible());
  assert.equal(await page.locator('.pick.placed').count(),13);
  await page.click('#undo');
  await pip.click();
  await cushion.click();
  assert.ok(await visitor.isVisible());
  assert.equal(await page.locator('.pick.placed').count(),12);
  if(event==='sleep') {
    const source=page.locator('.seat:not(.away):not(.empty)[aria-label^="Desk"]').first();
    const desk=seat(await source.getAttribute('data-index'));
    const other=(await desk.locator('b').textContent()).split(' · ')[0];
    await desk.dragTo(cushion);
    assert.ok((await cushion.getAttribute('aria-label')).includes(other));
    assert.equal(await desk.locator('b').textContent(),name+' · working');
    assert.match(await original.getAttribute('aria-label'),/empty/);
    await page.click('#undo');
    await page.click('#pause');
  } else {
    await page.click('#pause');
    await home.waitFor({state:'detached',timeout:60000});
  }
  assert.ok(await cushion.locator('span').isVisible());
  assert.ok(await original.isVisible());
  assert.equal(await page.locator('.pick.placed').count(),12);
  console.log(event+' temporary occupancy passed');
}

async function checkDirectDrag(page) {
  await page.goto(base+'office/');
  await page.locator('#loading').waitFor({state:'hidden'});
  await page.click('#pause');
  const rect=await page.locator('#viewport').boundingBox();
  const center={x:rect.width/2,y:rect.height/2};
  const x=rect.x+center.x, y=rect.y+center.y;
  await page.selectOption('#tour','grove');
  await page.waitForFunction(()=>document.querySelector('#scale').textContent==='415%');
  await page.mouse.click(x,y);
  assert.equal(await page.locator('#object-title').textContent(),'Juniper bonsai');
  await page.mouse.move(x,y);
  await page.mouse.down();
  await page.mouse.move(x+40,y-20,{steps:5});
  await page.mouse.up();
  assert.equal(await page.locator('#monsters').getAttribute('aria-pressed'),'true');
  const room=await page.evaluate(()=>JSON.parse(localStorage.getItem('monster-office.room.v5')));
  assert.notEqual(room.items.find(i=>i.type==='grove').x,14.135);
  await page.click('#undo');
  await page.selectOption('#tour','meeting');
  await page.waitForFunction(()=>document.querySelector('.seat[data-index="12"]').getBoundingClientRect().left>0);
  await page.locator('.pick[data-id="pip"]').dragTo(page.locator('#viewport'),{targetPosition:center});
  const arrival=page.locator('.seat[data-routine="arrive"]').filter({hasText:'Pip'});
  await arrival.waitFor();
  assert.equal(await page.locator('.pick.placed').count(),13);
  assert.match(await page.locator('.seat[data-index="12"]').getAttribute('aria-label'),/Pebble/);
  await page.click('#pause');
  await arrival.waitFor({state:'detached',timeout:60000});
  assert.ok(await page.locator('.pick[data-id="pip"].placed').count());
  console.log('Direct furniture selection, drag and occupied meeting table landing passed');
}

async function checkFloor(page) {
  await page.goto(base+'office/');
  await page.locator('#loading').waitFor({state:'hidden'});
  const box=await page.locator('#viewport').boundingBox();
  for(const name of ['Pip','Moss']) {
    const source=page.locator(name==='Pip'?'.pick[data-id=pip]':'.seat[data-index="0"]');
    const r=await source.boundingBox();
    await page.mouse.move(r.x+r.width/2,r.y+r.height/2);
    await page.mouse.down();
    for(let x=.61;x<.9;x+=.03) {
      await page.mouse.move(box.x+x*box.width,box.y+.75*box.height,{steps:4});
      if((await page.locator('#hint').textContent()).includes('find a seat')) break;
    }
    await page.mouse.up();
    const walking=page.locator('.seat[data-routine="arrive"]').filter({hasText:name});
    await walking.waitFor({timeout:5000});
    await walking.waitFor({state:'detached',timeout:60000});
    assert.equal(await page.locator('.pick.placed').count(),13);
  }
  await page.waitForFunction(()=>document.querySelectorAll('.seat.away').length===3,null,{timeout:60000});
  console.log('Floor drops from roster and seats, automatic seating and simultaneous trips passed');
}

async function main() {
  const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  try {
    const errors = [];
    const page = await browser.newPage({viewport:{width:1440,height:900}});
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{ if (m.type()==='error') errors.push(m.text()); });
    await checkBreak(page,'sleep');
    await checkBreak(page,'meditate');
    await checkDirectDrag(page);
    await page.evaluate(()=>localStorage.clear());
    await checkFloor(page);
    await page.evaluate(()=>localStorage.clear());
    await checkOffice(page);
    await checkRipple(page);
    await checkResolution(page);
    await checkStage(page);
    assert.deepEqual(errors,[]);
    const phone=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
    await phone.goto(base+'office/');
    await phone.locator('#loading').waitFor({state:'hidden'});
    assert.equal(await phone.locator('#pause').getAttribute('title'),'Play animation');
    await phone.locator('.pick[data-id="pip"]').tap();
    await phone.locator('.seat[data-index="4"]').tap();
    assert.equal(await phone.locator('.pick.placed').count(),13);
    assert.equal(await phone.evaluate(()=>document.body.scrollWidth),390);
    console.log('Mobile tap placement and reduced motion passed');
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
