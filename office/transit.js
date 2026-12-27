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
  for(const [slot] of seats.map((s,i)=>[i,s]).filter(([i])=>!rooms[to].people[i]).sort((a,b)=>b[1].x-a[1].x)){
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
    return {from,to,index,slot,points,travel,duration:travel*2+4.6};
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
