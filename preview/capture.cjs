// Run from the repository root, with 3d/serve.py on :4173 and @playwright/test on NODE_PATH.
const { chromium }=require('@playwright/test');
const { resolve }=require('node:path');
const { writeFileSync }=require('node:fs');
const { spawn }=require('node:child_process');
const { once }=require('node:events');
const assert=require('node:assert/strict');
const url=process.env.MONSTER_URL||'http://127.0.0.1:4173/';
const names=['headquarters','cafe','loft','lab','garden','roof'];
const dir=process.argv[3]||'preview';
const out=name=>resolve(dir,name);
async function stills(page){
  await page.setViewportSize({width:1440,height:900});
  await page.goto(url+'office/?floor=0&focus',{waitUntil:'networkidle'});
  async function snap(file){
    await page.waitForTimeout(1200);
    assert.equal(await page.locator('body.illustrated').count(),0);
    await page.screenshot({path:out(file+'.png'),animations:'disabled'});
  }
  await page.locator('#time').click();
  await snap(names[0]);
  for(let i=1;i<=5;i++){
    await page.keyboard.press(String(i));
    if(i===5)await page.locator('#time').click();
    await snap(names[i]);
  }
  await page.locator('#time').click();
  await page.locator('#time').click();
  await page.keyboard.press("4");
  await page.waitForTimeout(900);
  await page.evaluate(()=>{
    document.querySelector('.seat[data-index="0"]').click();
    document.getElementById('cheer').click();
  });
  await page.waitForTimeout(2690);
  await snap('sprig');
  await page.keyboard.press('3');
  await page.locator('#present').click();
  await page.setViewportSize({width:390,height:844});
  await snap('phone');
  // Draw the SVG portraits from the same design table used for the Blender exports.
  // Use a new document so the office's resize observers and animation
  // frame callbacks cannot run against the poster grid.
  await page.route('**/office/portraits.html',route=>route.fulfill({contentType:'text/html',body:
    '<link rel="stylesheet" href="../styles.css"><style>body{margin:0}*{box-sizing:border-box}</style><main id="posters"></main>'}));
  await page.goto(url+'office/portraits.html');
  await page.setViewportSize({width:1800,height:1110});
  await page.evaluate(async()=>{
    const {monsterList}=await import('../avatar/monsters.js');
    await import('../avatar/index.js');
    const grid=document.querySelector('#posters');
    grid.style='display:grid;grid-template-columns:repeat(10,1fr);grid-auto-rows:166px;gap:10px;padding:24px;align-content:center;min-height:100vh';
    for(const m of monsterList){
      const c=document.createElement('div');
      c.style='display:grid;justify-items:center;align-content:center;border-radius:25px;background:'+m.tile+';font-weight:700';
      c.innerHTML='<bot-avatar inline paused size="128" type="'+m.id+'"></bot-avatar>'+m.name;
      grid.append(c);
    }
  });
  await snap('roster');
}
async function movie(page,proof){
  await page.setViewportSize({width:1600,height:900});
  // A film gate with no editor chrome. Use the production world, path planner,
  // animations, cameras, lights and depth cache, stepping one 30 Hz frame at a time.
  await page.route('**/office/film.html',route=>route.fulfill({contentType:'text/html',body:
    '<style>body{margin:0}#scene{width:100vw;height:100vh}</style><div id="space"><canvas id="scene"></canvas><div id="loading"></div><span id="scale"></span></div>'}));
  await page.goto(url+'office/film.html');
  await page.evaluate(async()=>{
    const {createWorld}=await import('./world.js');
    const {building}=await import('./floors.js');
    const {starter,seatsFor}=await import('./layout.js');
    const {journey}=await import('./transit.js');
    let seed=41207;
    Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    let now=1,frame=0,queue=new Map(),error;
    window.requestAnimationFrame=fn=>{queue.set(++frame,fn);return frame};
    window.cancelAnimationFrame=n=>queue.delete(n);
    const step=(dt=1/30)=>{
      now+=dt*1000;
      const todo=[...queue.values()];queue.clear();
      todo.forEach(fn=>fn(now));
      if(error)throw error;
    };
    const canvas=document.querySelector('#scene');
    const rooms=building(starter());
    const world=createWorld(canvas,()=>{},e=>error=e,()=>{});
    world.resize();
    const photo=document.createElement('canvas');
    photo.width=1600;photo.height=900;
    const ctx=photo.getContext('2d');
    function background(a,b){
      const g=ctx.createRadialGradient(800,510,30,800,540,1040);
      g.addColorStop(0,a);g.addColorStop(1,b);return g;
    }
    const colors={morning:background('#fff4d8','#bbdedd'),cafe:background('#fff7d9','#f1c7b1'),night:background('#506577','#1b2c45')};
    let sky;
    window.prepare=async({floor,visit,center,start,play,night,event,weather,advance})=>{
      const room=rooms[floor];
      const trip=visit!=null?journey(rooms,1,visit,2):null;
      world.setFloor(floor,rooms,trip?{trip,returnHome:()=>{}}:null);
      world.climate(weather||0,night?2:1);
      sky=colors[night?'night':floor===0?'cafe':'morning'];
      step(0);await new Promise(r=>setTimeout(r,480));step(0);
      if(center)world.focus({x:center[0],y:center[1],z:center[2]},start);
      if(play!=null){
        const seat=seatsFor(room.items)[play];
        world.focus({...seat,y:seat.y+1.32},start);
        world.celebrate(room.people[play].id);
      }
      if(event!=null)world.perform(event);
      step(0);await new Promise(r=>setTimeout(r,320));step(0);
      if(advance)for(let i=0;i<Math.round(advance*30);i++)step();
    };
    window.renderFrame=({dz,save})=>{
      if(dz!==1)world.zoom(dz);
      step();
      if(!save)return;
      ctx.fillStyle=sky;ctx.fillRect(0,0,1600,900);ctx.drawImage(canvas,0,0);
      return photo.toDataURL('image/jpeg',.966).split(',')[1];
    };
  });
  const shots=[
    {floor:-1,sec:4},
    {floor:0,sec:2.5},
    {floor:0,sec:5,play:0,start:5.35,end:6.1},
    {floor:1,sec:3.5},
    {floor:1,sec:3.5,center:[-1.6,1.95,-6],start:5.1,end:5.6},
    {floor:-1,sec:7,visit:10,center:[27.7,21.2,10],start:2.93,advance:7.9},
    {floor:2,sec:2.5},
    {floor:2,sec:5.6,center:[-16,2,-4.35],start:3.75,end:4.55,event:0},
    {floor:3,sec:2.5},
    {floor:3,sec:5.6,play:0,start:5.4,end:6.4},
    {floor:4,sec:2.5,night:true},
    {floor:4,sec:9.8,night:true,center:[7,1.5,-1.25],start:2.77,end:5.25,event:0,advance:1},
    {floor:-1,sec:4,night:true,weather:2}
  ];
  const film=!proof&&spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-crf','20','-threads','6','-movflags','+faststart',out('headquarters.mp4')],{stdio:['pipe','ignore','inherit']});
  if(film)film.stdin.on('error',err=>console.error(err));
  for(const [index,shot] of shots.entries()){
    console.log('Shot',index,shot.floor);
    await page.evaluate(options=>prepare(options),shot);
    let previous=shot.start||1;
    const n=Math.round(shot.sec*30);
    for(let j=0;j<n;j++){
      const f=j/n;
      const zoom=(shot.start||1)+((shot.end||shot.start||1)-(shot.start||1))*f*f*(3-2*f);
      const save=!proof||j===Math.floor(n*.52);
      const data=await page.evaluate(args=>renderFrame(args),{dz:proof?1:zoom/previous,save});
      previous=zoom;
      if(!save)continue;
      const bytes=Buffer.from(data,'base64');
      if(proof)writeFileSync(out('shot-'+String(index).padStart(2,'0')+'.jpg'),bytes);
      else if(!film.stdin.write(bytes))await once(film.stdin,'drain');
    }
  }
  if(film){film.stdin.end();assert.equal((await once(film,'exit'))[0],0)}
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']});
  try{
    const page=await browser.newPage(),errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    if(process.argv[2]==='stills')await stills(page);
    else await movie(page,process.argv[2]==='proof');
    assert.deepEqual(errors,[]);
  }finally{await browser.close()}
})();
