// Node + jsdom, no WebGL. Run several minutes of the real scheduler.
const assert = require('node:assert/strict');
const {JSDOM} = require('jsdom');

async function main() {
  const {starter}=await import('../office/layout.js');
  const {officeLife}=await import('../office/life.js');
  const {Scene}=await import('../3d/vendor/stage-runtime.js');
  const {items,people}=starter();
  const buttons=people.map((_,i)=>'<button class="seat" data-index="'+i+'"></button>');
  const {window}=new JSDOM('<div><canvas></canvas>'+buttons.join('')+'</div>');
  global.window=window;
  global.document=window.document;
  window.HTMLCanvasElement.prototype.getContext=()=>({
    createRadialGradient:()=>({addColorStop(){}}),fillRect(){},
  });
  const visits=new Map();
  const life=officeLife(new Scene(),document.querySelector('canvas'),()=>[0,0],(i,v)=>{
    if(v) {
      assert.ok(!people[v.seat] && ![...visits.values()].includes(v.seat));
      visits.set(i,v.seat);
    } else visits.delete(i);
  });
  const actions=new Map();
  let previous=new Set(),last,max=0;
  life.populate(items,people,[]);
  for(let frame=0;frame<4000;frame++) {
    life.tick(.12,people);
    const now=new Set(document.querySelectorAll('.away'));
    max=Math.max(max,now.size);
    for(const el of now) if(!previous.has(el)) {
      const {index,routine}=el.dataset;
      assert.notEqual(index,last,'same monster twice in a row');
      assert.notEqual(actions.get(index),routine,'repeated the same personal routine');
      actions.set(index,routine);
      last=index;
    }
    previous=now;
  }
  assert.equal(max,3);
  assert.equal(actions.size,people.filter(Boolean).length);
  life.dispose();
  assert.equal(visits.size,0);
  assert.equal(document.querySelectorAll('.away,.thought').length,0);
  window.close();
  console.log('All 12 monsters participated, three concurrent trips, no consecutive repeats');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
