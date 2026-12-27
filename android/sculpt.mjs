import {bakeShore} from './shore.mjs';
import {openKit} from './kit.mjs';
import {bakeHarbor} from './harbor.mjs';
import {bakeActing} from './harbor-scenes.mjs';
import {catalogFiles} from './furniture.mjs';
import {createHash} from 'node:crypto';
import {bakeBreaks} from './breaks.mjs';
import {formation} from '../office/formation.js';
import {cake} from '../office/theater.js';
import {themes,favorites,ensemble,sceneNames} from '../office/ensemble.js';
import {SoftwareRenderer} from "../3d/software.js";
import {OrthographicCamera} from "../3d/vendor/stage-runtime.js";
// Offline art compiler. No JavaScript engine, network or WebView in the APK.
import {readFileSync,writeFileSync,mkdirSync,rmSync} from 'node:fs';
import {GLTFLoader,Scene,Matrix4,Vector3,Color,PlaneGeometry,SphereGeometry,RoundedBoxGeometry} from '../3d/vendor/stage-runtime.js';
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
rmSync(out,{recursive:true,force:true});
mkdirSync(out,{recursive:true});
writeFileSync(out+'acting.glsl',acting);
const write=(name,data)=>writeFileSync(out+name,JSON.stringify(data));
const geo=new WeakMap(), meshes=[], uniqueGeometry=new Map();
function geometry(g) {
  if(geo.has(g))return geo.get(g);
  const {position:p,normal:n,pigment:c}=g.attributes;
  const vertices=new Float32Array(p.count*10);
  for(let i=0;i<p.count;i++)vertices.set([p.getX(i),p.getY(i),p.getZ(i),n.getX(i),n.getY(i),n.getZ(i),
    c?.getX(i)??g.attributes.color?.getX(i)??1,c?.getY(i)??g.attributes.color?.getY(i)??1,c?.getZ(i)??g.attributes.color?.getZ(i)??1,c?.getW(i)??0],i*10);
  const indices=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:p.count},(_,i)=>i);
  const bytes=Buffer.concat([Buffer.from(vertices.buffer),Buffer.from(indices.buffer)]);
  const key=vertices.byteLength+'-'+createHash('sha256').update(bytes).digest('hex');
  if(uniqueGeometry.has(key)){
    const id=uniqueGeometry.get(key);
    geo.set(g,id);
    return id;
  }
  uniqueGeometry.set(key,meshes.length);
  writeFileSync(out+meshes.length+".mesh",bytes);
  const id=meshes.push([vertices.byteLength,indices.length])-1;
  geo.set(g,id);
  return id;
}
const ball=geometry(new SphereGeometry(.5,16,12)),box=geometry(new RoundedBoxGeometry(1,1,1,2,.14));
// Sample the authored movement and prop tracks in the performer's local space.
// Kotlin plays these fixed-size transform records from a little-endian buffer.
function player(id,level,index){
  const model={visible:true,position:new Vector3(),rotation:{x:0,y:0,z:0},scale:{x:1,y:1}};
  return {id,model,index,level,scale:1,spine:new Float32Array(4),facePose:new Float32Array(4)};
}
function choreography(name,stage){
  const records=[];
  for(let i=0;i<=Math.ceil(duration*30);i++){
    function sample(span){
      const figures=[];
      const prop=mesh=>(ink,x,y,z,w,h=w,d=w,turn=0,roll=0,tilt=0)=>{
        if(Math.max(w,h,d)>6 || ![x,y,z,w,h,d].every(Number.isFinite))
          throw Error('Invalid prop in '+name+' at frame '+i);
        if(w>0 && h>0 && d>0)figures.push([mesh,...new Color(ink).toArray(),x,y,z,w,h,d,turn,roll,tilt]);
      };
      const show={ball:prop(ball),box:prop(box),party:(actor,t)=>cake(show,actor,t)};
      return {actor:stage(show,i/30,span),figures};
    }
    // Evaluate once at zero separation and again with a unit offset. A prop
    // passing between partners is affine in their positions. Store that weight
    // so Kotlin can reconstruct the arc after seats have moved.
    const {actor:a,figures}=sample(0);
    const reference=name.startsWith("duet")?sample(1).figures:figures;
    const {model}=a;
    records.push(...a.spine,...a.facePose.slice(1),model.position.x,model.position.y,model.rotation.x,model.rotation.z,model.scale.y,figures.length);
    figures.forEach((f,j)=>records.push(...f,reference[j][4]-f[4]));
  }
  if(!records.every(Number.isFinite))throw Error("Invalid animation for "+name);
  writeFileSync(out+name+'.act',Buffer.from(Float32Array.from(records).buffer));
}
const events=themes.map((pair,i)=>pair.map((action,n)=>{
  const lead=favorites[action];
  const ids=[lead,...floorRoom(i).people.filter(p=>p && p.id!==lead).map(p=>p.id)];
  const count=['flight','relay','build'].includes(action)?2:5;
  for(let role=0;role<count;role++)choreography('duet'+i+'-'+n+'-'+role,(show,t,span)=>{
    const cast=ensemble(show),crew=ids.slice(0,count).map((id,j)=>player(id,i,j));
    cast.perform(n);
    cast.tick(0,new Map(crew.entries()),()=>false,i);
    cast.tick(t,new Map(crew.entries()),()=>false,i);
    if(role===0)crew[1].model.position.x=span;
    cast.act(crew[role]);
    return crew[role];
  });
  return {name:sceneNames[i][n],count,lead};
}));
const cast=[];
for(const {id,name,description,colors,face,trick,family} of monsterList) {
  if(trick)choreography(id,(show,t)=>{
    const a=player(id,0,0);
    signature(show,a,t);
    return a;
  });
  const a=await createActor(id,false);
  fitActor(a,id);
  const g=a.body.geometry;
  g.computeBoundingBox();
  const b=g.boundingBox,s=b.getSize(new Vector3());
  const render=new SoftwareRenderer({getContext:()=>({canvas:{},createImageData:(width,height)=>({width,height,data:new Uint8ClampedArray(width*height*4)}),putImageData:img=>writeFileSync(out+id+".rgba",img.data)})});
  const camera=new OrthographicCamera(-1.04,1.04,1.04,-1.04,.1,10); camera.position.set(0,(b.min.y+b.max.y)*a.scale/2,4);
  render.setPixelRatio(1);render.setSize(168,168);render.render(a.model,camera);
  const small=await createActor(id,true);
  fitActor(small,id);
  cast.push({id,name,description,trick,family,compact:geometry(small.body.geometry),mesh:geometry(g),scale:a.scale,base:b.min.y,h:s.y,w:s.x/2,eye:(95.3-face[1])*.02,cx:(face[0]-50)*.02,rgb:new Color(colors[1]).toArray()});
}
const shadow=geometry(new PlaneGeometry(1,1));
const kit=openKit('harbor',geometry);
catalogFiles(out,geometry,kit,shadow);
const floors=levels.map((name,index)=>{
  const room=floorRoom(index), scene=new Scene(), groups=new Map();
  furnish(scene,[],true,index,index<levels.length-1);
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
  // Store instances in draw order, once per geometry/material pair. The
  // only parts updated after a move are the affected translations.
  const draws=new Map();
  for(const [owner,parts] of groups)for(const [mesh,...part] of parts){
    const shadow=part.pop(),stairs=owner===-1;
    const id=[mesh,shadow,+stairs].join('/');
    if(!draws.has(id))draws.set(id,{mesh,shadow,stairs,records:[]});
    draws.get(id).records.push(owner,...part);
  }
  const payload=[];
  for(const {mesh,shadow,stairs,records} of [...draws.values()].sort((a,b)=>a.shadow-b.shadow)){
    payload.push(mesh,shadow,+stairs,records.length/20,...records);
  }
  writeFileSync(out+'floor'+index+'.batch',Buffer.from(Float32Array.from(payload).buffer));
  return {name,items,seats,events:events[index]};
});
// Reversible, collision-checked walk onto the roof rug for the default layout.
const roof=floorRoom(4);
const troupe=formation(roof.items,roof.people);
const dancers=[...troupe.cast.keys()].map(index=>{
  const frames=Array.from({length:Math.ceil(troupe.finish*30)+1},(_,frame)=>{
    const p=troupe.pose(index,frame/30);
    return [p.x,p.y,p.z,p.yaw,Number(!!p.walking)];
  });
  return {index,frames};
});
write('dance.json',{start:troupe.start,finish:troupe.finish,dancers});
bakeBreaks(out,geometry);
floors.push(...bakeHarbor(out,kit,shadow,bakeActing(choreography,player)));
const quay=openKit('quay',geometry);
bakeShore(out,quay,shadow);
const residents=floors.flatMap(f=>f.seats.filter(s=>s.id).map(s=>s.id));
if(residents.length!==cast.length || !cast.every(m=>residents.includes(m.id)))throw Error('Invalid seating plan');
write('office.json',{meshes,cast,floors,box,ball,shadow,skycar:kit.solid('skycar'),dock:kit.solid('dock'),van:quay.solid('van'),boat:quay.solid('launch')});

// Plain data so the JVM regression can exercise actual room geometry without Android.
writeFileSync('app/build/loft.tsv',floors[1].items.map(o=>[o.id,o.type,o.x,o.z,o.w,o.d,o.turn*Math.PI/4].join('\t')).join('\n'));
writeFileSync('app/build/routes.tsv',floors.map(f=>[
  ...f.items.map(o=>['item',o.id,o.type,o.x,o.z,o.w,o.d,o.turn*Math.PI/4].join('\t')),
  ...f.seats.map(s=>['seat',s.owner,s.x,s.z,s.y,s.yaw,+!!s.meeting,s.id||'-',+!!s.desk].join('\t'))
].join('\n')).join('\n\n'));
