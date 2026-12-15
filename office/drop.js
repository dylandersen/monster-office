// Resolve the pointer ray against horizontal support surfaces in the same
// local coordinates as the furniture. Heights are measured from the floor.
import {catalog,local} from './layout.js';

const tops={
  desk:[1.15,1.97,.71,.96], meeting:[1.24,3.15,1.05,0],
  table:[.64,1.32,.8,0], sofa:[.79,2.64,1.22,0], ottoman:[.93,1,1,0],
  cart:[1.49,1.72,.79,0], shelf:[2.18,1.92,.58,0],
};

export function supportAt(items,ray) {
  let hit;
  for(const obj of items) {
    if(obj.type==='rug') continue;
    const [,width,depth,height]=catalog[obj.type];
    const [y,w,d,offset]=tops[obj.type]??[height,width/2,depth/2,0];
    if(hit && hit.y>=y) continue;
    const p=ray(y),center=local(obj,0,offset);
    const dx=p.x-center.x,dz=p.z-center.z,c=Math.cos(center.yaw),s=Math.sin(center.yaw);
    if(Math.abs(dx*c-dz*s)<=w && Math.abs(dx*s+dz*c)<=d) {
      hit={type:obj.type,x:p.x,z:p.z,y,center,c,s,w,d};
    }
  }
  if(hit) return hit;
  const {x,z}=ray(0);
  return {x,z,y:0};
}

function supported(top,x,z) {
  const dx=x-top.center.x,dz=z-top.center.z;
  const lip=top.type==='sofa'?.54:.21;
  return Math.abs(dx*top.c-dz*top.s)<top.w+lip && Math.abs(dx*top.s+dz*top.c)<top.d+lip;
}

// A fixed-step contact simulation, sampled by both the renderer and route
// predictor. Resolve vertical impulses separately from the slide toward an aisle.
const dt=1/120;
export function simulateDrop(top,landing) {
  const dx=landing.x-top.x,dz=landing.z-top.z;
  const distance=Math.hypot(dx,dz),sign=dx<0?-1:1;
  let y=top.y+1.65,vy=0,speed=0,travel=0,roll=0,spin=0,squash=0;
  let sliding=false,impact=-1;
  const frames=[];
  for(let i=0;i<720;i++) {
    const f=distance?travel/distance:1;
    const x=top.x+dx*f,z=top.z+dz*f;
    const level=top.y && supported(top,x,z)?top.y:0;
    const age=impact<0?0:(i-impact)*dt;
    const shake=Math.max(0,Math.sin(Math.PI*Math.min(1,Math.max(0,(age-.47)/.52))));
    frames.push({x,y,z,roll:roll+shake*.17*Math.sin(age*40),squash,yaw:shake*.42*Math.sin(age*32)});
    if(age>1 && distance-travel<.008 && y<.005) break;
    vy-=20*dt;
    y+=vy*dt;
    squash*=.85;
    if(y<=level && vy<0) {
      if(-vy>1.2) squash=Math.min(.29,-vy*.032);
      y=level;
      vy=vy< -1.2?-vy*(level?.22:.26):0;
      if(!sliding) {sliding=true;speed=Math.min(3.4,distance*3);}
      if(!level && impact<0) impact=i;
    }
    if(sliding) {
      const gap=distance-travel;
      speed+=Math.min(22,60*gap-14*speed)*dt;
      travel=Math.min(distance,travel+Math.max(0,speed)*dt);
    }
    const tilt=top.y?(impact<0?(sliding?(level?.28:1.3):0):age<.18?1.22:0):0;
    spin+=(115*(sign*tilt-roll)-17*spin)*dt;
    roll+=spin*dt;
  }
  frames.push({x:landing.x,y:0,z:landing.z,roll:0,squash:0,yaw:0});
  return {frames,duration:(frames.length-1)*dt};
}

export function sampleDrop(drop,time) {
  const frame=Math.min(time/dt,drop.frames.length-1), i=Math.floor(frame);
  const a=drop.frames[i], b=drop.frames[i+1]??a;
  const pose={falling:true};
  for(const key of ['x','y','z','roll','squash','yaw']) pose[key]=a[key]+(b[key]-a[key])*(frame-i);
  return pose;
}
