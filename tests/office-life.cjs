// Node + jsdom, no WebGL. Run several minutes of the real scheduler.
const assert = require('node:assert/strict');
const {JSDOM} = require('jsdom');

async function main() {
  const {starter}=await import('../office/layout.js');
  const {officeLife}=await import('../office/life.js');
  const {navigation,planTrip,routines,findSeat}=await import('../office/routines.js');
  const {reactions}=await import('../office/reactions.js');
  const {monsters}=await import('../avatar/monsters.js');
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
  const scene=new Scene();
  const canvas=document.querySelector('canvas');
  const life=officeLife(scene,canvas,()=>[0,0],(i,v)=>{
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
  assert.equal(scene.children.length,0);

  const models={coffee:['coffeeMug'],tea:['teaCup'],water:['wateringCan'],dance:['record'],
    book:['book'],sketch:['pencil','sketchbook']};
  const nav=navigation(items);
  const preview=officeLife(scene,canvas,()=>[0,0],()=>{});
  preview.populate(items,people,[]);
  function checkBubble(key,actor) {
    const bubbles=document.querySelectorAll('.thought:not([hidden])');
    assert.equal(bubbles.length,1,key);
    assert.equal(bubbles[0].textContent,'');
    const img=bubbles[0].querySelector('img');
    assert.match(img.src,/^data:image\/webp;base64,UklGR/);
    assert.equal(img.src,reactions[key]);
    assert.ok(img.alt.startsWith(monsters[people[actor].id].name));
    assert.ok(!img.alt.includes('undefined'));
  }
  // Drive a single traveler directly, without starting unrelated trips.
  for(const kind of routines.keys()) {
    const trip=planTrip(items,people,nav,kind);
    preview.arrive(trip,people);
    preview.tick(trip.travel+1.25,[]);
    checkBubble(trip.call,trip.index);
    const visible=[];
    scene.traverseVisible(node=>{
      if(!node.isMesh || !node.name) return;
      visible.push(node.name);
      assert.ok(node.geometry.attributes.color.count>0);
    });
    assert.deepEqual(visible.sort(),models[trip.action]??[]);
    preview.tick(1.25,[]);
    checkBubble(trip.reply,trip.partner>=0?trip.partner:trip.index);
    preview.reset();
  }
  const arrival=findSeat(items,people,nav,{x:9.6,z:6.4},'pip');
  people[arrival.index]={id:'pip'};
  preview.arrive(arrival,people);
  preview.tick(.4,[]);
  checkBubble(arrival.call,arrival.index);
  preview.dispose();
  window.close();
  console.log('All 12 monsters participated, three concurrent trips, no consecutive repeats');
  console.log('All routine reactions, replies, arrival images and seven carried models passed');
}
main().catch(error=>{console.error(error);process.exitCode=1;});
