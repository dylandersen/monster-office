import { props } from './props.js';
import { reactions } from './reactions.js';
import { navigation, planTrip, sampleTrip, routines, shuffle, planDrop } from './routines.js';
import { monsters } from '../avatar/monsters.js';

const descriptions={
  coffee:'Coffee with heart-shaped foam', tea:'Green tea', watering:'Watering can',
  pages:'Open book', drawing:'Bonsai sketch', album:'Vinyl record',
  curious:'Curious', joy:'Laughing', happy:'Delighted', sleep:'Sleepy', wink:'Winking',
  idea:'Bright idea', love:'Love', star:'Great work', flower:'Blossom', bonsai:'Bonsai',
  music:'Enjoying the music', sun:'Sunshine', lotus:'Lotus', dream:'Sweet dreams',
  team:'Teammates', rainbow:'Rainbow',
};

// Each traveler owns their props, speech and clock. Reuse these across trips.
function traveler(scene,canvas,screen,onVisit) {
  const bubbles=[0,1].map(()=>{
    const bubble=document.createElement('span');
    bubble.className='thought';
    bubble.hidden=true;
    bubble.append(document.createElement('img'));
    canvas.parentElement.append(bubble);
    return bubble;
  });
  let trip, elapsed, point, assets;
  let visiting=false;
  function visit(value) {
    if(visiting===value) return;
    visiting=value;
    onVisit(trip.index,value?{home:trip.index,seat:trip.restIndex,activity:trip.action==='sleep'?'sleeping':'meditating'}:null);
  }
  function reset() {
    visit(false);
    assets?.hide();
    bubbles.forEach(el=>el.hidden=true);
    if(!trip) return;
    const el=canvas.parentElement.querySelector('.seat[data-index="'+trip.index+'"]');
    trip=null;
    if(el) {
      el.classList.remove('away');
      delete el.dataset.routine;
      el.style.translate='';
    }
  }
  function begin(next,people) {
    trip=next;
    point=sampleTrip(trip,0);
    assets??=props(scene);
    elapsed=0;

    for(const [i,index] of [trip.index,trip.partner].entries()) {
      if(index<0) continue;
      bubbles[i].dataset.speaker=monsters[people[index].id].name;
      delete bubbles[i].firstElementChild.dataset.reaction;
    }
  }
  function say(i,seat,key) {
    const el=bubbles[i];
    el.hidden=!reactions[key];
    if(el.hidden) return;
    const [x,y]=screen(seat.x,seat.y+(seat.meeting?1.51:2.07),seat.z);
    el.style.left=x+'px';
    el.style.top=y+'px';
    const img=el.firstElementChild;
    if(img.dataset.reaction!==key) {
      img.dataset.reaction=key;
      img.alt=el.dataset.speaker+' · '+trip.title+' · '+descriptions[key];
      img.src=reactions[key];
    }
  }
  return {
    reset,begin,
    get trip(){return trip;},
    get point(){return point;},
    // Compare routes in time so visitors can share an aisle at different times.
    crosses(other) {
      const end=Math.min(other.duration,trip.duration-elapsed);
      for(let t=0;t<end;t+=.08) {
        const a=sampleTrip(trip,elapsed+t), b=sampleTrip(other,t);
        if(Math.hypot(a.x-b.x,a.z-b.z)<1.64) return true;
      }
      return false;
    },
    dispose(){reset();assets?.dispose();bubbles.forEach(el=>el.remove());},
    tick(dt,blocked) {
      if(!trip) return;
      if(blocked?.id===trip.id) {
        bubbles.forEach(el=>el.hidden=true);
        assets.hide();
        return;
      }
      elapsed+=dt;
      if(elapsed>=trip.duration) {reset();return;}
      point=sampleTrip(trip,elapsed);
      visit(trip.rest && point.atStop);
      point.grips=assets.pose(point,trip.action,elapsed,trip.flair);
      const [x,y]=screen(point.x,point.y+.8,point.z);
      const [hx,hy]=screen(trip.home.x,trip.home.y+.8,trip.home.z);
      const hit=canvas.parentElement.querySelector('.seat[data-index="'+trip.index+'"]');
      if(hit && !hit.classList.contains('away')) {
        hit.classList.add('away');
        hit.dataset.routine=trip.action;
      }
      if(hit) hit.style.translate=(x-hx)+'px '+(y-hy)+'px';
      const t=point.phase;
      const talking=trip.partner>=0;
      say(0,point,point.atStop && t>.18 && t<trip.hold-.4 ?
        (t<1.85?trip.call:talking?'':trip.reply) : '');
      if(talking) say(1,trip.partnerSeat,point.atStop && t>1.95 && t<3.95?trip.reply:'');
    },
    pose(actor,seat) {
      const guest=trip && actor.index===trip.index;
      const host=trip && actor.index===trip.partner && point.atStop;
      if(!guest && !host) return;
      configure(actor,guest && !point.atStop?'idle':'listening');
      if(host) {
        const angle=Math.atan2(point.x-seat.x,point.z-seat.z)-seat.yaw;
        return {...seat,desk:false,yaw:seat.yaw+Math.atan2(Math.sin(angle),Math.cos(angle))*
          Math.min(1,point.phase*3,(trip.hold-point.phase)*3)*.82};
      }
      return guest?point:seat;
    },

    animate(actor) {
      if(!trip) return;
      const guest=actor.index===trip.index;
      if(!guest && actor.index!==trip.partner) return;
      const {action,hold}=trip;
      const t=point.phase;
      const model=actor.model;
      if(guest && point.falling) {
        model.rotation.z=point.roll;
        model.scale.y*=1-point.squash;
        model.scale.x*=1+point.squash*.55;
        return;
      }
      if(!point.atStop) {
        if(guest) model.rotation.z=Math.sin(elapsed*8.9)*.092;
        return;
      }
      const weight=Math.min(1,t*2,(hold-t)*2);
      const direction=trip.flair<.5?-1:1;
      if(action==='mirror') {
        const beat=Math.sin((t-(guest?0:.43))*5);
        model.rotation.z=direction*weight*beat*(guest?.39:-.32);
        model.scale.y*=1+weight*.09*beat;
      } else if(action==='hiccup') {
        const pulse=Math.max(0,Math.sin((t-.4)*(5+trip.flair)))**5;
        model.position.y+=weight*.56*pulse;
        model.rotation.x=-weight*.36*pulse;
        model.scale.y*=1+weight*.19*pulse;
      } else if(action==='spin') {
        const f=Math.max(0,Math.min(1,(t-.85)/2.25));
        model.rotation.y+=direction*2*Math.PI*(trip.flair>.65?3:2)*f*f*(3-2*f);
        model.rotation.z=weight*.26*Math.sin(t*10);
        model.position.y+=Math.sin(f*Math.PI)*.47;
      } else if(action==='sneeze') {
        const h=Math.max(0,1-Math.abs(t-1.9)/.32);
        model.rotation.x=weight*(t<1.6?-.33:.52*h);
        model.position.y+=.34*h;
        actor.body.material.uniforms.opening.value.multiplyScalar(1-h);
      } else if(action==='juggle') {
        model.rotation.z=weight*.13*Math.sin(t*7);
        model.rotation.x=-weight*.21;
      } else if(trip.partner>=0) {
        const speaking=guest?t<1.85:t>1.95;
        model.rotation.x=weight*Math.sin(t*(speaking?10:4))*(speaking?.13:.065);
        if(action==='compliment' && t>1.85) model.rotation.z=weight*Math.sin((t-1.85)*3)*.16;
        if(action==='laugh' && t>1.9) model.position.y+=weight*Math.abs(Math.sin(t*13))*.18;
      } else if(action==='sleep'||action==='meditate') {
        actor.body.material.uniforms.opening.value.multiplyScalar(1-.94*weight);
        model.rotation.z=weight*(action==='sleep'?.43:.025);
        model.scale.y*=1+weight*(.035*Math.sin(t*3)-(action==='sleep'?.18:0));
        if(action==='meditate') model.position.y+=weight*(.16+.08*Math.sin(t*3));
      } else if(action==='dance'||action==='stretch') {
        const beat=Math.sin(t*(action==='dance'?7:2));
        model.rotation.z=weight*beat*.32;
        if(action==='dance') model.position.y+=weight*Math.abs(beat)*.27;
        else model.scale.y*=1+.18*weight;
      } else {
        model.rotation.x=weight*(action==='sniff'?.38:.14)*Math.sin(t*4);
        if(action==='idea' && t>1.7) model.position.y+=Math.max(0,1-((t-2.05)/.35)**2)*.35;
        if(action==='book'||action==='sketch') model.rotation.y+=weight*Math.sin(t*4)*.15;
      }
    },
  };
}

function configure(actor,state) {
  if(actor.routineState===state) return;
  actor.motion.configure({state,inline:true,seated:true,animated:true});
  actor.routineState=state;
}

export function officeLife(scene,canvas,screen,onVisit) {
  let layout,nav,wait=2,bag=[],lastId,lastKind;
  const pool=[],turns=new Map(),lastAction=new Map();
  const requested=new URLSearchParams(window.location.search).get('event');
  const preview=routines.findIndex(row=>row[4]===requested || row[0]===requested);
  if(preview>=0) {bag.push(preview);wait=.5;}

  function active() { return pool.filter(slot=>slot.trip); }
  function reserved() { return new Set(active().map(s=>s.trip.restIndex)); }
  function start(trip,people) {
    let slot=pool.find(s=>!s.trip);
    if(!slot) {
      slot=traveler(scene,canvas,screen,onVisit);
      pool.push(slot);
    }
    trip.id=people[trip.index].id;
    slot.begin(trip,people);
    turns.set(trip.id,(turns.get(trip.id)??0)+1);
  }
  function begin(people,performing) {
    const moving=active();
    const conflicts=trip=>moving.some(slot=>slot.crosses(trip));
    const trips=moving.map(s=>s.trip);
    const busy=new Set(trips.flatMap(t=>[t.index,t.partner]));
    if(performing)people.forEach((p,i)=>{if(p && performing(i,p))busy.add(i)});
    const targets=new Set(trips.map(t=>t.targetId));
    const available=people.map((p,i)=>p && !p.spot && !busy.has(i)?i:-1).filter(i=>i>=0);
    // Reshuffle every round so a fair rotation never becomes a fixed order.
    const count=i=>turns.get(people[i].id)??0;
    shuffle(available).sort((a,b)=>count(a)-count(b));
    const solo=people.filter(Boolean).length===1;
    if(!bag.length) bag=shuffle(routines.map((_,i)=>i));
    const seats=reserved();
    for(let n=bag.length;n>0;n--) {
      const kind=bag.pop();
      const order=available.filter(i=>(solo || people[i].id!==lastId) && lastAction.get(people[i].id)!==kind);
      if(!order.length || kind===lastKind || trips.some(t=>t.kind===kind)) {bag.unshift(kind);continue;}
      const trip=planTrip(layout,people,nav,kind,{order,busy,targets,reserved:seats,conflicts});
      if(!trip) continue;
      start(trip,people);
      lastId=trip.id;
      lastKind=kind;
      lastAction.set(lastId,kind);
      return;
    }
    bag=[];
  }
  return {
    populate(items,people,previous) {
      for(const slot of active()) {
        const {index,partner,restIndex}=slot.trip;
        if(layout!==items || people.some(p=>p?.spot) || previous.some(p=>p?.spot) || people[index]!==previous[index] ||
          people[partner]!==previous[partner] || people[restIndex]) slot.reset();
      }
      if(layout!==items) {layout=items;nav=navigation(items);}
    },

    seek(point,id,people){return planDrop(layout,people,nav,point,id,reserved());},
    arrive(trip,people) {
      for(const slot of active()) if([slot.trip.index,slot.trip.partner].includes(trip.index)) slot.reset();
      start(trip,people);
    },
    reset(){pool.forEach(s=>s.reset());},
    dispose(){pool.forEach(s=>s.dispose());},
    tick(dt,people,blocked,performing) {
      if(!layout) return;
      if(!blocked && dt && active().length<3 && (wait-=dt)<=0) {
        begin(people,performing);
        wait=2.5+Math.random()*3.5;
      }
      for(const slot of pool) slot.tick(blocked?0:dt,blocked);
    },
    busy(index){return pool.some(s=>s.trip && (s.trip.index===index || s.trip.partner===index))},
    location(index){return pool.find(s=>s.trip && s.trip.index===index)?.point;},
    pose(actor,seat) {
      for(const slot of pool) {
        if(!slot.trip) continue;
        const pose=slot.pose(actor,seat);
        if(pose) return pose;
      }
      configure(actor,actor.state);
      return seat;
    },
    animate(actor){for(const slot of pool) slot.animate(actor);},
  };
}
