const {chromium}=require('@playwright/test');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-gpu','--enable-precise-memory-info','--ignore-gpu-blocklist']});
 try{
 const p=await b.newPage({viewport:{width:1440,height:900}});
 const c=await p.context().newCDPSession(p);
 p.on('pageerror',console.error);
 p.on("console",m=>{if(["warning","error"].includes(m.type()))console.log(m.text().slice(0,800))});
 await p.addInitScript(()=>{
 window.count=[0,0];
 for(const name of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){
 const proto=WebGL2RenderingContext.prototype, draw=proto[name];
 proto[name]=function(...a){if(this.canvas.id==='scene'){count[0]++;count[1]+=a[name.includes('Elements')?1:2]/3*(name.endsWith('Instanced')?a.at(-1):1)}return draw.apply(this,a)}
 }
 });
 await p.goto((process.env.MONSTER_URL||'http://127.0.0.1:4173/')+'office/'+(process.argv[2]||''));await p.waitForTimeout(4000);
 console.log(await p.evaluate(()=>{const gl=document.querySelector('#scene').getContext('webgl2');return [gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),navigator.userAgent,performance.getEntriesByType('navigation').concat(performance.getEntriesByType('resource')).reduce((s,e)=>s+e.encodedBodySize,0)]}));
 for(const rate of [1,4]){
 await c.send('Emulation.setCPUThrottlingRate',{rate});
 console.log(rate,await p.evaluate(()=>new Promise(resolve=>{
 const a=[];let last=0;
 function frame(t){
 if(last&&count[0])a.push([t-last,...count]);last=t;window.count=[0,0];
 if(!count[0] && document.body.classList.contains("illustrated"))return resolve("fallback");if(a.length<240){requestAnimationFrame(frame);return}
 const median=i=>a.map(f=>f[i]).sort((x,y)=>x-y)[120],ms=a.reduce((s,f)=>s+f[0],0)/a.length;
 resolve({ms,fps:1000/ms,p95:a.map(f=>f[0]).sort((x,y)=>x-y)[228],calls:median(1),triangles:median(2),heap:performance.memory.usedJSHeapSize})}requestAnimationFrame(frame)
 })));
 }
 }finally{await b.close()}
})();
