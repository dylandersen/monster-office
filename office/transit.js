import {navigation,approaches,route} from './routines.js';
import {seatsFor} from './layout.js';
import {pitch,landing,cab} from './floors.js';

// A visitor keeps the original seat. Reserve both seats until the round
// trip is over. Visits never mutate the saved arrangement.
const navs=new WeakMap();
function approach(room,index){
  let nav=navs.get(room.items);
  if(!nav){nav=navigation(room.items);navs.set(room.items,nav)}
  const seat=seatsFor(room.items)[index];
  if(!seat)return;
  const from=approaches(room.items.find(o=>o.id===seat.owner),seat);
  const path=route(nav,from,[landing]);
  if(path)return [seat,...path.map(({x,z})=>({x,y:0,z}))];
}
const smooth=x=>x*x*(3-2*x);
export function journey(rooms,from,index,to,stairs=false){
  if(!rooms[from]?.people[index] || from===to || !rooms[to])return;
  const a=approach(rooms[from],index);
  if(!a)return;
  const seats=seatsFor(rooms[to].items);
  const hosts=seats.map((s,i)=>({...s,i})).filter(s=>rooms[to].people[s.i]);
  const choices=seats.flatMap((s,slot)=>{
    if(rooms[to].people[slot])return [];
    const distance=h=>Math.hypot(h.x-s.x,h.z-s.z);
    const host=hosts.slice().sort((a,b)=>distance(a)-distance(b))[0];
    return [{slot,host,score:(host?distance(host):0)-s.x*.032}];
  });
  for(const {slot,host} of choices.sort((a,b)=>a.score-b.score)){
    const b=approach(rooms[to],slot);
    if(!b)continue;
    const points=[];
    function append(pt,f,time,kind='walk'){
      const p={...pt,y:(pt.y??0)+pitch*f,f,kind};
      const last=points.at(-1);
      p.t=last?last.t+(time??Math.max(.12,Math.hypot(last.x-p.x,last.z-p.z)/4.1)):0;
      points.push(p);
    }
    a.forEach((p,i)=>append(p,from,i===1?.86:null,i===1?'jump':'walk'));
    if(stairs && Math.abs(from-to)===1){
      const bottom=Math.min(from,to);
      const flight=[{x:34.24,z:6.9,y:0},...Array.from({length:22},(_,i)=>({
        x:i>=11?36.56:34.24,z:5.7-Math.min(i,21-i)*.97,y:i*.6+.57
      })),{x:36.56,z:6.9,y:pitch}];
      for(const p of from<to?flight:flight.reverse())append(p,bottom,undefined,'stairs');
    }else{
      // The doors face positive Z. Enter and leave through the front.
      for(const p of [{x:31,z:13.55},{x:cab.x,z:13.55},cab])append(p,from,undefined,'board');
      append(cab,from,.68,'close');
      append(cab,to,1.3+1.1*Math.abs(from-to),'ride');
      append(cab,to,.68,'open');
      for(const p of [{x:cab.x,z:13.55},{x:31,z:13.55}])append(p,to,undefined,'board');
    }
    b.reverse().forEach((p,i)=>append(p,to,i===b.length-1?.86:null,i===b.length-1?'jump':'walk'));
    const travel=points.at(-1).t;
    const neighbor=host && {...host,y:host.y+to*pitch,
      index:host.i+rooms.slice(0,to).reduce((total,r)=>total+r.people.length,0)};
    return {from,to,index,slot,points,travel,host:neighbor,duration:travel*2+4.6};
  }
}
export function tripPose(trip,time){
  const {duration,points,travel}=trip;
  const t=Math.max(0,Math.min(time,duration-time));
  if(t>=travel)return {...points.at(-1),kind:'visit',phase:time-travel};
  const i=points.findIndex(p=>p.t>t),a=points[i-1],b=points[i];
  const u=(t-a.t)/(b.t-a.t),jump=b.kind==='jump',ride=b.kind==='ride';
  const f=jump||ride?smooth(u):u;
  const reverse=time>duration/2;
  let yaw=ride||b.kind==='close'||b.kind==='open'?0:Math.atan2(b.x-a.x,b.z-a.z)+(reverse?Math.PI:0);
  return {x:a.x+(b.x-a.x)*f,z:a.z+(b.z-a.z)*f,yaw,
    y:a.y+(b.y-a.y)*f+(jump?Math.sin(u*Math.PI)*1.65:0),kind:b.kind,phase:u,
    walking:!jump&&!ride&&!['open','close'].includes(b.kind),reverse};
}

// The delivery changes with the departure floor. Hold the destination
// seat and its neighbor until the visitor has handed off their parcel.
// Both halves use the same tracked endpoints, independent of draw order.
export function delivery(show,actor,trip,pose,visitor){
  const a=pose,b=trip.host;
  if(!b){if(visitor)show.party(actor,pose.phase);return}
  const t=pose.phase;
  const smoothstep=u=>smooth(Math.min(1,Math.max(0,u)));
  const k=smoothstep(t/.53)*smoothstep((4.6-t)/.76);
  const f=smoothstep((t-1.09)/1.64),arc=Math.sin(f*Math.PI);
  const beat=Math.max(0,1-Math.abs(t-(visitor?.94:2.79))/.51);
  const x=a.x+f*(b.x-a.x),y=a.y+f*(b.y-a.y)+1.17+arc*1.87,z=a.z+f*(b.z-a.z)+.89;
  const {model,spine,facePose}=actor;
  const sign=visitor?1:-1;
  model.scale.y*=1-.17*beat;
  model.position.y+=Math.max(0,1-Math.abs(t-(visitor?1.32:3.21))/.47)*.34;
  spine[0]+=Math.sign(b.x-a.x)*sign*k*(.14+beat*.12);
  facePose[1]=.034*Math.tanh((x-model.position.x)*1.8)*k;
  facePose[2]=.029*arc;
  facePose[3]+=k*(.37+beat);
  if(!visitor)return;
  const ball=(color,u,v,w,l,h=l,d=l)=>show.ball(color,x+u*k,y+v*k,z+w*k,k*l,k*h,k*d);
  const box=(color,u,v,w,l,h,d,r=0)=>show.box(color,x+u*k,y+v*k,z+w*k,k*l,k*h,k*d,0,r);
  const cream=0xffedbd;
  if(trip.from===0){
    ball(0xfffbec,0,-.19,0,1.14,.18,.84);
    ball(0xbb763f,0,.03,0,.82,.36,.64);
    ball(0xffa5bb,0,.19,0,.75,.22,.59);
    ball(0xc13948,.09,.34,0,.21);
  }else if(trip.from===1){
    for(const s of [-1,1])box(cream,0,0,s*.2,1.15,.095,.52,.33*Math.cos(f*Math.PI));
    box(0xff9c4c,-.23,.17,0,.42,.28,.09,.34);
  }else if(trip.from===2){
    box(0x277e86,0,0,0,.91,.78,.64);
    box(0x194451,0,0,.33,.72,.34,.09);
    for(const s of [-1,1])ball(cream,s*.17,0,.41,.13);
    ball(0xffae55,0,.49,0,.22);
  }else if(trip.from===3){
    ball(0xc66f4c,0,-.08,0,.65,.63,.56);
    box(0xfaa257,0,.11,0,.76,.17,.66);
    for(const s of [-1,1])ball(0x78bd5b,.17*s,.33,0,.41,.48,.27);
    ball(0xffb0ce,0,.62,0,.45);
  }else{
    for(let j=0;j<3;j++)box(0xffde77,0,0,0,.27,1.1,.2,t*1.6+j*Math.PI/3);
  }
}
