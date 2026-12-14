import { BufferAttribute, BufferGeometry } from '../3d/vendor/stage-runtime.js';

// One deterministic, trained juniper. Build separate pigment batches so the
// editor, drag preview and Blender snapshot all use the same branch geometry.
let tree;
export function bonsai() {
  if (tree) return tree;
  let seed = 281;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const groups = new Map();
  function batch(color) {
    let data = groups.get(color);
    if (!data) {
      data = {points:[],indices:[]};
      groups.set(color,data);
    }
    return data;
  }
  // Irregular longitudinal ridges follow the bend of each limb.
  function limb(path, sides=9, color=0x664332) {
    const {points,indices} = batch(color);
    let previous;
    for(let j=0;j<path.length;j++) {
      const [x,y,z,r] = path[j];
      const before = path[Math.max(0,j-1)], after = path[Math.min(j+1,path.length-1)];
      const dx=after[0]-before[0], dy=after[1]-before[1], dz=after[2]-before[2];
      const yaw=Math.atan2(dz,dx), tilt=Math.atan2(Math.hypot(dx,dz),dy);
      const base=points.length/3;
      for(let i=0;i<sides;i++) {
        const a=i*Math.PI*2/sides;
        const radius=r*(1+.11*Math.cos(7*a+j*.63)+.065*Math.sin(3*a+j*.18));
        const u=radius*Math.cos(a), v=radius*Math.sin(a);
        points.push(x+u*Math.cos(tilt)*Math.cos(yaw)-v*Math.sin(yaw),
          y-u*Math.sin(tilt),z+u*Math.cos(tilt)*Math.sin(yaw)+v*Math.cos(yaw));
        if(j) {
          const k=(i+1)%sides;
          indices.push(previous+i,base+i,base+k,previous+i,base+k,previous+k);
        }
      }
      previous=base;
    }
  }
  const trunk = [[0,1.04,0,.59],[-.08,1.22,.02,.44],[-.22,1.53,.05,.31],
    [-.18,1.78,.08,.27],[.05,2.01,.06,.235],[.4,2.24,0,.204],[.51,2.51,-.09,.178],
    [.4,2.69,-.13,.15],[.13,2.9,-.12,.135],[-.12,3.12,-.08,.117],
    [-.17,3.35,0,.097],[-.06,3.56,.08,.079],[.22,3.82,.08,.055],[.26,4.18,0,.018]];
  limb(trunk,32);
  for(let i=0;i<12;i++) {
    const a=i*2.4, x=Math.cos(a), z=Math.sin(a);
    limb([[-.16,1.44,0,.158],[x*.45,1.21,z*.45,.108],[x*.81,1.155,z*.76,.063],
      [x*1.23,1.105,z*1.17,.014]],12);
  }
  function spray(x,y,z,size,shade) {
    const colors=[0x143e32,0x195338,0x25653d,0x397b45,0x508d48,0x76a650,0x99b962];
    for(let i=0;i<44;i++) {
      const a=random()*6.283, f=Math.sqrt(random()), length=size*(.48+random()*.61);
      const cx=x+Math.cos(a)*f*size, cz=z+Math.sin(a)*f*size;
      const cy=y+size*(.58-f*f*.52+random()*.33);
      const b=a+random()*2-1, dx=Math.cos(b), dz=Math.sin(b);
      const w=length*.26;
      const tint=Math.max(0,Math.min(6,Math.floor(shade+2.5-2*f+random()*2.8)));
      const {points,indices}=batch(colors[tint]);
      const k=points.length/3;
      points.push(cx-dx*length*.45,cy-length*.34,cz-dz*length*.45,
        cx-dz*w,cy,cz+dx*w, cx,cy+w*.69,cz, cx+dz*w,cy,cz-dx*w,
        cx+dx*length*.72,cy+length*(.27+random()*.42),cz+dz*length*.72);
      for(const [a,b,c] of [[0,1,2],[2,1,4],[0,2,3],[3,2,4]]) indices.push(k+a,k+b,k+c);
    }
  }
  const pads = [[3,-1.45,2.06,.28,.91],[4,-.66,2.19,-1.12,.75],[5,1.65,2.49,.33,.92],
    [6,1.03,2.81,-.96,.82],[7,.21,2.87,1.02,.63],[8,-1.11,3.13,-.12,.87],
    [10,-.37,3.52,-.83,.7],[11,.89,3.66,.28,.75],[12,.02,4.08,.02,.85]];
  for(const [joint,x,y,z,r] of pads) {
    const [a,b,c]=trunk[joint];
    const elbow=[a+(x-a)*.56,b+.08,c+(z-c)*.45,.075];
    limb([[a,b,c,.12],elbow,[x,y-.15,z,.043],[x,y+.03,z,.012]],12);
    for(let i=0;i<24;i++) {
      const u=i*2.4, f=Math.sqrt(i/24);
      const px=x+Math.cos(u)*r*f,pz=z+Math.sin(u)*r*f*.77,py=y+r*(.26-.37*f*f)+random()*.12;
      limb([[x,y-.15,z,.033],[(x+px)*.5,py-.16,(z+pz)*.5,.019],[px,py,pz,.006]],6);
      spray(px,py,pz,r*(.27+random()*.15),Math.floor(2*(1-f)+random()*2));
    }
  }
  tree = Array.from(groups,([color,{points,indices}])=>{
    const geometry=new BufferGeometry();
    geometry.setAttribute('position',new BufferAttribute(new Float32Array(points),3));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    return {geometry,color};
  });
  return tree;
}
