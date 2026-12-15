import {
  BufferAttribute,BufferGeometry,Color,CylinderGeometry,Mesh,RoundedBoxGeometry,TorusGeometry,
} from '../3d/vendor/stage-runtime.js';

// One draw per headset, using the wearer's clay shader and animated head joint.
export function headphones(actor) {
  const {body,id}=actor;
  const points=body.geometry.attributes.position;
  const eye=body.material.uniforms.pivot.value;
  let crown=0, radius=0;
  for(let i=0;i<points.count;i++) {
    const x=Math.abs(points.getX(i)), y=points.getY(i);
    if(Math.abs(points.getZ(i))>.23) continue;
    if(x<.62) crown=Math.max(crown,y);
    if(Math.abs(y-eye)<.24) radius=Math.max(radius,x);
  }
  // The ring, wings and fins sit outside the head.
  const ears={orbit:.64,flit:.62,nori:.61,ripple:.62,taffy:.65,pinch:.68,bloom:.78};
  const width=ears[id]??Math.min(.81,Math.max(.64,radius));
  const y=eye+.025, z=.105;
  const rise=Math.max(.58,crown-y+.075);
  const foam=0x242439,teal=0x17625f,brass=0xffb451,cream=0xffebbd;
  const positions=[],normals=[],indices=[],colors=[];
  function add(g,color,x=0,dy=0,dz=0) {
    const start=positions.length/3, c=new Color(color);
    g.translate(x,y+dy,z+dz);
    positions.push(...g.attributes.position.array);
    normals.push(...g.attributes.normal.array);
    for(let i=0;i<g.attributes.position.count;i++) colors.push(c.r*255,c.g*255,c.b*255,0);
    if(g.index) for(const i of g.index.array) indices.push(start+i);
    else for(let i=0;i<g.attributes.position.count;i++) indices.push(start+i);
    g.dispose();
  }
  function arch(r,tint,lift,dz) {
    add(new TorusGeometry(1,r,10,44,Math.PI).scale(width+.075,rise,1),tint,0,lift,dz);
  }
  arch(.078,foam,0,0);
  arch(.057,teal,.051,0);
  arch(.014,brass,.05,.054);
  for(const side of [-1,1]) {
    const at=offset=>side*(width+offset);
    add(new RoundedBoxGeometry(.21,.49,.42,3,.1),foam,at(-.055));
    add(new RoundedBoxGeometry(.175,.466,.399,3,.084),teal,at(.071));
    add(new TorusGeometry(.159,.018,8,32).rotateY(Math.PI/2),brass,at(.158));
    add(new CylinderGeometry(.142,.142,.022,32).rotateZ(Math.PI/2),foam,at(.162));
    for(let i=-1;i<=1;i++) {
      add(new RoundedBoxGeometry(.022,i===0?.161:.086,.028,1,.011),cream,at(.179),0,i*.055);
    }
    add(new RoundedBoxGeometry(.105,.096,.16,2,.035),brass,at(.075),.235);
  }
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',new BufferAttribute(new Float32Array(positions),3));
  geometry.setAttribute('normal',new BufferAttribute(new Float32Array(normals),3));
  geometry.setAttribute('pigment',new BufferAttribute(new Uint8Array(colors),4,true));
  geometry.setIndex(indices);
  const mesh=new Mesh(geometry,body.material);
  mesh.name='Headphones';
  body.parent.add(mesh);
  const dispose=actor.dispose;
  actor.dispose=()=>{geometry.dispose();dispose();};
  return mesh;
}
