import assert from 'node:assert/strict';
import {starter,seatsFor} from '../office/layout.js';
import {findSeat,navigation,planTrip,sampleTrip,routines} from '../office/routines.js';

const {items,people}=starter();
const nav=navigation(items);
const seats=seatsFor(items);
const original=JSON.stringify({items,people});
assert.equal(routines.length,20);
for(const [kind,[name,type]] of routines.entries()) {
  const trip=planTrip(items,people,nav,kind);
  assert.ok(trip,name);
  assert.ok(seats[trip.index].desk);
  assert.equal(people[trip.index].state,'working');
  if(type==='desk'||type==='meeting') {
    assert.notEqual(trip.partner,trip.index);
    assert.ok(people[trip.partner]);
  }
  if(trip.rest) assert.equal(people[seats.findIndex(s=>s.name===trip.destination.name)],null);
  for(let t=0;t<trip.duration;t+=.04) {
    const {x,y,z,yaw}=sampleTrip(trip,t);
    assert.ok([x,y,z,yaw].every(Number.isFinite),name);
  }
  assert.ok(sampleTrip(trip,trip.travel+1).atStop);
  for(const t of [0,trip.duration]) {
    const p=sampleTrip(trip,t);
    for(const axis of ['x','y','z','yaw']) assert.ok(Math.abs(p[axis]-trip.home[axis])<1e-6,name);
  }
}
assert.equal(JSON.stringify({items,people}),original);
assert.equal(planTrip(items,[],nav,0),undefined);
assert.equal(planTrip(items,people.map(p=>p??{state:'idle'}),nav,2),undefined);
const bare=items.filter(o=>o.type!=='cart');
assert.equal(planTrip(bare,people,navigation(bare),0),undefined);
console.log('20 routines passed, including return to seat and missing destinations');

for(const [i,p] of people.entries()) {
  const trip=planTrip(items,people,nav,0,{order:[i]});
  assert.equal(trip?.index,i,seats[i].name+' has a clear exit');
  for(let t=trip.times[1];t<trip.travel;t+=.02) {
    const {x,z}=sampleTrip(trip,t);
    assert.ok(!nav.blocked(x,z),seats[i].name+' clipped furniture at '+x+','+z);
  }
}
const floor={x:9.6,z:6.4};
const arrival=findSeat(items,people,nav,floor,'pip');
assert.ok(arrival);
assert.equal(people[arrival.index],null);
assert.equal(sampleTrip(arrival,0).x,9.6);
for(const axis of ['x','y','z','yaw']) {
  assert.ok(Math.abs(sampleTrip(arrival,arrival.duration)[axis]-seats[arrival.index][axis])<1e-6);
}
const reserved=new Set([arrival.index]);
const other=findSeat(items,people,nav,floor,'moss',reserved);
assert.ok(other && other.index!==arrival.index && !people[other.index]);
assert.equal(findSeat(items,people,nav,items[0],'pip'),undefined);
assert.equal(findSeat(items,people,nav,{x:-40,z:1},'pip'),undefined);
const full=people.map(p=>p??{id:'occupied',state:'idle'});
assert.equal(findSeat(items,full,nav,floor,'pip'),undefined);
assert.equal(findSeat(items,full,nav,floor,'moss').index,0);
console.log('All starter seats have exits. Floor arrivals respect reservations, obstacles and capacity.');
