import { Color,InstancedMesh,MeshBasicMaterial,MeshLambertMaterial,Object3D,SphereGeometry,RoundedBoxGeometry } from '../3d/vendor/stage-runtime.js';
import { monsters } from '../avatar/monsters.js';
import { pitch,cab } from './floors.js';

// Two dynamic batches, including the feet, stage business and elevator.
const honey=0xf6bb51,cream=0xffeed0,cherry=0xda4f53,green=0x287061;
export function theater(scene){
  const material=new MeshLambertMaterial();
  const batches=[new SphereGeometry(.5,12,8),new RoundedBoxGeometry(1,1,1,1,.125)].map(g=>{
    const m=new InstancedMesh(g,material,512);
    m.frustumCulled=false;m.count=0;scene.add(m);return m;
  });
  const shadows=new InstancedMesh(batches[0].geometry,new MeshBasicMaterial({color:0x352839,transparent:true,opacity:.23,depthWrite:false}),12);
  shadows.frustumCulled=false;shadows.count=0;scene.add(shadows);
  const o=new Object3D(),ink=new Color();
  function paint(which,c,x,y,z,w,h=w,d=w,angle=0,roll=0,tilt=0){
    const m=batches[which];
    if(m.count>=512 || w<=0)return;
    o.position.set(x,y,z);o.rotation.set(tilt,angle,roll,'YXZ');o.scale.set(w,h,d);o.updateMatrix();
    m.setMatrixAt(m.count,o.matrix);m.setColorAt(m.count++,ink.set(c));
  }
  const ball=(...a)=>paint(0,...a),box=(...a)=>paint(1,...a);
  function ground(actor,seat,dance){
    if(shadows.count>=12)return;
    const r=1.53-.21*Math.max(0,actor.model.position.y-seat.y);
    o.position.set(seat.x,seat.y+.042,seat.z);o.rotation.set(0,0,0);o.scale.set(r,.021,r*.72);o.updateMatrix();
    shadows.setMatrixAt(shadows.count++,o.matrix);
    if(dance!=null){
      const step=actor.index*1.3+dance*7;
      for(const side of [-1,1])ball(monsters[actor.id].colors[1],seat.x+side*(.36+.09*Math.sin(step)),
        seat.y+.126+Math.max(0,side*Math.sin(step))*.25,seat.z+.15+side*.18*Math.cos(step),.36,.22,.4);
    }
  }
  function walk(actor,seat,time){
    const id=actor.id,c=monsters[id].colors[1];
    const {x,z,yaw:a}=seat,base=actor.model.position.y;
    const glide=['ripple','orbit','wisp','lumen','puddle','cirrus','halo','gale','nimbus','aurora'].includes(id);
    const speed=glide?5.2:['fig','boba','bloom'].includes(id)?7.4:9.8+id.length%4;
    const step=time*speed,beat=Math.sin(step);
    const lift=glide?.32+.11*beat:.105+Math.abs(beat)*.105;
    actor.model.position.y+=lift;
    actor.model.rotation.z=beat*(glide?.13:.075);
    actor.spine.set([beat*.105,.13,.21*Math.cos(step),.17*Math.sin(step-1.02)]);
    actor.facePose[1]=.012*Math.cos(step);
    const along=Math.sin(a),across=Math.cos(a);
    for(const s of [-1,1]){
      const foot=.11+.28*Math.cos(step)*s;
      if(!glide)ball(c,x+across*s*.33+along*foot,base+.11+Math.max(0,beat*s)*.245,z-along*s*.33+across*foot,.36,.24,.45,a);
      const swing=.22-.32*Math.cos(step)*s;
      if(!glide)ball(c,x+across*s*.64+along*swing,base+lift+.55+.09*beat*s,z-along*s*.64+across*swing,.33,.47,.35,a,0,beat*s*.39);
    }
  }
  const party=(actor,t)=>cake({ball,box},actor,t);
  return {
    walk,ground,party,ball,box,
    begin(){shadows.count=0;for(const m of batches)m.count=0},
    lift(levels,pose,time){
      for(let i=0;i<levels;i++){
        const y=i*pitch;
        const d=pose?Math.hypot(pose.x-cab.x,pose.z-cab.z,pose.y-y):99;
        const open=d<4.8 && ['board','open','close'].includes(pose.kind)?(pose.kind==='close'?1-pose.phase:pose.kind==='open'?pose.phase:Math.min(1,(4.8-d)*.72)):0;
        for(const s of [-1,1]){
          box(green,cab.x+s*(1+open*.87),y+2.29,12.27,1.97-open*1.74,4.58,.15);
          box(honey,cab.x+s*(.1+open*1.7),y+2.29,12.37,.06,4.17,.04);
        }
        for(let j=0;j<levels;j++)ball(j===i?honey:cream,35.4+(j-(levels-1)/2)*.31,y+5.1,12.66,.16,.16,.05);
        if(levels===1)box(honey,35.4,-.105,10,4.25,.2,4.25);
        const landing=pose?.kind==='ride' && Math.abs(pose.y-y)<1.35;
        for(const s of [-1,1]){
          box(landing?cream:honey,cab.x+s*.98,y+3.7,12.4,.6,.063,.05);
          for(const v of [-1,1])box(landing?cream:honey,cab.x+s*.98+v*.16,y+3.96,12.4,.45,.065,.051,0,-v*.62);
        }
        if(i<levels-1)for(const s of [-1,1])box(0x295551,35.4+s*2.21,y+9.1,7.81,.28,8.4,.31);
      }
      if(pose && ['ride','close','open'].includes(pose.kind) || pose?.kind==='board' && Math.abs(pose.z-10)<3.56 && pose.x===35.4){
        box(honey,35.4,pose.y-.1,10,4.12,.2,4);
        box(green,35.4,pose.y+1.55,8.17,4.12,3.35,.23);
        box(honey,35.4,pose.y+3.22,10,4.12,.2,4);
        for(const side of [-1,1])box(green,35.4+side*1.96,pose.y+1.55,10, .16,3.25,.16);
      }
    },
    end(){
      if(shadows.count)shadows.instanceMatrix.needsUpdate=true;
      for(const m of batches)if(m.count){
        m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true;
      }
    },
    dispose(){shadows.removeFromParent();shadows.material.dispose();shadows.dispose();for(const m of batches){m.removeFromParent();m.geometry.dispose();m.dispose()}material.dispose()}
  };
}
export function cake({ball,box},actor,t){
    // Blow out the little candle. A beat of quiet, then the paper shower.
    let {x,y,z}=actor.model.position;
    const c=monsters[actor.id].colors[1];
    const k=Math.min(1,t*2,(4.6-t)*2);
    const pulse=(center,w)=>Math.max(0,1-Math.abs(t-center)/w)**2;
    const puff=pulse(1.54,.44),leap=pulse(2.57,.63);
    actor.spine.set([.08*Math.sin(4*t)*k,.31*puff-.17*pulse(1,.52),.15*k*Math.sin(t*3),.25*k*Math.sin(6*t)]);
    actor.facePose[3]=k*Math.sin(t*10)+puff*1.6;
    actor.model.position.y+=leap*.61;
    actor.model.scale.y*=1-.14*pulse(2.1,.32)+.12*leap;
    const b=y+.32+.14*k+.08*Math.sin(t*4);
    const shift=-.53+.52*puff;
    x+=shift;
    for(const s of [-1,1])ball(c,x+s*.56,b,z+.72,.36*k,.35*k,.44*k);
    ball(cream,x,b,z+.98,1.4*k,.16*k,1.33*k);
    ball(0xbd6c43,x,b+.21*k,z+.98,.9*k,.59*k,.9*k);
    for(let j=0;j<8;j++)ball(0xffbac6,x+.3*k*Math.sin(.785*j),b+.41*k,z+.98+.3*k*Math.cos(.785*j),.37*k,.29*k,.37*k);
    box(cream,x,b+.72*k,z+.98,.095*k,.49*k,.1*k);
    if(t<1.6)ball(honey,x+puff*.16,b+1.07*k,z+.98+puff*.28,.16*k,.32*k,.16*k);
    const u=(t-1.98)/2.25;
    if(u>0&&u<1)for(let j=0;j<28;j++){
      const r=(1.25+j%5*.33)*u,angle=j*2.4;
      const h=(3+j%4*.55)*4*u*(1-u);
      box([cherry,honey,green,cream][j%4],x+r*Math.cos(angle),y+.55+h,z+r*Math.sin(angle),.105*k,.19*k,.07*k,u*10,j+u*9);
    }
  }
