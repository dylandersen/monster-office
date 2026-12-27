// Run against the local guide server after rebuilding both standalone pages.
const {chromium}=require('@playwright/test');
const {resolve}=require('node:path');
const {readFileSync,statSync}=require('node:fs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const url=(process.env.MONSTER_URL||'http://127.0.0.1:4173/')+'office/';
const file=name=>resolve(__dirname,'../downloads/monster-office-'+name+'.html');
(async()=>{
  const {starter}=await import('../office/layout.js');
  const saved=starter();
  saved.people[0]={id:'aurora',state:'reading'};
  saved.items[0].finish='pine';
  const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']});
  try{
    const p=await browser.newPage({viewport:{width:1440,height:900}});
    p.setDefaultTimeout(12000);
    const errors=[],models=new Set();
    p.on('pageerror',e=>errors.push(e.message));
    p.on('request',r=>{
      const u=new URL(r.url());
      if(u.pathname.endsWith('.glb'))models.add(u.pathname);
    });
    await p.addInitScript(room=>{
      if(location.protocol.startsWith('http'))localStorage.setItem('monster-office.room.v5',JSON.stringify(room));
    },saved);
    async function open(url){
      await p.goto(url,{waitUntil:'networkidle'});
      await p.waitForSelector('#loading',{state:'hidden'});
      assert.equal(await p.locator('body.illustrated').count(),0);
      assert.ok(await p.evaluate(()=>!!document.querySelector('#scene').getContext('webgl2')));
    }
    await open(url+'?floor=4');
    const archive=await p.evaluate(()=>JSON.parse(localStorage.getItem('monster-office.hq.v6')));
    assert.equal(archive.version,6);
    assert.deepEqual(archive.rooms[1],saved);
    assert.equal(archive.rooms.length,5);
    const garden=archive.rooms[3].people.filter(Boolean).map(p=>p.id);
    assert.equal(models.size,garden.length,[...models].join(' '));
    for(const id of garden)assert.ok(models.has('/3d/models/small/'+id+'.glb'));
    console.log('Legacy room migrated intact. Only seven compact Garden models at startup.');
    for(const key of '012345'){
      await p.keyboard.press(key);
      await p.waitForSelector('body[data-floor="'+(Number(key)-1)+'"]');
    }
    const click=id=>p.locator('#'+id).click();
    const pressed=id=>p.locator('#'+id).getAttribute('aria-pressed');
    assert.equal(await pressed('sound'),'false');
    for(const id of ['weather','time','sound']){
      await click(id);
      assert.equal(await pressed(id),'true');
    }
    await click('sound');
    assert.equal(await pressed('sound'),'false');
    await p.evaluate(()=>{
      const team=document.querySelector('#team');
      team.value='act0';
      team.dispatchEvent(new Event('change',{bubbles:true}));
    });
    const [photo]=await Promise.all([p.waitForEvent('download'),click('photo')]);
    const png=readFileSync(await photo.path());
    assert.equal(png.toString('ascii',1,4),'PNG');
    assert.ok(png.readUInt32BE(16)>800 && png.length>100000);
    console.log('Keyboard, settings, team scene and clean photo',png.readUInt32BE(16),png.readUInt32BE(20));
    await p.keyboard.press('4');
    await p.locator('.seat[data-index="0"]:enabled').click();
    await click('ride');
    await p.waitForSelector('body.tower');
    await p.waitForFunction(()=>!!document.querySelector('body[data-floor="3"]'),null,{timeout:95000});
    console.log('Elevator visitor came back to the garden.');
    const network=[];
    p.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())});
    await p.context().setOffline(true);
    assert.ok(statSync(file('workroom')).size<25e6);
    await open(pathToFileURL(file('workroom')).href);
    await p.keyboard.press('0');
    await p.waitForSelector('body.tower');
    await p.keyboard.press('1');
    await p.waitForSelector('body[data-floor="0"]');
    await p.goto(pathToFileURL(file('studio')).href,{waitUntil:'networkidle'});
    await p.waitForSelector('#model-download[download="moss.glb"]');
    assert.deepEqual(network,[]);
    assert.deepEqual(errors,[]);
    console.log('Both offline downloads ran without requests or errors.');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
