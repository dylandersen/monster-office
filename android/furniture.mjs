// Bake local-space meshes and a linear finish mask. Desk details retain the
// original leather, divider, monitor and mug variants selected by object ID.
import {writeFileSync} from 'node:fs';
import {Scene,Matrix4,Color} from '../3d/vendor/stage-runtime.js';
import {furnish} from '../office/furniture.js';
import {catalog,options,palette,seatsFor,states,starter,item} from '../office/layout.js';
import {thumbnails} from '../office/thumbnails.js';
import {extras} from '../office/headquarters-thumbs.js';
import {levels,floorRoom} from '../office/floors.js';

function furnishLocal(objects, geometry){
  const scene=new Scene(),matrix=new Matrix4(),c=new Color();
  const release=furnish(scene,objects,false);
  const records=objects.map(()=>[]);
  scene.traverse(m=>{
    if(!m.isInstancedMesh)return;
    // Each group comes from the same call. Its unique compact IDs are
    // mapped back below. Color-only passes do not need to register meshes.
    const mesh=geometry?.(m.geometry), shadow=m.material.transparent;
    for(let i=0;i<m.count;i++){
      const k=m.userData.owners[i];
      m.getMatrixAt(i,matrix);
      if(shadow)c.set(0xffffff);
      else m.getColorAt(i,c);
      records[k-1].push({mesh,shadow,transform:matrix.toArray(),rgb:c.toArray()});
    }
  });
  release();
  return records;
}

export function catalogFiles(out,geometry,kit,shadow){
  const finishes=Object.fromEntries(Object.entries(palette).map(([name,c])=>[name,[c,...new Color(c).toArray()]]));
  const blueBias=new Color(1).b;
  palette.blackMask=0x000001;
  palette.whiteMask=0xffffff;
  const photos={...thumbnails,...extras};
  const specs={};
  for(const [type,[label,w,d,h,finish]] of Object.entries(catalog)){
    const styles=options[type]||[];
    const seats=seatsFor([item(type,0,0)]);
    specs[type]={label,w,d,h,finish,styles,seats};
    const thumbnail=photos[type];
    if(thumbnail)writeFileSync(out+'catalog-'+type+'.webp',Buffer.from(thumbnail.split(',')[1],'base64'));
    for(let style=0;style<Math.max(1,styles.length);style++){
      const desk=type==='desk';
      // Ids 3 and 6 have special dividers. Normal modulo-12 variants of
      // the same desks need extra ids 15 and 18.
      const n=desk?18:1;
      const models=Array.from({length:n},(_,k)=>({...item(type,0,0,0,finish,k+1),style}));
      const base=furnishLocal(models,geometry);
      const black=furnishLocal(models.map(o=>({...o,finish:'blackMask'})));
      const white=furnishLocal(models.map(o=>({...o,finish:'whiteMask'})));
      models.forEach((o,k)=>{
        if(o.id>12 && o.id!==15 && o.id!==18)return;
        const records=[];
        base[k].forEach((part,j)=>{
          const a=black[k][j],b=white[k][j];
          if(!a || !b || a.transform.some((v,l)=>v!==part.transform[l]) ||
             b.transform.some((v,l)=>v!==part.transform[l]))throw Error('Nonlinear placement '+type);
          const gain=b.rgb[0]-a.rgb[0];
          const bias=a.rgb.map((v,i)=>v-gain*(i===2?blueBias:0));
          if(!b.rgb.every((v,i)=>Math.abs(v-gain-bias[i])<.000004))throw Error('Nonlinear tint '+type);
          records.push(part.mesh,Number(part.shadow),...part.transform,...part.rgb,...bias,gain);
        });
        if(!records.length || records.length%25!==0 || records.some(v=>!Number.isFinite(v)))throw Error('Invalid prop '+type);
        writeFileSync(out+'part-'+type+'-'+style+'-'+o.id+'.bin3d',Buffer.from(Float32Array.from(records).buffer));
      });
    }
  }
  delete palette.blackMask;delete palette.whiteMask;
  for(const [name,model] of Object.entries(kit.models)){
    if(model.spec)specs[name]=kit.prefab(out,name,shadow);
  }
  writeFileSync(out+'catalog.json',JSON.stringify({finishes,specs,states}));
  // Real web exports for native import and schema regression tests.
  writeFileSync('app/build/loft-v5.json',JSON.stringify(starter()));
  writeFileSync('app/build/rooms-v6.json',JSON.stringify({version:6,rooms:levels.map((_,i)=>floorRoom(i))}));
}
