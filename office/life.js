import {
  Group, Mesh, MeshBasicMaterial, MeshLambertMaterial, CylinderGeometry, TorusGeometry, SphereGeometry,
  RoundedBoxGeometry, PlaneGeometry, CanvasTexture,
} from '../3d/vendor/stage-runtime.js';
import { navigation, planTrip, sampleTrip, routines, shuffle, floorCell, findSeat } from './routines.js';
import { monsters } from '../avatar/monsters.js';

function props(scene) {
  const cup=new Group(), book=new Group(), water=new Group();
  function add(parent,geometry,color,x,y,z) {
    const mesh=new Mesh(geometry,new MeshLambertMaterial({color}));
    mesh.position.set(x,y,z);
    parent.add(mesh);
    return mesh;
  }
  add(cup,new CylinderGeometry(.168,.132,.31,32),0xe69156,0,0,0);
  add(cup,new TorusGeometry(.158,.018,10,32),0xffedd3,0,.153,0).rotation.x=Math.PI/2;
  add(cup,new TorusGeometry(.092,.031,10,24),0xffd49b,.17,0,0);
  const drink=add(cup,new CylinderGeometry(.144,.144,.01,32),0x5e311d,0,.153,0);
  for(const side of [-1,1]) {
    const page=new Group();
    book.add(page);
    page.rotation.y=side*.38;
    add(page,new RoundedBoxGeometry(.36,.46,.06,2,.025),0x22564c,side*.18,0,0);
    add(page,new RoundedBoxGeometry(.33,.42,.05,2,.02),0xffecc3,side*.18,0,-.035);
  }
  const pencil=new Group();
  book.add(pencil);
  add(pencil,new CylinderGeometry(.022,.022,.38,8),0xf19828,0,.19,0);
  add(pencil,new CylinderGeometry(.022,0,.07,8),0x453022,0,-.035,0);
  pencil.rotation.set(-.53,0,-.4);
  for(let i=0;i<9;i++) add(water,new SphereGeometry(.042,8,6),0x84dbff,0,0,0);
  const stamp=document.createElement('canvas');
  stamp.width=stamp.height=64;
  const ctx=stamp.getContext('2d');
  const fade=ctx.createRadialGradient(32,32,2,32,32,32);
  fade.addColorStop(0,'#24102288');
  fade.addColorStop(1,'#24102200');
  ctx.fillStyle=fade;
  ctx.fillRect(0,0,64,64);
  const shadow=new Mesh(new PlaneGeometry(2.2,1.7),new MeshBasicMaterial({
    map:new CanvasTexture(stamp),transparent:true,depthWrite:false,
  }));
  shadow.rotation.x=-Math.PI/2;
  const group=new Group();
  group.add(cup,book,water,shadow);
  scene.add(group);
  return {
    hide(){ group.visible=false; },
    pose(p,action,time) {
      group.visible=true;
      shadow.visible=p.y<.73;
      shadow.position.set(p.x,.045,p.z);
      shadow.material.opacity=Math.max(0,1-p.y);
      const t=p.phase??0;
      const drinking=action==='coffee'||action==='tea';
      const pour=action==='water' && t>.7 && t<3.5;
      const holding=(p.atStop && t>.52) || p.returning;
      cup.visible=(drinking && holding) || pour;
      book.visible=(action==='sketch' && p.atStop) || (action==='book' && holding);
      pencil.visible=action==='sketch';
      if(pencil.visible) pencil.position.set(.16+.1*Math.sin(t*9),.08*Math.cos(t*6),-.17);
      water.visible=pour;
      drink.material.color.setHex(action==='tea'?0x9baf46:0x583522);
      const sip=drinking && t>1.15 ? Math.max(0,Math.sin((t-1.15)*3.5)) : 0;
      const yaw=p.yaw, reach=pour?1.05:.79-.17*sip;
      for(const prop of [cup,book]) {
        prop.position.set(p.x+Math.sin(yaw)*reach+.31*Math.cos(yaw),p.y+(pour?1.57:.57)+sip*.32,
          p.z+Math.cos(yaw)*reach-.31*Math.sin(yaw));
        prop.rotation.set(pour?1.15:-sip*.54,yaw,0,'YXZ');
      }
      water.position.copy(cup.position);
      water.rotation.y=yaw;
      water.children.forEach((drop,i)=>{
        const f=(time*1.9+i/9)%1;
        drop.position.set(.08*Math.sin(i*3),.08-.6*f*f,.18+.78*f);
      });
    },
    dispose(){
      group.removeFromParent();
      group.traverse(o=>{
        o.geometry?.dispose();
        o.material?.map?.dispose();
        o.material?.dispose();
      });
    },
  };
}

// Each traveler owns their props, speech and clock. Reuse these across trips.
function traveler(scene,canvas,screen,onVisit) {
  const bubbles=[0,1].map(()=>{
    const bubble=document.createElement('span');
    bubble.className='thought';
    bubble.hidden=true;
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

    const label=monsters[people[trip.index].id].name+' · '+trip.title;
    bubbles[0].setAttribute('aria-label',label);
  }
  function say(i,seat,text) {
    const el=bubbles[i];
    el.hidden=!text;
    if(!text) return;
    const [x,y]=screen(seat.x,seat.y+1.87,seat.z);
    el.style.left=x+'px';
    el.style.top=y+'px';
    if(el.textContent!==text) el.textContent=text;
  }
  return {
    reset,begin,
    get trip(){return trip;},
    get point(){return point;},
    // Compare routes in time so visitors can share an aisle at different times.
    crosses(other) {
      const end=Math.min(other.duration,trip.duration-elapsed);
      for(let t=0;t<end;t+=.22) {
        const a=sampleTrip(trip,elapsed+t), b=sampleTrip(other,t);
        if(Math.hypot(a.x-b.x,a.z-b.z)<1.22) return true;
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
      assets.pose(point,trip.action,elapsed);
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
      if(!point.atStop) {
        if(guest) model.rotation.z=Math.sin(elapsed*8.9)*.092;
        return;
      }
      const weight=Math.min(1,t*2,(hold-t)*2);
      if(trip.partner>=0) {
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
  function begin(people) {
    const moving=active();
    const conflicts=trip=>moving.some(slot=>slot.crosses(trip));
    const trips=moving.map(s=>s.trip);
    const busy=new Set(trips.flatMap(t=>[t.index,t.partner]));
    const targets=new Set(trips.map(t=>t.targetId));
    const available=people.map((p,i)=>p && !busy.has(i)?i:-1).filter(i=>i>=0);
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
        if(layout!==items || people[index]!==previous[index] ||
          people[partner]!==previous[partner] || people[restIndex]) slot.reset();
      }
      if(layout!==items) {layout=items;nav=navigation(items);}
    },
    floor(point){return nav && floorCell(nav,point);},
    seek(point,id,people){return findSeat(layout,people,nav,point,id,reserved());},
    arrive(trip,people) {
      for(const slot of active()) if([slot.trip.index,slot.trip.partner].includes(trip.index)) slot.reset();
      start(trip,people);
    },
    reset(){pool.forEach(s=>s.reset());},
    dispose(){pool.forEach(s=>s.dispose());},
    tick(dt,people,blocked) {
      if(!layout) return;
      if(!blocked && dt && active().length<3 && (wait-=dt)<=0) {
        begin(people);
        wait=2.5+Math.random()*3.5;
      }
      for(const slot of pool) slot.tick(blocked?0:dt,blocked);
    },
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
