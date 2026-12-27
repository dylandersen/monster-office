import {simulateDrop,sampleDrop} from './drop.js';
import {bounds, catalog, detail, local, seatsFor} from './layout.js';

// The first two lines of a conversation belong to different speakers.
export const routines = [
  ['Coffee run','cart','coffee','happy','coffee'],
  ['Ask a question','desk','curious','idea','chat'],
  ['Power nap','sofa','sleep','dream','sleep'],
  ['Water the bonsai','grove','watering','bonsai','water'],
  ['Pick a record','console','album','music','dance'],
  ['Brainstorm','board','curious','idea','idea'],
  ['Borrow a book','shelf','pages','happy','book'],
  ['Tea break','cart','tea','love','tea'],
  ['Give a compliment','desk','star','love','compliment'],
  ['Smell the flowers','plant','flower','love','sniff'],
  ['Stretch break','rug','sun','rainbow','stretch'],
  ['Check in with the team','meeting','team','star','nod'],
  ['Sketch the bonsai','grove','bonsai','drawing','sketch'],
  ['Share a joke','desk','wink','joy','laugh'],
  ['Meditate','ottoman','lotus','sun','meditate'],
  ['Juggle three balls','rug','curious','star','juggle'],
  ['Pollen sneeze','plant','flower','joy','sneeze'],
  ['Disco tornado','console','music','rainbow','spin'],
  ['Espresso hiccups','cart','coffee','curious','hiccup'],
  ['Copycat challenge','desk','wink','joy','mirror'],
];
const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
const facing=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
const mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>t*t*(3-2*t);
const turn=(a,b,t)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*t;
export const shuffle=list=>{
  for(let i=list.length-1;i>0;i--) {
    const j=Math.floor(Math.random()*(i+1));
    [list[i],list[j]]=[list[j],list[i]];
  }
  return list;
};

// Rasterize oriented footprints once per layout. Leave the rugs walkable.
export function navigation(items) {
  const obstacles=items.filter(o=>o.type!=='rug').map(o=>{
    const [,w,d]=catalog[o.type], yaw=o.turn*Math.PI/4;
    return {...o,cos:Math.cos(yaw),sin:Math.sin(yaw),w:w/2,d:d/2};
  });
  // Rounded clearance around the actual seat shells and desktops. The
  // extra margin covers the body's sway and the gap between path samples.
  function blocked(x,z,margin=0) {
    return obstacles.some(o=>{
      const dx=x-o.x,dz=z-o.z;
      if(Math.abs(dx)>o.w+o.d+1.5 || Math.abs(dz)>o.w+o.d+1.5) return false;
      const u=Math.abs(dx*o.cos-dz*o.sin), v=dx*o.sin+dz*o.cos;
      if(o.type==='plant') return u*u+v*v<(1.06+margin)**2;
      const near=(w,d,r,center=0)=>Math.max(0,u-w)**2+Math.max(0,Math.abs(v-center)-d)**2<(r+margin)**2;
      if(o.type==='desk') return near(1.97,.71,.8,.96) || near(.97,.85,.8,-.91);
      if(o.type==='meeting') {
        if(near(3.13,1.06,.8)) return true;
        const side=Math.min(u,Math.abs(u-1.81));
        return Math.max(0,side-.71)**2+Math.max(0,Math.abs(Math.abs(v)-1.85)-.8)**2<(.8+margin)**2;
      }
      if(o.type==='sofa') return near(2.72,1.33,.83);
      return near(o.w,o.d,.55);
    });
  }
  const step=.24, ox=Math.ceil(bounds.x/step), oz=Math.ceil(bounds.z/step);
  const columns=ox+Math.ceil(bounds.terrace/step)+1, rows=2*oz+1;
  const grid=new Map();
  for(let i=0;i<columns*rows;i++) {
    const x=(i%columns-ox)*step, z=(Math.floor(i/columns)-oz)*step;
    if(x< -bounds.x+.75 || x>bounds.terrace-.75 || Math.abs(z)>bounds.z-.75 ||
       (x>bounds.x-.75 && z<bounds.returnZ+.75)) continue;
    if(!blocked(x,z)) grid.set(i,{x,z,i});
  }
  // Cache narrow-passage tests across trips in the same layout.
  const links=new Map();
  function canCross(a,b) {
    const key=Math.min(a.i,b.i)*columns*rows+Math.max(a.i,b.i);
    if(!links.has(key)) links.set(key,!blocked((a.x+b.x)/2,(a.z+b.z)/2,.012));
    return links.get(key);
  }
  return {grid,columns,step,ox,oz,blocked,canCross};
}

export function approaches(obj,seat) {
  if(seat.desk) return [-1,1].map(sign=>local(obj,sign*2.11,-.93));
  if(seat.meeting || obj.type==='sofa') {
    const offset=seat.meeting?-2.05:2.32;
    const exits=[0,-.52,.52,-1,1].map(side=>({
      x:seat.x+Math.sin(seat.yaw)*offset+Math.cos(seat.yaw)*side,
      z:seat.z+Math.cos(seat.yaw)*offset-Math.sin(seat.yaw)*side,
    }));
    if(!seat.meeting) {
      const side=(seat.x-obj.x)*Math.cos(seat.yaw)-(seat.z-obj.z)*Math.sin(seat.yaw);
      exits.push(local(obj,Math.sign(side)*3.88,.28));
    }
    return exits;
  }
  return [0,1,2,3].map(i=>local(obj,1.8*Math.sin(i*Math.PI/2),1.8*Math.cos(i*Math.PI/2)));
}

export function route(nav,exits,goals) {
  const {grid,columns}=nav;

  const queue=[], previous=new Map();
  const exact=exits.length===1 && grid.get(exits[0].i)===exits[0];
  for(const cell of exact?exits:grid.values()) if(exact || exits.some(p=>distance(p,cell)<.43)) {
    queue.push(cell);
    previous.set(cell.i,null);
  }
  let end;
  for(let j=0;j<queue.length;j++) {
    const cell=queue[j];
    if(goals.some(goal=>distance(cell,goal)<.49)) {end=cell;break;}
    for(const dx of [-1,0,1]) for(const dz of [-columns,0,columns]) {
      const k=cell.i+dx+dz;
      if(!grid.has(k) || previous.has(k) || !grid.has(cell.i+dx) || !grid.has(cell.i+dz)) continue;
      const neighbor=grid.get(k);
      if(!nav.canCross(cell,neighbor)) continue;
      previous.set(k,cell);
      queue.push(grid.get(k));
    }
  }
  if(!end) return;
  const path=[];
  for(let cell=end;cell;cell=previous.get(cell.i)) path.unshift(cell);
  // Remove staircase turns only if the straight segment stays in free cells.
  const clear=(a,b)=>{
    const n=Math.ceil(distance(a,b)/.12);
    for(let j=1;j<n;j++) {
      const x=Math.round(mix(a.x,b.x,j/n)/nav.step)+nav.ox;
      const z=Math.round(mix(a.z,b.z,j/n)/nav.step)+nav.oz;
      if(!grid.has(x+z*columns) || nav.blocked(mix(a.x,b.x,j/n),mix(a.z,b.z,j/n),.015)) return false;
    }
    return true;
  };
  const points=[path[0]];
  for(let i=0;i<path.length-1;) {
    let j=path.length-1;
    while(j>i+1 && !clear(path[i],path[j])) j--;
    points.push(path[j]);
    i=j;
  }
  return points;
}

function timing(points,rest) {
  const times=[0];
  for(let i=1;i<points.length;i++) {
    const leap=i===1 || (rest && i===points.length-1);
    times.push(times[i-1]+(leap?.94:distance(points[i-1],points[i])/3.25));
  }
  return times;
}

export function floorCell(nav,{x,z}) {
  const cell=nav.grid.get(Math.round(x/nav.step)+nav.ox+(Math.round(z/nav.step)+nav.oz)*nav.columns);
  return cell && distance(cell,{x,z})<.24 ? cell : null;
}

// Plan from a vacant seat to the drop point, then play just the return leg.
export function findSeat(items,people,nav,drop,id,reserved=new Set()) {
  const cell=floorCell(nav,drop);
  if(!cell) return;
  const seats=seatsFor(items);
  const open=shuffle(seats.map((_,i)=>i).filter(i=>!reserved.has(i) && (!people[i] || people[i].id===id)));
  open.sort((i,j)=>Number(!!people[i])-Number(!!people[j]) || distance(seats[i],cell)-distance(seats[j],cell));
  for(const index of open) {
    const home=seats[index], obj=items.find(o=>o.id===home.owner);
    const path=route(nav,[cell],approaches(obj,home));
    if(!path) continue;
    const points=[home,...path.reverse().map(p=>({...p,y:0}))];
    const times=timing(points,false), travel=times.at(-1), hold=1.15;
    const destination={...points.at(-1),yaw:0};
    return {index,partner:-1,rest:false,restIndex:-1,home,points,times,travel,hold,destination,
      title:'Finding a seat',action:'arrive',call:'curious',duration:travel+hold};
  }
}

// Find an exit on the same connected floor as a free seat. In a custom
// layout a strip of floor can be completely cut off behind a row of desks.
export function planDrop(items,people,nav,top,id,reserved=new Set()) {
  const seats=seatsFor(items);
  const free=seats.some((_,i)=>!reserved.has(i) && (!people[i] || people[i].id===id));
  const standing=people.filter(p=>p?.spot && p.id!==id);
  // Favor a clear edge over the shortest slide through someone's chair.
  const nearby=seats.filter((seat,i)=>distance(seat,top)<5 && people[i]?.id!==id);
  function cost(cell) {
    const span=distance(cell,top);
    if(!top.y || !span) return span;
    if(span>5) return span+25;
    // A couch has a tall back and two bolsters. Exit over the front lip.
    let penalty=0;
    if(top.type==='sofa') {
      const x=cell.x-top.center.x,z=cell.z-top.center.z;
      if(x*top.s+z*top.c<1.6) penalty+=5;
      if(Math.abs(x*top.c-z*top.s)>2.1) penalty+=2;
    }
    const dx=(cell.x-top.x)/span,dz=(cell.z-top.z)/span;
    for(const seat of nearby) {
      const x=seat.x-top.x,z=seat.z-top.z;
      const along=Math.min(span,x*dx+z*dz);
      if(along<=0) continue;
      const gap=Math.hypot(x-along*dx,z-along*dz);
      penalty+=Math.max(0,1.5-gap)*(people[seats.indexOf(seat)]?4:1.6);
    }
    return span+penalty;
  }
  const candidates=[...nav.grid.values()].filter(c=>standing.every(p=>distance(c,p.spot)>1.7))
    .map(cell=>({cell,score:cost(cell)})).sort((a,b)=>a.score-b.score).map(entry=>entry.cell);
  const checked=new Set();
  if(free) for(const cell of candidates) {
    if(checked.has(cell.i)) continue;
    const trip=findSeat(items,people,nav,cell,id,reserved);
    if(trip) {
      const release=distance(cell,top)>5?{...cell,y:0}:top;
      trip.drop=simulateDrop(release,cell);
      trip.duration+=trip.drop.duration;
      return trip;
    }
    const queue=[cell.i];
    checked.add(cell.i);
    for(const i of queue) for(const step of [1,-1,nav.columns,-nav.columns]) {
      const k=i+step;
      if(nav.grid.has(k) && !checked.has(k) && nav.canCross(nav.grid.get(i),nav.grid.get(k))) {checked.add(k);queue.push(k);}
    }
  }
  const cell=candidates[0];
  if(!cell) return;
  const home={x:cell.x,y:0,z:cell.z,yaw:0,standing:true};
  const drop=simulateDrop(distance(cell,top)>5?home:top,home);
  return {index:people.length,partner:-1,restIndex:-1,rest:false,action:'arrive',call:'curious',
    title:'Looking around',home,destination:home,drop,travel:0,hold:1.15,duration:drop.duration+1.15};
}

export function planTrip(items,people,nav,kind,options={}) {
  const seats=seatsFor(items);
  const [title,type,call,reply,action]=routines[kind];
  const {busy=new Set(),reserved=new Set(),targets=new Set(),order}=options;
  const workers=order ? order.map(i=>seats[i]) :
    shuffle(seats.filter((s,i)=>s.desk && people[i]?.state==='working'));
  const destinations=shuffle(items.filter(o=>o.type===type && !targets.has(o.id)));
  for(const obj of destinations) {
    if(type==='cart' && detail(obj)!==Number(action==='tea')) continue;
    const target=seats.find((s,i)=>s.owner===obj.id && !busy.has(i) && !reserved.has(i) && (type==='desk'?people[i]:!people[i]));
    const team=seats.filter((s,i)=>s.owner===obj.id && !busy.has(i) && people[i]);
    if(type==='meeting' && !team.length) continue;
    const rest=type==='sofa'||type==='ottoman';
    if((rest || type==='desk') && !target) continue;
    const [,w,d]=catalog[type];
    let goals=[local(obj,0,d/2+.76),local(obj,w/2+.76,0),local(obj,-w/2-.76,0)];
    // Stand clear of the low branches so the mug or watering can stays in view.
    if(type==='grove') goals=[goals[0],local(obj,w/2+.76,1.05),local(obj,-w/2-.76,1.05)];
    if(action==='coffee') goals[0]=local(obj,-.85,d/2+.76);
    if(type==='desk') goals=[-1,1].map(sign=>local(obj,sign*2.12,-.95));
    if(rest) goals=approaches(obj,target);
    if(type==='rug') goals=[obj,...goals];
    for(const home of workers) {
      if(home.owner===obj.id) continue;
      const furniture=items.find(o=>o.id===home.owner);
      const path=route(nav,approaches(furniture,home),goals);
      if(!path) continue;
      const index=seats.indexOf(home);

      const start={...home}, stop=path.at(-1);
      const partnerSeat=type==='desk'?target:type==='meeting'?
        team.sort((a,b)=>distance(a,stop)-distance(b,stop))[0]:null;
      const partner=seats.indexOf(partnerSeat);
      const destination=rest?target:{...stop,y:0,yaw:facing(stop,partnerSeat??obj)};
      const points=[start,...path.map(p=>({...p,y:0}))];
      if(rest) points.push(destination);
      const times=timing(points,rest);
      const travel=times.at(-1), hold=(action==='sleep'?5.6:4.2)+Math.random()*.85;
      const flair=Math.random();
      const trip={kind,index,flair,targetId:obj.id,restIndex:rest?seats.indexOf(target):-1,partner,partnerSeat,title,action,call,reply,home,destination,points,times,travel,hold,rest,duration:2*travel+hold};
      if(!options.conflicts?.(trip)) return trip;
    }
  }
}

export function sampleTrip(trip,time) {
  const {points,times,travel,destination,rest,drop}=trip;
  const delay=drop?.duration??0;
  if(time<delay) return sampleDrop(drop,time);
  time-=delay;
  const duration=trip.duration-delay;
  if(trip.action==='arrive' && time<=trip.hold) {
    return {...destination,atStop:true,phase:time,yaw:.78*Math.sin(time*5.46)};
  }
  const returning=trip.action==='arrive' || time>travel+trip.hold;
  const t=Math.max(0,returning?duration-time:time);
  if(t>=travel) {
    const phase=time-travel;
    const pose={...destination,atStop:true,phase,returning:false};
    // Turn out from the counter once the drink or record is in hand.
    if(['coffee','tea','dance','book','spin','juggle','hiccup'].includes(trip.action)) {
      const weight=ease(Math.max(0,Math.min(1,(phase-.48)/.74,(trip.hold-phase)/.55)));
      pose.yaw=turn(destination.yaw,0,weight);
    }
    return pose;
  }
  let i=1;
  while(i<times.length-1 && t>times[i]) i++;
  const a=points[i-1], b=points[i];
  const u=(t-times[i-1])/(times[i]-times[i-1]);
  const leap=i===1 || (rest && i===points.length-1);
  // Lift first, cross the seat edge high, then lower onto the cushion.
  const f=leap?ease(Math.min(1,Math.max(0,(u-.13)/.74))):u;
  const seat=i===1?trip.home:destination;
  const lift=seat.meeting?1.86:seat.desk?1.14:1.56;
  const bounce=leap?Math.sin(Math.PI*u):Math.abs(Math.sin((t-.94)*8.9));
  let yaw=returning?facing(b,a):facing(a,b);
  // Ease the heading into each bend while keeping feet on the cleared path.
  if(i>1 && u<.5) {
    const prev=points[i-2];
    const angle=returning?facing(a,prev):facing(prev,a);
    yaw=turn(angle,yaw,ease(Math.min(1,.5+(t-times[i-1])/.3)));
  } else if(i<points.length-1 && u>=.5) {
    const next=points[i+1];
    const angle=returning?facing(next,b):facing(b,next);
    yaw=turn(yaw,angle,ease(Math.max(0,.5-(times[i]-t)/.3)));
  }
  if(t<.29) yaw=turn(trip.home.yaw,yaw,ease(t/.29));
  if(travel-t<.32) yaw=turn(destination.yaw,yaw,ease((travel-t)/.32));
  // Ease out of the smaller meeting-chair fit without popping to full size.
  const seated=leap?(i===1?1-f:f):0;
  const easeIn=ease(Math.max(0,1-(travel-t)/.32));
  const width=mix(.86,seat.meeting?.72:1,rest?seated:Math.max(seated,easeIn));
  return {x:mix(a.x,b.x,f),z:mix(a.z,b.z,f),yaw,width,
    height:seat.meeting?mix(1,.72,seated):1,
    y:mix(a.y,b.y,f)+bounce*(leap?lift:.16),bounce,returning};
}
