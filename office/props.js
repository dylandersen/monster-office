import {
  BufferAttribute, BufferGeometry, CanvasTexture, Color, Group, Mesh, MeshBasicMaterial,
  MeshLambertMaterial, PlaneGeometry, SphereGeometry, Vector3,
} from '../3d/vendor/stage-runtime.js';
import { propModels, PROP_SCALE } from './props-data.js';

// Keep the Blender material boundaries, but draw each carried item in one pass.
function model(name) {
  const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
  const vertices=[], colors=[], indices=[];
  for(const [hex,positions,triangles] of propModels[name]) {
    const color=new Color(hex);
    const start=vertices.length/3;
    for(const index of new Uint16Array(bytes(triangles))) indices.push(start+index);
    for(const value of new Int16Array(bytes(positions))) vertices.push(value/PROP_SCALE);
    while(colors.length<vertices.length) colors.push(color.r,color.g,color.b);
  }
  const geometry=new BufferGeometry();
  geometry.setAttribute('position',new BufferAttribute(new Float32Array(vertices),3));
  geometry.setAttribute('color',new BufferAttribute(new Float32Array(colors),3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const item=new Mesh(geometry,new MeshLambertMaterial({vertexColors:true}));
  item.name=name;
  return item;
}

function floorShadow() {
  const stamp=document.createElement('canvas');
  stamp.width=stamp.height=64;
  const ctx=stamp.getContext('2d');
  const fade=ctx.createRadialGradient(32,32,2,32,32,32);
  fade.addColorStop(0,'#24102288');
  fade.addColorStop(1,'#24102200');
  ctx.fillStyle=fade;
  ctx.fillRect(0,0,64,64);
  const shadow=new Mesh(new PlaneGeometry(2.2,1.7),new MeshBasicMaterial({
    map:new CanvasTexture(stamp),transparent:true,depthWrite:false,
  }));
  shadow.rotation.x=-Math.PI/2;
  return shadow;
}

export function props(scene) {
  const group=new Group(), carry=new Group(), shadow=floorShadow();
  const items=new Map();
  const effects=new Group();
  carry.add(effects);
  function particles(count) {
    const colors=[0xff6550,0xffc12e,0x13c6ba,0x9f63ff,0xf363a6];
    while(effects.children.length<count) {
      const i=effects.children.length;
      effects.add(new Mesh(new SphereGeometry(1,12,8),new MeshLambertMaterial({color:colors[i%colors.length]})));
    }
    effects.children.forEach((m,i)=>m.visible=i<count);
    effects.visible=true;
    return effects.children.slice(0,count);
  }
  const left=new Vector3(), right=new Vector3();
  const water=new Group();
  for(let i=0;i<9;i++) water.add(new Mesh(new SphereGeometry(.04,8,6),
    new MeshLambertMaterial({color:0x72d9ff})));
  carry.add(water);
  group.add(carry,shadow);
  scene.add(group);

  function show(name,x,y,z,scale) {
    if(!items.has(name)) {
      const item=model(name);
      items.set(name,item);
      carry.add(item);
    }
    const item=items.get(name);
    item.visible=true;
    item.position.set(x,y,z);
    item.scale.setScalar(scale);
    return item;
  }
  return {
    hide(){ group.visible=false; },
    pose(p,action,time,flair=0) {
      group.visible=true;
      shadow.visible=p.falling || p.y<.73;
      shadow.position.set(p.x,.045,p.z);
      shadow.material.opacity=p.falling?.75/(1+p.y):Math.max(0,1-p.y);
      carry.position.set(p.x,p.y,p.z);
      carry.rotation.y=p.yaw;
      for(const item of items.values()) item.visible=false;
      water.visible=false;
      const t=p.phase??0;
      effects.visible=false;
      if(action==='juggle' && t>.35 && t<3.95) {
        const fade=Math.min(1,(t-.35)*5,(3.95-t)*5);
        // Alternating throws cross above the face with parabolic flight paths.
        particles(3).forEach((ball,i)=>{
          const phase=(t-.35)*(1.15+flair*.26)+i*2/3;
          const f=phase%1, side=Math.floor(phase)%2?-1:1;
          ball.position.set(side*(1-2*f)*.79,.57+6.7*f*(1-f),.61);
          ball.scale.setScalar(.145*fade);
        });
        carry.updateWorldMatrix(true,false);
        left.set(-.76,.5+.12*Math.sin(t*8),.6).applyMatrix4(carry.matrixWorld);
        right.set(.76,.5-.12*Math.sin(t*8),.6).applyMatrix4(carry.matrixWorld);
        return {'-1':left,1:right};
      }
      if((action==='sneeze'||action==='spin') && t>1.76 && t<3.4) {
        const confetti=action==='spin';
        particles(18).forEach((piece,i)=>{
          const f=Math.max(0,(t-1.76-.014*i)/(1.64-.014*i));
          const a=i*2.4+flair*6.28;
          const spread=f*(1.3+(i%4)*.23);
          piece.position.set(spread*Math.sin(a),Math.max(.06,1.1+(3+i%3)*f-6.4*f*f),
            confetti?spread*Math.cos(a):.55+spread*.52);
          piece.scale.set(.082,.145,.035).multiplyScalar(Math.min(1,6*f,5*(1-f)));
          piece.rotation.set(a+8*f,3*a,10*f);
        });
      }
      const holding=(p.atStop && t>.52) || p.returning;
      // Grip points are in the sculpt's own coordinates, so hands follow
      // the handle, spine or pencil through every tilt and turn.
      if((action==='coffee'||action==='tea') && holding) {
        const sip=t>1.15 ? Math.max(0,Math.sin((t-1.15)*3.5)) : 0;
        const cup=show(action==='tea'?'teaCup':'coffeeMug',.19-.12*sip,.39+.29*sip,.92-.10*sip,1.25);
        cup.rotation.x=-.55*sip;
        cup.localToWorld(right.set(.238,.146,0));
        return {1:right};
      }
      if((action==='sketch' && p.atStop) || (action==='book' && holding)) {
        const sketch=action==='sketch';
        const book=show(sketch?'sketchbook':'book',0,.5,.76,1.32);
        book.rotation.set(sketch?-1.13:-1.38,Math.PI,0,'YXZ');
        book.localToWorld(left.set(.275,.106,-.09));
        if(sketch) {
          const pencil=show('pencil',0,0,0,1.28);
          pencil.position.set(.151+.05*Math.sin(t*9),.24+.055*Math.cos(t*6),.014)
            .applyMatrix4(book.matrix);
          pencil.rotation.set(-.32,0,-.93);
          pencil.localToWorld(right.set(0,.235,0));
        } else book.localToWorld(right.set(-.275,.106,-.09));
        return {'-1':left,1:right};
      }
      if(action==='dance' && p.atStop && t>.48) {
        const beat=Math.sin(t*7);
        const record=show('record',.015,.43+.27*Math.abs(beat),.87,1.17);
        record.rotation.set(-.22,0,.23*beat);
        record.localToWorld(left.set(-.275,.098,0));
        record.localToWorld(right.set(.29,.134,0));
        return {'-1':left,1:right};
      }
      if(action==='water' && t>.35 && t<3.85) {
        const tilt=Math.min(1,(t-.35)/.6,(3.85-t)/.6);
        const can=show('wateringCan',-.48,.8+.52*tilt,.81,1.16);
        can.rotation.x=.68*tilt;
        can.localToWorld(left.set(0,.11,-.26));
        water.visible=tilt>.8;
        // Start the stream at the tilted brass rose, then fall vertically.
        water.position.set(0,.41,.492).applyMatrix4(can.matrix);
        water.children.forEach((drop,i)=>{
          const f=(time*1.9+i/9)%1;
          drop.position.set(.11*f*Math.sin(i*3),.18*f-.47*f*f,.85*f);
        });
        return {'-1':left};
      }
    },
    dispose(){
      group.removeFromParent();
      group.traverse(o=>{
        o.geometry?.dispose();
        o.material?.map?.dispose();
        o.material?.dispose();
      });
    },
  };
}
