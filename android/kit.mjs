import {readFileSync,writeFileSync,copyFileSync} from 'node:fs';
import {BufferAttribute,BufferGeometry,Color,Matrix4,Object3D,Vector3} from '../3d/vendor/stage-runtime.js';

export function matrix(x,y,z,w=1,h=w,d=w,rx=0,ry=0,rz=0){
  const obj=new Object3D();
  obj.position.set(x,y,z);
  obj.rotation.set(rx,ry,rz);
  obj.scale.set(w,h,d);
  obj.updateMatrix();
  return obj.matrix;
}

function build(vertices,normals,indices,colors){
  const g=new BufferGeometry();
  const add=(name,items)=>g.setAttribute(name,new BufferAttribute(Float32Array.from(items),3));
  add('position',vertices);
  add('normal',normals);
  if(colors)add('color',colors);
  g.setIndex(indices);
  return g;
}

export function openKit(name,geometry) {
  const {meshes,models}=JSON.parse(readFileSync('art/'+name+'.json'));
  const shapes=new Map();
  const index=key=>{
    if(!shapes.has(key))shapes.set(key,geometry(build(...meshes[key])));
    return shapes.get(key);
  };
  // A whole moving accessory or tram has a single draw call. Bake local
  // part transforms and inverse-transposed normals into a shared colored mesh.
  function solid(id){
    const vertices=[],normals=[],indices=[],colors=[];
    const v=new Vector3();
    for(const [type,c,...values] of models[id].parts){
      const [p,n,idx]=meshes[type],offset=vertices.length/3;
      const transform=matrix(...values);
      const normal=transform.clone().invert().transpose();
      const color=new Color(c).toArray();
      for(let j=0;j<p.length;j+=3){
        vertices.push(...v.fromArray(p,j).applyMatrix4(transform).toArray());
        normals.push(...v.fromArray(n,j).transformDirection(normal).toArray());
        colors.push(...color);
      }
      for(const i of idx)indices.push(i+offset);
    }
    return geometry(build(vertices,normals,indices,colors));
  }
  function prefab(out,id,shadow){
    const obj=models[id];
    const [label,w,d,h,finish]=obj.spec;
    const records=[];
    for(const [shape,c,x,y,z,width,height,depth,rx,ry,rz,paint] of obj.parts){
      const linear=new Color(c).toArray();
      records.push(index(shape),0,...matrix(x,y,z,width,height,depth,rx,ry,rz).elements,...linear,
        ...paint?[0,0,0]:linear,paint);
    }
    records.push(shadow,1,...matrix(0,.042,0,w*1.52,d*1.53,1,-Math.PI/2).elements,1,1,1,1,1,1,0);
    writeFileSync(out+'part-'+id+'-0-1.bin3d',Buffer.from(Float32Array.from(records).buffer));
    copyFileSync('art/'+name+'/'+id+'.webp',out+'catalog-'+id+'.webp');
    return {label,w,d,h,finish,styles:[],seats:[],native:true};
  }
  return {models,index,solid,prefab};
}

export function assembly(out,filename){
  const groups=new Map();
  function add(mesh,color,transform,stairs=false,shadow=false){
    const key=[mesh,+stairs,+shadow].join('.');
    if(!groups.has(key))groups.set(key,{mesh,stairs,shadow,parts:[]});
    groups.get(key).parts.push(stairs?-1:0,...transform.elements,...new Color(color).toArray());
  }
  function write(){
    const data=[];
    for(const {mesh,shadow,stairs,parts} of [...groups.values()].sort((a,b)=>a.shadow-b.shadow)){
      data.push(mesh,+shadow,+stairs,parts.length/20);
      for(const v of parts)data.push(v);
    }
    if(!data.every(Number.isFinite))throw Error(filename);
    writeFileSync(out+filename,Buffer.from(Float32Array.from(data).buffer));
  }
  return {add,write};
}
