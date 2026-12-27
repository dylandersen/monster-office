import {approaches,navigation,route,sampleTrip} from './routines.js';
import {local,seatsFor} from './layout.js';
import {duration} from './signatures.js';

const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
export const stations=[[-2.28,1.02],[2.28,1.02],[-1.14,-1.21],[1.14,-1.21],[0,1.02]];
// A clear rug becomes a stage. Table rugs stay usable for other activities.
// Test the entire inbound move against partners, including the wait for
// stragglers. Reversing the same timetable guarantees a clear exit.
export function formation(items,people){
  const seats=seatsFor(items,people), nav=navigation(items);
  const rugs=items.filter(o=>o.type==='rug').map(rug=>stations.map(([x,z])=>local(rug,x,z)).filter(p=>!nav.blocked(p.x,p.z,.23)));
  const marks=rugs.sort((a,b)=>b.length-a.length)[0];
  if(!marks || marks.length<2)return;
  const cast=new Map();
  function at(track,t){
    const u=t-track.delay;
    if(u<=0)return track.home;
    if(u>=track.travel)return track.destination;
    return {...sampleTrip(track,u),walking:u>.94};
  }
  function clear(track){
    for(const other of cast.values()){
      const until=Math.max(track.delay+track.travel,other.delay+other.travel);
      for(let t=0;t<=until+.05;t+=.05)
        if(distance(at(track,t),at(other,t))<1.88)return false;
    }
    return true;
  }
  for(const mark of marks){
    const options=seats.map((s,i)=>i).filter(i=>people[i] && !cast.has(i) && !seats[i].standing)
      .sort((a,b)=>distance(mark,seats[a])-distance(mark,seats[b]));
    for(const i of options){
      const home=seats[i],obj=items.find(o=>o.id===home.owner);
      const path=route(nav,approaches(obj,home),[mark]);
      if(!path)continue;
      const points=[home,...path.map(p=>({...p,y:0})),{...mark,y:0}];
      const times=[0,.94];
      for(let j=2;j<points.length;j++)times.push(times.at(-1)+Math.max(.04,distance(points[j-1],points[j])/3.7));
      const travel=times.at(-1);
      if(travel>6)continue;
      const track={points,times,home,destination:points.at(-1),travel,hold:duration,duration:2*travel+duration};
      for(let delay=0;delay<=2.4;delay+=.3){
        track.delay=delay;
        if(clear(track)){cast.set(i,track);break}
      }
      if(cast.has(i))break;
    }
  }
  if(cast.size<2)return;
  const start=Math.max(...[...cast.values()].map(a=>a.delay+a.travel));
  const finish=start*2+duration;
  return {cast,start,finish,pose(index,t){
    const track=cast.get(index);
    if(!track)return;
    const p=at(track,Math.min(t,finish-t));
    if(t>start+duration && p!==track.destination && p!==track.home)
      return {...p,yaw:sampleTrip(track,track.duration-(finish-t-track.delay)).yaw};
    return p;
  }};
}
