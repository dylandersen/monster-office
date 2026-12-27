import {Group} from '../3d/vendor/stage-runtime.js';
import {props} from './props.js';
import {animateBreak} from './life.js';
import {navigation,planTrip,sampleTrip,routines,shuffle} from './routines.js';
import {pitch} from './floors.js';

// In the dollhouse the two floors used by a visitor are reserved for the
// whole round trip. Other levels get one independent errand at a time.
// Absolute seat indices keep duplicate IDs in separate rooms independent.
export function rounds(scene,rooms){
  let offset=0,wait=.65,turn=0;
  const levels=rooms.map(({items,people},i)=>{
    const slot={items,people,offset,i,bag:[]};
    offset+=people.length;
    return slot;
  });
  const roles=new Map();
  function start(s,reserved){
    const {i,items,people,offset}=s;
    const busy=new Set();
    people.forEach((p,index)=>{if(p && reserved(offset+index,p))busy.add(index)});
    const order=shuffle(people.map((p,j)=>p && !p.spot && !busy.has(j)?j:-1).filter(j=>j>=0));
    if(!order.length)return;
    s.nav??=navigation(items);
    if(!s.bag.length)s.bag=shuffle(routines.map((_,i)=>i));
    while(s.bag.length){
      const trip=planTrip(items,people,s.nav,s.bag.pop(),{order,busy});
      if(!trip)continue;
      if(!s.group){
        s.group=new Group();
        s.group.position.y=i*pitch;
        scene.add(s.group);
        s.assets=props(s.group);
      }
      trip.index+=offset;
      roles.set(trip.index,s);
      if(trip.partner>=0){
        trip.partner+=offset;
        roles.set(trip.partner,s);
      }
      s.time=0;s.trip=trip;
      return true;
    }
  }
  function tick(dt,lift,reserved){
    if(dt>0 && lift && (wait-=dt)<=0){
      for(let j=0;j<levels.length;j++){
        const s=levels[turn++%levels.length];
        if(s.trip || s.i===lift.from || s.i===lift.to)continue;
        if(start(s,reserved))break;
      }
      wait=1.5+Math.random()*1.2;
    }
    for(const s of levels){
      const {trip,assets}=s;
      if(!trip)continue;
      if((s.time+=dt)>=trip.duration){
        roles.delete(trip.index);roles.delete(trip.partner);
        s.trip=null;assets.hide();continue;
      }
      const p=sampleTrip(trip,s.time);
      p.grips=assets.pose(p,trip.action,s.time,trip.flair);
      s.point={...p,y:p.y+pitch*s.i,walking:!p.atStop && p.y<.19};
    }
  }
  function location(index){
    const s=roles.get(index);
    if(s?.trip.index===index)return s.point;
  }
  function animate(actor){
    const s=roles.get(actor.index);
    if(s)animateBreak(actor,s.trip,s.point,s.time);
  }
  function dispose(){
    for(const s of levels)if(s.group){s.assets.dispose();s.group.removeFromParent()}
    roles.clear();
  }
  return {tick,location,animate,dispose,busy:index=>roles.has(index),occupied:i=>!!levels[i].trip};
}
