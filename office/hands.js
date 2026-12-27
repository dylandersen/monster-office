import { BufferAttribute, BufferGeometry, Color, Mesh, Vector3 } from '../3d/vendor/stage-runtime.js';
import { getMonster } from '../avatar/monsters.js';
import { sculpts } from './hands-data.js';

// Shoulder position relative to the face in the illustrator's 100-unit space.
// Each species has its own palm, stance and reach. Positive x is outwards.
const profiles = {
  moss:     ['sprout', 21, 17, .92], pip:      ['mitt',  19, 17, .94],
  nori:     ['web',    19, 14, .93], mallow:   ['mitt',  20, 15, .95],
  orbit:    ['mitt',   16, 28, .82], dumpling: ['paw',   20, 13, .89],
  fig:      ['sprout', 20, 14, .89], pebble:   ['mitt',  19, 10, .93],
  ripple:   ['fin',    20, 18, .95], dot:      ['mitt',  18, 15, .88],
  nova:     ['sprout', 19, 14, .90], truffle:  ['paw',   16, 10, .87],
  taffy:    ['mitt',   17, 13, .89], kelp:     ['fin',   18, 14, .96],
  wisp:     ['curl',   18, 15, .92], puddle:   ['web',   19, 12, .94],
  fizz:     ['paw',    19, 15, .93], bramble:  ['paw',   18, 15, .91],
  crumb:    ['mitt',   20, 15, .93], inky:     ['curl',  19, 15, 1.0],
  beacon:   ['web',    18, 12, .86], sorbet:   ['mitt',  18, 15, .92],
  scallop:  ['fin',    16, 14, .88], eclipse:  ['curl',  17, 18, .89],
  bloom:    ['sprout', 17, 16, .91], boba:     ['paw',   18, 16, .89],
  flit:     ['paw',    17, 11, .87], pinch:    ['claw',  17, 13, 1.0],
  miso:     ['paw',    21, 16, .92], lumen:    ['curl',  19, 29, .96],
};
const wrist = .54;
const clamp = n => Math.max(0, Math.min(1, n));
const smooth = t => t*t*(3-2*t);

function unpack([count, encoded]) {
  const data = new DataView(Uint8Array.from(atob(encoded), c=>c.charCodeAt(0)).buffer);
  const indices = new Uint16Array((data.byteLength - count*9)/2);
  const points = new Float32Array(count*6);
  let pad = 0;
  for (let i=0; i<count; i++) {
    for (let j=0; j<3; j++) {
      points[i*6+j] = data.getInt16(i*9+j*2,true)/10000;
      points[i*6+j+3] = data.getInt8(i*9+6+j)/127;
    }
    if (points[i*6+2]>wrist) pad=Math.max(pad,-points[i*6+1]);
  }
  for (let i=0; i<indices.length; i++) indices[i]=data.getUint16(count*9+i*2,true);
  return { count, indices, points, pad };
}
const shapes = Object.fromEntries(Object.entries(sculpts).map(([name,data])=>[name,unpack(data)]));

// Tilt only the ring island on this office instance. The regular turntable
// tilt crosses Orbit's forearm in a deep typing lean. Keep the GLB pristine.
export function fitOrbit(actor, body) {
  const geo = body.geometry.clone();
  const { position, normal } = geo.attributes;
  const index = geo.index.array;
  const ring = new Uint8Array(position.count);
  let outer = 0;
  for (let i=1; i<position.count; i++) if (position.getX(i)>position.getX(outer)) outer=i;
  ring[outer]=1;
  let changed = true;
  while (changed) {
    changed=false;
    for (let i=0; i<index.length; i+=3) {
      const a=index[i], b=index[i+1], c=index[i+2], count=ring[a]+ring[b]+ring[c];
      if (count===0 || count===3) continue;
      ring[a]=ring[b]=ring[c]=1;
      changed=true;
    }
  }
  const from = new Vector3(-.42,1,.37).normalize(), to = new Vector3(-.20,1,.115).normalize();
  const axis = new Vector3().crossVectors(from,to).normalize();
  const angle = from.angleTo(to), point = new Vector3();
  for (let i=0; i<position.count; i++) {
    if (!ring[i]) continue;
    point.fromBufferAttribute(position,i);
    point.y-=.71;
    point.applyAxisAngle(axis,angle);
    position.setXYZ(i,point.x,point.y+.725,point.z);
    point.fromBufferAttribute(normal,i).applyAxisAngle(axis,angle);
    normal.setXYZ(i,point.x,point.y,point.z);
  }
  geo.computeBoundingSphere();
  geo.computeBoundingBox();
  body.geometry=geo;
  const dispose=actor.dispose;
  actor.dispose=()=>{geo.dispose(); dispose();};
}

// Cast a ray into the painted shell in rest space. This resolves the actual
// varying surface depth on each LOD, avoiding universal floating shoulders.
function socket(mesh, design, side, dx, dy, size) {
  const { attributes, index } = mesh.geometry;
  const p = attributes.position.array;
  const paint = attributes.pigment.array;
  const normals = attributes.normal.array;
  const x = (design.face[0]-50+side*dx)*.02;
  const y = (92-design.face[1]-dy)*.02;
  const pigment = new Color(design.colors[1]);
  const outward = new Vector3(0,0,1);
  let depth = -Infinity;
  for (let k=0; k<index.count; k+=3) {
    const a=index.array[k], b=index.array[k+1], c=index.array[k+2];
    if (paint[a*4+3]) continue;
    const i=a*3, j=b*3, l=c*3;
    const ax=p[j]-p[i], ay=p[j+1]-p[i+1], bx=p[l]-p[i], by=p[l+1]-p[i+1];
    const det=ax*by-bx*ay;
    if (Math.abs(det)<1e-9) continue;
    const u=((x-p[i])*by-(y-p[i+1])*bx)/det;
    const v=(ax*(y-p[i+1])-ay*(x-p[i]))/det;
    if (u<0 || v<0 || u+v>1) continue;
    const w=1-u-v, z=w*p[i+2]+u*p[j+2]+v*p[l+2];
    // Place Orbit's shoulder on the planet beneath its tilted ring.
    if (z<=depth || (design.id==='orbit' && z>.58)) continue;
    depth=z;
    const mix = n => (paint[a*4+n]*w + paint[b*4+n]*u + paint[c*4+n]*v)/255;
    pigment.setRGB(mix(0),mix(1),mix(2));
    const axis = n => normals[i+n]*w + normals[j+n]*u + normals[l+n]*v;
    outward.set(axis(0),axis(1),axis(2)).normalize();
  }
  // Keep painted spots and blush from turning a whole arm a different hue.
  const base = new Color(design.id==='lumen' ? design.accent : design.colors[1]);
  pigment.lerp(base, .68);
  const root = new Vector3(x, y, Number.isFinite(depth) ? depth - Math.min(.105*size, Math.max(.045,depth*.51)) : 0);
  return { root, side, pigment, outward, reach:0 };
}

function rig(actor) {
  let mesh;
  actor.model.traverse(node => { if (node.isMesh && node.geometry.attributes.pigment) mesh=node; });
  const design = getMonster(actor.id);
  const [name, dx, dy, size] = profiles[actor.id] || profiles.mallow;
  const arms = [-1,1].map(side=>socket(mesh,design,side,dx,dy,size));
  return { mesh, arms, shape:shapes[name], size, previous:undefined };
}

// Topology and pigment stay put until a seat or pose changes. Flip winding
// on the mirrored hand. The material is shared by all occupants in one draw.
function bind(arm, shape, paint, order, first, offset) {
  const { indices, points } = shape;
  for (let i=0; i<indices.length; i+=3) {
    order[offset+i] = first+indices[i];
    order[offset+i+1] = first+indices[i+(arm.side===1 ? 1 : 2)];
    order[offset+i+2] = first+indices[i+(arm.side===1 ? 2 : 1)];
  }
  for (let i=0; i<shape.count; i++) {
    const j=(first+i)*4, s=points[i*6+2];
    const tip=smooth(clamp((s-.66)*6));
    const gain=.86 + smooth(clamp((s-.07)*4))*.17;
    const tint=n=>Math.min(255,Math.round(255*(n*gain + tip*(1-n)*.085)));
    paint[j]=tint(arm.pigment.r);
    paint[j+1]=tint(arm.pigment.g);
    paint[j+2]=tint(arm.pigment.b);
    paint[j+3]=0;
  }
}

const origin = new Vector3(), outward = new Vector3();
const keyboardTop = 1.242;
function pose(arm, rig, seat, time, positions, normals, first) {
  const { points, pad } = rig.shape;
  const { side, reach, activity } = arm;
  const size = rig.size;
  origin.copy(arm.root).applyMatrix4(rig.mesh.matrixWorld);
  outward.copy(arm.outward).transformDirection(rig.mesh.matrixWorld);

  // Each key press has a short arc and a held contact, with alternate fingers
  // and occasional pauses. Thinking leaves both palms resting on the keyboard.
  const grip = seat.grips?.[side];
  const typing = activity==='working';
  const reading = activity==='reading';
  const tap = typing ? Math.max(0,Math.sin(time*16.8+side*1.56+.37*Math.sin(time*5.4))) : 0;
  const lift = tap*tap*(1+Math.sin(time*2.9))*.021;
  const flex = tap*Math.sin(time*8.4+side);
  const x = side*(reading ? .18 : .33) + (typing ? Math.sin(time*5.6+side)*.048 : 0);
  const z = reading ? .803+Math.sin(time*3.2)*.024 : .807 + (typing ? Math.sin(time*4.4+side)*.028 : 0);
  const sin=Math.sin(seat.yaw), cos=Math.cos(seat.yaw);
  const angle=seat.yaw-side*(grip ? .48 : reading ? .19 : .32);
  const ca=Math.cos(angle), sa=Math.sin(angle);
  // A held object meets the middle of the sculpted palm, beyond the wrist.
  const wx=grip ? grip.x-.15*size*sa : seat.x+x*cos+z*sin;
  const wy=grip ? grip.y : keyboardTop+(seat.y-1.025)+pad*size+lift;
  const wz=grip ? grip.z-.15*size*ca : seat.z+z*cos-x*sin;
  // Express the animated shoulder in the wrist frame. Smoothstep weights bind
  // the ends exactly, with a soft bend outwards through the elbow. The palm
  // and fingers remain rigid to preserve the sculpt and true key contact.
  const sx=(origin.x-wx)*ca-(origin.z-wz)*sa;
  const sy=origin.y-wy;
  const length=(wx-origin.x)*sa+(wz-origin.z)*ca;
  const bow=side*Math.min(.072,length*.125);
  const bend=Math.max(-.042, Math.min(.045, .013-sy*.18));
  const scale=length/wrist;
  for (let i=0,k=first*3; i<points.length; i+=6,k+=3) {
    const s=points[i+2];
    const diameter=size*(1+.20*smooth(clamp(1-s/.39)));
    const x=points[i]*diameter*side, y=points[i+1]*diameter;
    const u=clamp(s/wrist), f=smooth(u), b=4*f*(1-f);
    const px=x-sx*f+bow*b;
    const tip=smooth(clamp((s-.645)*5));
    const py=y-sy*f+bend*b+tip*(tap*.014+flex*x*.08);
    const pz=s<0 ? s*size : s>wrist ? length+(s-wrist)*size : s*scale;
    positions[k]=origin.x+reach*(ca*px+sa*pz);
    positions[k+1]=origin.y+reach*py;
    positions[k+2]=origin.z+reach*(ca*pz-sa*px);
    // Apply the inverse-transpose of the local bend to the Blender normals.
    const nx=points[i+3]*side, ny=points[i+4];
    let nz=points[i+5];
    if (s>0 && s<wrist) {
      const df=6*u*(1-u)/wrist, db=4*df*(1-2*f);
      nz=(nz*size+df*(sx*nx+sy*ny)-db*(bow*nx+bend*ny))/Math.max(.05,scale);
    }
    // Blend into the shell normal through the soft shoulder, keeping the
    // silhouette rounded and avoiding a dark cut line across the cheek.
    const rim=.75*smooth(clamp(1-s/.26));
    normals[k]=(ca*nx+sa*nz)*(1-rim)+outward.x*rim;
    normals[k+1]=ny*(1-rim)+outward.y*rim;
    normals[k+2]=(ca*nz-sa*nx)*(1-rim)+outward.z*rim;
  }
}

function upload(attr, length) {
  attr.clearUpdateRanges();
  attr.addUpdateRange(0,length);
  attr.needsUpdate=true;
}

export function createHands(scene) {
  const slots=128;
  const models=Object.values(shapes);
  const max=slots*Math.max(...models.map(m=>m.count));
  const order=new BufferAttribute(new Uint16Array(slots*Math.max(...models.map(m=>m.indices.length))),1);
  const positions=new BufferAttribute(new Float32Array(max*3),3);
  const normals=new BufferAttribute(new Float32Array(max*3),3);
  const pigment=new BufferAttribute(new Uint8Array(max*4),4,true);
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',positions);
  geometry.setAttribute('normal',normals);
  geometry.setAttribute('pigment',pigment);
  geometry.setIndex(order);
  const rigs=new WeakMap(), bound=[];
  let mesh, first, offset, count, dirty;
  return {
    begin() {
      first=offset=count=0;
      dirty=false;
    },
    add(actor,seat,time) {
      const state=seat.grips ? 'carrying' : actor.state;
      const both=state==='thinking' || state==='working';
      let data=rigs.get(actor);
      if (!data) {
        if (!seat.grips && !both && state!=='reading') return;
        data=rig(actor);
        rigs.set(actor,data);
      }
      if (!mesh) {
        mesh=new Mesh(geometry,data.mesh.material.clone());
        mesh.material.uniforms.spine.value=new Float32Array(4);
        mesh.material.uniforms.facePose.value=new Float32Array(4);
        mesh.name='Keyboard hands';
        mesh.frustumCulled=false;
        scene.add(mesh);
      }
      const delta=time-data.previous;
      data.previous=time;
      const change=delta>0 ? delta/.24 : 1;
      data.mesh.updateWorldMatrix(true,false);
      for (const arm of data.arms) {
        const active=seat.grips ? !!seat.grips[arm.side] : both || (state==='reading' && arm.side===1);
        if (seat.grips || arm.activity==='carrying') arm.reach=active ? 1 : 0;
        if (active) arm.activity=state;
        arm.reach=clamp(arm.reach+(active ? change : -change));
        if (!arm.reach) continue;
        if (bound[count]!==arm) {
          bound[count]=arm;
          dirty=true;
        }
        if (dirty) bind(arm,data.shape,pigment.array,order.array,first,offset);
        pose(arm,data,seat,time,positions.array,normals.array,first);
        first+=data.shape.count;
        offset+=data.shape.indices.length;
        count++;
      }
    },
    end() {
      bound.length=count;
      if (mesh) mesh.visible=!!count;
      geometry.setDrawRange(0,offset);
      if (!count) return;
      upload(positions,first*3);
      upload(normals,first*3);
      if (dirty) {
        upload(order,offset);
        upload(pigment,first*4);
      }
    },
    dispose() {
      mesh?.removeFromParent();
      mesh?.material.dispose();
      geometry.dispose();
    },
  };
}
