// Exercise all authored actions through the real GLES uniforms and instanced props.
// Store the frame strips outside the repository for visual review.
const {chromium}=require('@playwright/test');
const {writeFileSync}=require('node:fs');
const {join}=require('node:path');
const {tmpdir}=require('node:os');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']});
  try{
    const p=await browser.newPage();
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    await p.goto((process.env.MONSTER_URL||'http://127.0.0.1:4173/')+'office/');
    await p.waitForSelector('#loading',{state:'hidden'});
    for(let page=0;page<4;page++){
      const url=await p.evaluate(async page=>{
        const T=await import('../3d/vendor/stage-runtime.js');
        const {createActor}=await import('../3d/clay.js');
        const {seatActor,fitActor}=await import('./seating.js');
        const {theater}=await import('./theater.js');
        const {ensemble}=await import('./ensemble.js');
        const {monsterList}=await import('../avatar/monsters.js');
        const {floorRoom}=await import('./floors.js');
        const scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,alpha:true});
        const batch=theater(scene),cast=ensemble(batch);
        const key=new T.DirectionalLight(0xfff3e4,1.7);
        key.position.set(-11,21,9);
        scene.add(key,new T.HemisphereLight(0xfffcf8,0xe5d6df,1.6));
        const group=page===3,w=group?268:166,h=136;
        const camera=new T.OrthographicCamera(-w/h*2.2,w/h*2.2,2.2,-2.2,.1,20);
        camera.position.set(.77,3.5,10);camera.lookAt(0,1.4,0);
        renderer.setSize(w,h);
        const sheet=document.createElement('canvas');sheet.width=w*6;sheet.height=h*10;
        const ctx=sheet.getContext('2d');
        ctx.fillStyle='#f0ebde';ctx.fillRect(0,0,sheet.width,sheet.height);
        for(let i=0;i<10;i++){
          const level=Math.floor(i/2),crew=new Map();
          const ids=group?floorRoom(level).people.filter(Boolean).slice(0,3).map(v=>v.id):[monsterList[page*10+30+i].id];
          for(const id of ids){
            const a=await createActor(id,false);
            fitActor(a,id);
            a.level=level;a.index=crew.size;a.state='idle';
            a.motion.configure({inline:true,animated:true,seated:true,state:'idle'});
            scene.add(a.model);crew.set(id,a);
          }
          if(group)cast.perform(i%2);else cast.cue(ids[0]);
          let before=0;
          for(const [j,t] of [.12,.84,1.54,2.6,3.82,5.46].entries()){
            batch.begin();
            for(const a of crew.values()){
              a.model.rotation.set(0,0,0);
              seatActor(a,{x:group?(a.index-1)*2.18:0,y:0,z:0,yaw:0},t-before);
            }
            cast.tick(t-before,crew,()=>false,level);
            for(const a of crew.values())cast.act(a);
            before=t;
            batch.end();renderer.render(scene,camera);
            if(renderer.getContext().getError())throw Error('WebGL error '+ids);
            ctx.drawImage(renderer.domElement,w*j,h*i);
            if(j===0){ctx.fillStyle='#173f36';ctx.font='bold 12px sans-serif';ctx.fillText(ids[0],4,h*i+15)}
          }
          for(const a of crew.values())a.dispose();
        }
        batch.dispose();renderer.dispose();renderer.forceContextLoss();
        return sheet.toDataURL();
      },page);
      const path=join(process.argv[2]||tmpdir(),'actions-'+page+'.png');
      writeFileSync(path,Buffer.from(url.split(',')[1],'base64'));console.log(path);
    }
    assert.deepEqual(errors,[]);
  }finally{await browser.close()}
})();
