// Authoring pass, never shipped as executable JS. Record the original workroom
// routes and grip matrices against the starter furniture. Playback skips routes that intersect
// moved objects or depend on a moved seat or destination. Elevator paths stay dynamic.
import {writeFileSync} from 'node:fs';
import {Scene,Vector2} from '../3d/vendor/stage-runtime.js';
import {props} from '../office/props.js';
import {animateBreak} from '../office/life.js';
import {routines,navigation,planTrip,sampleTrip} from '../office/routines.js';
import {floorRoom,levels} from '../office/floors.js';

export function bakeBreaks(out,geometry){
  const scene=new Scene(),assets=props(scene);
  const random=Math.random;
  let seed=4811;
  Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const covered=new Set();
  for(let i=0;i<levels.length;i++){
    const {items,people}=floorRoom(i);
    const nav=navigation(items),entries=[];
    for(const kind of routines.keys()){
      const order=people.map((p,i)=>p?i:null).filter(k=>k!=null);
      order.push(...order.splice(0,kind%order.length));
      const trip=planTrip(items,people,nav,kind,{order});
      if(!trip)continue;
      covered.add(kind);
      const frames=[];
      const name='break-'+i+'-'+kind+'.bin';
      for(let frame=0;frame<=Math.floor(trip.duration*30);frame++){
        const t=frame/30,p=sampleTrip(trip,t);
        const grips=assets.pose(p,trip.action,t,trip.flair);
        const figures=[];
        scene.updateMatrixWorld(true);
        scene.traverseVisible(node=>{
          if(!node.isMesh || node.material.transparent)return;
          figures.push(geometry(node.geometry),...node.material.color.toArray(),...node.matrixWorld.elements);
        });
        const model={position:{y:p.y},rotation:{x:0,y:p.yaw,z:0},scale:{x:1,y:1}};
        const open=new Vector2(1,1);
        const actor={model,index:trip.index,body:{material:{uniforms:{opening:{value:open}}}}};
        animateBreak(actor,trip,p,t);
        const gripsList=Object.values(grips??{});
        const width=p.width??(p.meeting?.72:1);
        frames.push(p.x,model.position.y,p.z,model.rotation.y,model.rotation.x,model.rotation.z,
          width*model.scale.x,model.scale.y*(p.height??width),open.x,Number(!p.atStop&&p.y<.2),
          gripsList.length,figures.length/20,...gripsList.flatMap(v=>v.toArray()),...figures);
      }
      if(!frames.every(Number.isFinite))throw Error('Invalid '+name);
      writeFileSync(out+name,Buffer.from(Float32Array.from(frames).buffer));
      entries.push({name,target:trip.targetId,index:trip.index,partner:trip.partner,rest:trip.restIndex,duration:trip.duration});
    }
    writeFileSync(out+'breaks-'+i+'.json',JSON.stringify({entries}));
  }
  if(covered.size!==routines.length)throw Error('Missing break animation');
  assets.dispose();Math.random=random;
}
