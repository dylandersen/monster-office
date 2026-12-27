import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {monsters} from '../avatar/monsters.js';
import {starter,seatsFor,valid,fits} from '../office/layout.js';
import {building,levels,pitch,restore} from '../office/floors.js';
import {journey,tripPose} from '../office/transit.js';
import {officeLife} from '../office/life.js';
import {Scene} from '../3d/vendor/stage-runtime.js';
const {JSDOM}=createRequire(import.meta.url)('jsdom');
const check=r=>valid(r,monsters);
const old=starter();
old.people[0]={id:'aurora',state:'reading'};
old.items[0].finish='pine';
const rooms=restore(undefined,old,check);
assert.deepEqual(rooms[1],old);
assert.equal(rooms.flatMap(r=>r.people).filter(p=>p?.id==='aurora').length,1);
const v6=JSON.parse(JSON.stringify({version:6,rooms}));
assert.deepEqual(restore(v6,starter(),check),rooms);
assert.deepEqual(restore(old,starter(),check),rooms);
const hq=building(starter());
assert.equal(hq.flatMap(r=>r.people).filter(Boolean).length,40);
const counts=[0,0];
for(const [i,r] of hq.entries()){
  assert.ok(check(r),levels[i]);
  const seats=seatsFor(r.items);
  for(const [index,p] of r.people.entries()){
    if(!p)continue;
    for(const to of hq.keys()){
      if(to===i)continue;
      for(const stairs of Math.abs(to-i)===1?[true,false]:[false]){
        const trip=journey(hq,i,index,to,stairs);
        assert.ok(trip,levels[i]+' '+p.id+' to '+levels[to]);
        assert.ok(!hq[to].people[trip.slot]);
        const poses=trip.points;
        assert.equal(poses.some(v=>v.kind==='stairs'),stairs);
        assert.equal(poses.some(v=>v.kind==='ride'),!stairs);
        const at=tripPose(trip,trip.travel+1);
        assert.equal(at.kind,'visit');
        assert.equal(at.y,seatsFor(hq[to].items)[trip.slot].y+to*pitch);
        let prev=tripPose(trip,0);
        for(let t=.05;t<trip.duration;t+=.05){
          const v=tripPose(trip,t);
          assert.ok(Math.hypot(v.x-prev.x,v.y-prev.y,v.z-prev.z)<.9,'discontinuous travel');
          prev=v;
        }
        const back=tripPose(trip,trip.duration);
        assert.equal(back.x,seats[index].x);
        assert.equal(back.y,seats[index].y+pitch*i);
        counts[+stairs]++;
      }
    }
  }
}
console.log('Round trips by lift and stairs',counts);
const full=structuredClone(hq);
full[2].people=full[2].people.map(p=>p??{id:'moss'});
assert.equal(journey(full,1,0,2),undefined);
// Reproducible half hour on every floor with the same scheduler and DOM as the game.
let seed=88731;
Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const {window}=new JSDOM('<div><canvas></canvas></div>');
globalThis.window=window;globalThis.document=window.document;
window.HTMLCanvasElement.prototype.getContext=()=>({createRadialGradient:()=>({addColorStop(){}}),fillRect(){}});
const canvas=document.querySelector('canvas');
for(const [floor,{items,people}] of hq.entries()){
  const scene=new Scene(), taken=new Map(), moving=new Map();
  let trips=0,min=Infinity,peak=0;
  const life=officeLife(scene,canvas,()=>[0,0],(i,v)=>{
    if(!v)taken.delete(i);
    else{
      assert.ok(!people[v.seat] && ![...taken.values()].includes(v.seat));
      taken.set(i,v.seat);
    }
  });
  life.populate(items,people,[]);
  for(let frame=0;frame<22500;frame++){
    life.tick(.08,people);
    const points=[];
    people.forEach((p,i)=>{
      if(!p)return;
      const v=life.location(i);
      if(!v){moving.delete(i);return}
      if(!moving.has(i)){moving.set(i,frame);trips++}
      assert.ok((frame-moving.get(i))*.08<70,'stuck traveler '+p.id);
      for(const b of points)min=Math.min(min,Math.hypot(v.x-b.x,v.z-b.z));
      points.push(v);
    });
    peak=Math.max(peak,points.length);
  }
  life.dispose();
  assert.equal(scene.children.length,0);
  console.log(levels[floor],trips,'trips, peak',peak,'minimum spacing',min.toFixed(3));
  assert.ok(trips>80 && min>=1.48);
}
window.close();
