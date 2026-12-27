import {SoftwareRenderer} from "../3d/software.js";
import {OrthographicCamera} from "../3d/vendor/stage-runtime.js";
// Offline art compiler. No JavaScript engine, network or WebView in the APK.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {GLTFLoader,Scene,Matrix4,Vector3,Color,SphereGeometry,RoundedBoxGeometry} from '../3d/vendor/stage-runtime.js';
import {createActor} from '../3d/clay.js';
import {signature,duration} from '../office/signatures.js';
import {acting} from '../3d/acting.js';
import {fitActor} from '../office/seating.js';
import {monsterList} from '../avatar/monsters.js';
import {furnish} from '../office/furniture.js';
import {levels,floorRoom} from '../office/floors.js';
import {catalog,seatsFor} from '../office/layout.js';
globalThis.document={createElement:()=>({getContext:()=>({createRadialGradient:()=>({addColorStop(){}}),fillRect(){}})})};
GLTFLoader.prototype.loadAsync=function(url) {
  const b=readFileSync(new URL(url));
  return this.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');
};
const out='app/build/clay/';
mkdirSync(out,{recursive:true});
writeFileSync(out+'acting.glsl',acting);
const write=(name,data)=>writeFileSync(out+name,JSON.stringify(data));
const geo=new Map(), meshes=[], chunks=[];
function geometry(g) {
  if(geo.has(g))return geo.get(g);
  const {position:p,normal:n,pigment:c}=g.attributes;
  const vertices=new Float32Array(p.count*10);
  for(let i=0;i<p.count;i++)vertices.set([p.getX(i),p.getY(i),p.getZ(i),n.getX(i),n.getY(i),n.getZ(i),
    c?.getX(i)??1,c?.getY(i)??1,c?.getZ(i)??1,c?.getW(i)??0],i*10);
  const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:p.count},(_,i)=>i);
  chunks.push(Buffer.from(vertices.buffer),Buffer.from(indices.buffer));
  const id=meshes.push([vertices.byteLength,indices.length])-1;
  geo.set(g,id);
  return id;
}
const ball=geometry(new SphereGeometry(.5,16,12)),box=geometry(new RoundedBoxGeometry(1,1,1,2,.14));
// Sample the authored movement and prop tracks in the performer's local space.
// Kotlin plays these fixed-size transform records from a little-endian buffer.
function choreography(id){
  const records=[];
  for(let i=0;i<=Math.ceil(duration*30);i++){
    const model={position:{x:0,y:0,z:0},rotation:{x:0,y:0,z:0},scale:{x:1,y:1}};
    const a={id,model,scale:1,spine:new Float32Array(4),facePose:new Float32Array(4)};
    const figures=[];
    const prop=mesh=>(ink,x,y,z,w,h=w,d=w,turn=0,roll=0,tilt=0)=>{
      if(w>0 && h>0 && d>0)figures.push(mesh,...new Color(ink).toArray(),x,y,z,w,h,d,turn,roll,tilt);
    };
    signature({ball:prop(ball),box:prop(box)},a,i/30);
    records.push(...a.spine,...a.facePose.slice(1),model.position.x,model.position.y,model.rotation.x,model.rotation.z,model.scale.y,figures.length/13,...figures);
  }
  if(!records.every(Number.isFinite))throw Error("Invalid animation for "+id);
  writeFileSync(out+id+'.act',Buffer.from(Float32Array.from(records).buffer));
}
const cast=[];
for(const {id,name,description,colors,face,trick} of monsterList) {
  if(trick)choreography(id);
  const a=await createActor(id,false);
  fitActor(a,id);
  const g=a.body.geometry;
  g.computeBoundingBox();
  const b=g.boundingBox,s=b.getSize(new Vector3());
  const render=new SoftwareRenderer({getContext:()=>({canvas:{},createImageData:(width,height)=>({width,height,data:new Uint8ClampedArray(width*height*4)}),putImageData:img=>writeFileSync(out+id+".rgba",img.data)})});
  const camera=new OrthographicCamera(-1.04,1.04,1.04,-1.04,.1,10); camera.position.set(0,(b.min.y+b.max.y)*a.scale/2,4);
  render.setPixelRatio(1);render.setSize(168,168);render.render(a.model,camera);
  cast.push({id,name,description,trick,mesh:geometry(g),scale:a.scale,base:b.min.y,h:s.y,w:s.x/2,eye:(95.3-face[1])*.02,cx:(face[0]-50)*.02,rgb:new Color(colors[1]).toArray()});
}
const floors=levels.map((name,index)=>{
  const room=floorRoom(index), scene=new Scene(), groups=new Map();
  furnish(scene,room.items,true,index,index<levels.length-1);
  const matrix=new Matrix4(),color=new Color();
  scene.traverse(m=>{
    if(!m.isInstancedMesh)return;
    const mesh=geometry(m.geometry);
    for(let i=0;i<m.count;i++){
      const owner=m.userData.owners[i]||0;
      if(!groups.has(owner))groups.set(owner,[]);
      m.getMatrixAt(i,matrix);
      if(!m.material.transparent)m.getColorAt(i,color);
      groups.get(owner).push([mesh,...matrix.elements,...color.toArray(),+m.material.transparent]);
    }
  });
  const items=room.items.map(o=>({...o,w:catalog[o.type][1],d:catalog[o.type][2]}));
  const seats=seatsFor(items).map((s,i)=>({...s,...room.people[i]}));
  write('floor'+index+'.json',Object.fromEntries(groups));
  return {name,items,seats};
});
write('office.json',{meshes,cast,floors,box,ball});
writeFileSync(out+'office.bin',Buffer.concat(chunks));
// Plain data so the JVM regression can exercise actual room geometry without Android.
writeFileSync('app/build/loft.tsv',floors[1].items.map(o=>[o.id,o.type,o.x,o.z,o.w,o.d,o.turn*Math.PI/4].join('\t')).join('\n'));
