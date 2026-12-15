import assert from 'node:assert/strict';
import {starter,expandOffice,seatsFor,valid,local} from '../office/layout.js';
import {monsters} from '../avatar/monsters.js';
import {navigation,planDrop,sampleTrip,floorCell} from '../office/routines.js';
import {supportAt} from '../office/drop.js';

const room=starter(),{items,people}=room;
assert.ok(valid(room,monsters));
assert.equal(people.length,35);
const old={items:items.slice(0,37),people:people.slice(0,19)};
assert.deepEqual(expandOffice(old),room);
const nav=navigation(items);
const original=JSON.stringify(room);
for(const obj of items.filter(o=>['desk','table','meeting','sofa','cart'].includes(o.type))) {
  const surface=supportAt(items,()=>local(obj,0,obj.type==='desk'?1:0));
  assert.ok(surface.y>0);
  const trip=planDrop(items,people,nav,surface,'pip');
  assert.ok(trip && !people[trip.index]);
  const {frames,duration}=trip.drop;
  assert.ok(frames.some(p=>p.y===surface.y),'contacts the top');
  assert.ok(frames.every(p=>p.y>=0));
  assert.ok(frames.some(p=>Math.abs(p.roll)>1),'tumbles off the edge');
  assert.ok(frames.some(p=>p.y===0 && p.squash>0),'absorbs floor impact');
  assert.ok(frames.some(p=>p.y===0 && Math.abs(p.yaw)>.2),'shakes off');
  assert.equal(frames.at(-1).roll,0);
  assert.ok(floorCell(nav,frames.at(-1)));
  assert.ok(sampleTrip(trip,duration+.1).atStop);
  const end=sampleTrip(trip,trip.duration);
  assert.equal(end.x,trip.home.x);
  assert.equal(end.z,trip.home.z);
}
assert.equal(JSON.stringify(room),original);
const empty=planDrop([],[],navigation([]),{x:0,z:0,y:0},'pip');
assert.ok(empty.home.standing);
const overflow=[{id:'pip',state:'idle',spot:{x:empty.home.x,z:empty.home.z}}];
assert.ok(valid({items:[],people:overflow},monsters));
assert.equal(seatsFor([],overflow).length,1);
console.log('Expansion, migration, furniture impacts, shake-off, seat arrival and standing room passed');
