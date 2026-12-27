import { headphones } from './headphones.js';
import { fitOrbit } from './hands.js';
import { Box3, Vector3 } from '../3d/vendor/stage-runtime.js';

// Fit once per character. Keep only the bottom rim for per-frame seat contact.
// This also accounts for wings, loose tails and asymmetric squash poses.
export function fitActor(actor,id) {
  let body;
  actor.model.traverse(node=>{ if(node.isMesh) body=node; });
  if (id==='orbit') fitOrbit(actor,body);
  const bounds=new Box3().setFromObject(actor.model,true);
  const size=bounds.getSize(new Vector3());
  const scale=Math.min(1.86/size.x,1.78/size.y,1.68/size.z);
  const points=body.geometry.getAttribute('position').array;
  const bottom=[];
  for(let i=0;i<points.length;i+=3) {
    if(points[i+1] <= bounds.min.y+.36) bottom.push(points[i],points[i+1],points[i+2]);
  }
  actor.model.scale.setScalar(scale);
  Object.assign(actor,{id,scale,body,bottom:new Float32Array(bottom)});
}

export function seatActor(actor,seat,time) {
  const {model,body,bottom}=actor;
  model.scale.setScalar(actor.scale*(seat.meeting?(actor.id==='orbit'?.68:.72):1));
  if(seat.width) model.scale.set(actor.scale*seat.width,actor.scale*seat.height,actor.scale*seat.width);
  const shift=actor.id==='orbit' && !seat.desk ? (seat.meeting?.10:.27) : 0;
  model.position.set(seat.x+Math.sin(seat.yaw)*shift,seat.y,seat.z+Math.cos(seat.yaw)*shift);
  model.rotation.y=seat.yaw;
  if(actor.state==='listening') actor.headset??=headphones(actor);
  if(actor.headset) actor.headset.visible=actor.state==='listening';
  actor.update(time);
  body.updateWorldMatrix(true,false);
  const m=body.matrixWorld.elements;
  let lowest=Infinity;
  for(let i=0;i<bottom.length;i+=3) {
    lowest=Math.min(lowest,m[1]*bottom[i]+m[5]*bottom[i+1]+m[9]*bottom[i+2]);
  }
  model.position.y+=seat.y+.008-(m[13]+lowest);
}
