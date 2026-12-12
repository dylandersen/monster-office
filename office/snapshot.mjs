// Export the same instanced room and posed characters into an editable Blender scene.
import {readFileSync,writeFileSync} from 'node:fs';
import { GLTFLoader, Scene, Matrix4, Color } from '../3d/vendor/stage-runtime.js';
import { starter, seatsFor } from './layout.js';
import { createActor } from '../3d/clay.js';
import { furnish } from './furniture.js';
import { fitActor,seatActor } from './seating.js';
import { createHands } from './hands.js';

globalThis.document={createElement:()=>({getContext:()=>({
  createRadialGradient:()=>({addColorStop(){}}),fillRect(){},
})})};
GLTFLoader.prototype.loadAsync=function(url) {
  const data=readFileSync(new URL(url));
  return this.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'');
};
const room=starter();
const seats=seatsFor(room.items);
const scene=new Scene();
furnish(scene,room.items);
const hands=createHands(scene);
hands.begin();
for(const [i,item] of room.people.entries()) {
  if(!item)continue;
  const actor=await createActor(item.id,false);
  fitActor(actor,item.id);
  actor.state=item.state;
  actor.model.name=item.id;
  actor.motion.configure({state:item.state,inline:true,seated:true,animated:false});
  seatActor(actor,seats[i],0);
  scene.add(actor.model);
  if(seats[i].desk)hands.add(actor,seats[i],1.2+i*.64);
}
hands.end();
scene.updateMatrixWorld();
const meshes=[];
scene.traverse(mesh=>{
  if(!mesh.isMesh || mesh.material.transparent || !mesh.visible)return;
  const {attributes,index,drawRange}=mesh.geometry;
  const positions=attributes.position.array;
  const indices=index?Array.from(index.array.subarray(0,drawRange.count)):Array.from({length:attributes.position.count},(_,i)=>i);
  const length=Math.max(...indices)+1;
  const data={positions:Array.from(positions.slice(0,length*3)),indices,instances:[]};
  if(mesh.isInstancedMesh) {
    const matrix=new Matrix4(), color=new Color();
    for(let i=0;i<mesh.count;i++) {
      mesh.getMatrixAt(i,matrix);mesh.getColorAt(i,color);
      const id=mesh.userData.owners[i];
      data.instances.push([id?room.items.find(o=>o.id===id).type+' '+id:'Architecture',matrix.toArray(),color.toArray()]);
    }
  } else {
    let group=mesh;
    while(group.parent!==scene)group=group.parent;
    data.pigment=Array.from(attributes.pigment.array.slice(0,length*4));
    data.instances.push([group.name,mesh.matrixWorld.toArray(),null]);
  }
  meshes.push(data);
});
writeFileSync(process.argv[2],JSON.stringify(meshes));
