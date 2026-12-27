import { bonsai } from './bonsai.js';
import {
  BufferAttribute, BufferGeometry, CanvasTexture, Color, CylinderGeometry, InstancedMesh, MeshBasicMaterial,
  MeshLambertMaterial, Object3D, PlaneGeometry, RoundedBoxGeometry,
  SphereGeometry, TorusGeometry, Vector3,
} from '../3d/vendor/stage-runtime.js';
import { catalog, palette, detail, floorScale } from './layout.js';
import { fittings } from './fittings.js';

import { profiles,sets } from './headquarters-data.js';
const cream = 0xffedcd, white = 0xfff8ee, pine = 0x234344, ink = 0x28343e;
const leaf = 0x477850, rose = 0xc78e88;
const {pine:jade,clay:coral,lilac,ochre:gold,sage:mint,petrol:blue,walnut:wood,oak}=palette;
const cocoa=0x614131, brass=0xd29f59, half=Math.PI/2;
const geometryCache = new Map();

// Share the generated bevel vertices across adjoining triangles. Preserve
// differences in surface normals where an edge is meant to stay sharp.
function bevel(radius,segments) {
  const key='bevel/'+radius+'/'+segments;
  if (geometryCache.has(key))return geometryCache.get(key);
  const raw=new RoundedBoxGeometry(1,1,1,segments,radius);
  const {position,normal}=raw.attributes;
  const positions=[],normals=[],indices=[],unique=new Map();
  for(let i=0;i<position.count;i++){
    const p=[position.getX(i),position.getY(i),position.getZ(i)];
    const n=[normal.getX(i),normal.getY(i),normal.getZ(i)];
    const hash=[...p,...n].map(v=>Math.round(v*1e5)).join(',');
    if(!unique.has(hash)) {
      unique.set(hash,unique.size);
      positions.push(...p);
      normals.push(...n);
    }
    indices.push(unique.get(hash));
  }
  const geo=new BufferGeometry();
  geo.setAttribute('position',new BufferAttribute(new Float32Array(positions),3));
  geo.setAttribute('normal',new BufferAttribute(new Float32Array(normals),3));
  geo.setIndex(indices);
  raw.dispose();
  geometryCache.set(key,geo);
  return geo;
}

function fitting(name) {
  if (!geometryCache.has(name)) {
    const [coordinates,triangles]=profiles[name]??fittings[name];
    const bytes=source=>Uint8Array.fromBase64 ? Uint8Array.fromBase64(source).buffer :
      Uint8Array.from(atob(source),c=>c.charCodeAt(0)).buffer;
    const scale=profiles[name]?20000:name==='worktop'?12288:24576;
    const positions=Float32Array.from(new Int16Array(bytes(coordinates)),v=>v/scale);
    const indices=new Uint16Array(bytes(triangles));
    const geo=new BufferGeometry();
    geo.setAttribute('position',new BufferAttribute(positions,3));
    geo.setIndex(new BufferAttribute(indices,1));
    geo.computeVertexNormals();
    geometryCache.set(name,geo);
  }
  return geometryCache.get(name);
}
function feather() {
  const tile = document.createElement('canvas');
  tile.width = tile.height = 128;
  const ctx = tile.getContext('2d');
  const gradient = ctx.createRadialGradient(64,64,1,64,64,64);
  gradient.addColorStop(0, '#562840cc');
  gradient.addColorStop(.41, '#56284077');
  gradient.addColorStop(.76, '#56284021');
  gradient.addColorStop(1, '#56284000');
  ctx.fillStyle = gradient;
  ctx.fillRect(0,0,128,128);
  return new CanvasTexture(tile);
}

// Build in local coordinates, then instance like shapes across all workstations.
export function furnish(scene, items, architecture=true,level=1,stack=false) {
  let owner = 0, style;
  const assembly=new Object3D();
  const forms = new Map();
  const clay = new MeshLambertMaterial();
  const shade = new MeshBasicMaterial({ map: feather(), transparent: true, opacity: .37, depthWrite: false });
  const plane = new PlaneGeometry(1,1);
  const bead = new SphereGeometry(.5,18,12);
  const sphere = new SphereGeometry(.5, 28, 20);
  const pin = new CylinderGeometry(.5,.5,1,18);
  const cylinder = new CylinderGeometry(.5,.5,1,56);
  const planter = new CylinderGeometry(.5,.38,1,48);
  const rim = new TorusGeometry(.42, .08, 14, 44);
  const boxes = [.012,.04,.088,.16,.24,.125,.22].map((radius,i)=>
    bevel(radius,i>=5||i<2?1:i===2?2:3));
  const custom=(p,name,c,x,y,z,w=1,h=w,d=w)=>shape(p,fitting(name),c,x,y,z,w,h,d);

  function at(parent,x,y,z,yaw=0) {
    const obj = new Object3D();
    obj.position.set(x,y,z);
    obj.rotation.y = yaw;
    parent.add(obj);
    return obj;
  }
  function shape(parent,geometry,color,x,y,z,w,h,d) {
    const obj = at(parent,x,y,z);
    obj.userData.owner = owner;
    obj.scale.set(w,h,d);
    if (!forms.has(geometry)) forms.set(geometry, []);
    forms.get(geometry).push([obj, color]);
    return obj;
  }
  function box(parent,color,x,y,z,w,h,d,round=.05) {
    const r=round/Math.cbrt(w*h*d);
    return shape(parent,boxes[Math.max(w,h,d)<.385?(r<.16?5:6):r<.02?0:r<.054?1:r<.115?2:r<.21?3:4],color,x,y,z,w,h,d);
  }
  const ball = (p,c,x,y,z,w,h=w,d=w) => shape(p,Math.max(w,h,d)<.39?bead:sphere,c,x,y,z,w,h,d);
  const drum = (p,c,x,y,z,w,h,d=w) => shape(p,Math.max(w,d)<.19?pin:cylinder,c,x,y,z,w,h,d);
  const loop = (p,c,x,y,z,size) => shape(p,rim,c,x,y,z,size,size,size);
  const shadow = (p,x,y,z,w,d) => {
    const s = shape(p,plane,0xffffff,x,y+.008,z,w,d,1);
    s.rotation.x = -half;
    return s;
  };
  function pole(p,c,from,to,width) {
    const a = new Vector3(...from), b = new Vector3(...to);
    const mid = a.clone().lerp(b,.5);
    const rod = drum(p,c,mid.x,mid.y,mid.z,width,a.distanceTo(b));
    rod.quaternion.setFromUnitVectors(new Vector3(0,1,0),b.sub(a).normalize());
    return rod;
  }
  function plant(parent,x,y,z,scale,color=cream,jadePlant=false) {
    const p=at(parent,x,y,z);
    p.scale.setScalar(scale);
    shadow(p,0,0,0,1.83,1.7);
    custom(p,'urn',color,0,0,0);
    drum(p,brass,0,.135,0,.889,.065);
    drum(p,cocoa,0,.887,0,.805,.016);
    if (jadePlant) {
      // The jade has paired waxy leaves on ascending woody stalks.
      for(let i=0;i<5;i++) {
        const stem=at(p,0,.87,0,i*2.4);
        const h=.6+i*.28, r=i===4?.14:.64;
        pole(stem,wood,[0,0,0],[0,h,r],.048);
        for(let j=0;j<5;j++) {
          const t=.27+j*.18;
          const pair=at(stem,0,t*h,t*r,j*1.47);
          for(const s of [-1,1])ball(pair,[mint,leaf,0x589276][(j+i)%3],s*.145,.038,0,.36,.127,.275).rotation.z=s*.4;
        }
      }
      return;
    }
    for (let i=0;i<12;i++) {
      const axis=at(p,0,.85,0,i*2.4);
      const h= (.44+.14*(i%4));
      const stem=at(axis,0,0,0);
      stem.rotation.x= .04+ .094*(i%3);
      pole(stem,jade,[0,0,0],[0,h,.17],.034);
      const blade=custom(stem,'frond',[leaf,0x6c9860,0x326752,0x82a96b][i%4],0,h,.17,1,.87+(i%4)*.21,.62);
      blade.rotation.z=(i%5-2)*.11;
    }
  }
  function mug(parent,x,y,z,c) {
    const m = at(parent,x,y,z,-.28);
    shadow(m,0,0,0,.66,.53);
    drum(m,c,0,.144,0,.29,.28);
    drum(m,cocoa,0,.287,0,.226,.01);
    loop(m,c,.16,.15,0,.205);
    ball(m,cream,-.07,.16,.13,.045);
    ball(m,cream,.02,.16,.142,.045);
  }
  function notebook(parent,x,y,z,c,yaw) {
    const book = at(parent,x,y,z,yaw);
    shadow(book,0,0,0,.94,.98);
    box(book,c,0,.03,0,.46,.044,.58,.018);
    box(book,white,.015,.065,0,.42,.065,.53,.022);
    box(book,c,0,.11,0,.46,.034,.58,.015);
    box(book,cream,.026,.13,-.098,.22,.012,.1);
    box(book,ink,.155,.13,0,.026,.02,.586);
  }
  function lamp(parent,x,y,z,c) {
    const light = at(parent,x,y,z,-.55);
    shadow(light,0,0,0,.81,.66);
    custom(light,'base',c,0,0,0);
    pole(light,pine,[0,.06,0],[.13,.68,0],.053);
    ball(light,c,.13,.68,0,.125);
    pole(light,pine,[.13,.68,0],[-.21,.96,0],.055);
    const head = at(light,-.235,.90,0);
    head.rotation.z = -.44;
    custom(head,'dome',c,0,0,0);
    drum(head,brass,0,.177,0,.082,.046);
    ball(head,0xfff6b3,0,-.205,0,.39,.12,.39);
  }
  function emblem(p,x,y,z,s) {
    // Tiny sprouting laptop badges echo Moss's leaves.
    for (const sign of [-1,1]) {
      ball(p,cream,x+sign*.10*s,y,z,.16*s,.32*s,.051*s).rotation.z = -sign*.78;
    }
  }
  function chair(p,c) {
    for (let k=0;k<5;k++) {
      const foot = at(p,0,0,0,k*Math.PI*.4);
      pole(foot,ink,[0,.26,0],[.69,.14,0],.096);
      drum(foot,ink,.69,.11,0,.22,.16).rotation.x=half;
      drum(foot,brass,.69,.11,.083,.09,.012).rotation.x=half;
    }
    shadow(p,0,0,0,2.45,2.29);
    drum(p,ink,0,.41,0,.22,.45);
    drum(p,brass,0,.63,0,.126,.42);
    box(p,ink,0,.74,-.43,.38,.1,1.65);
    pole(p,ink,[0,.72,-1.18],[0,1.67,-1.27],.128);
    custom(p,'pad',c,0,.885,-.09,1.06,1,1.12);
    custom(p,'shell',c,0,.89,-1.21,1,1.12,1);
    for (const s of [-1,1]) {
      pole(p,ink,[s*.33,.86,-1.32],[s*.33,1.8,-1.38],.051);
      ball(p,brass,s*.33,1.79,-1.397,.115,.115,.05);
    }
    box(p,ink,0,1.26,-1.375,1.02,.16,.086);
  }

  function desk(obj,c) {
    const p=at(obj,0,0,-.28);
    const metal=ink;
    const leather=[pine,0x785342,0x425668,0x685956][owner%4];
    chair(p,leather);
    shadow(p,0,1.025,0,1.8,1.57);
    if (owner===3||owner===6) {
      for (const sign of [-1,1]) {
        box(p,leather,sign*1.919,1.24,1.276,.063,1.471,1.236,.114);
        box(p,brass,sign*1.922,1.314,1.154,.073,.051,1.056);
      }
    }
    shadow(p,0,0,1.24,5.14,2.85);
    for(const s of [-1,1]) {
      const trestle=at(p,s*1.61,0,1.24);
      box(trestle,metal,0,.066,0,.195,.112,1.31);
      box(trestle,metal,0,.44,0,.174,.71,.3);
      box(trestle,brass,0,.784,0,.19,.06,.31);
      box(trestle,metal,0,.92,0,.138,.29,.23);
      box(trestle,metal,0,1,0,.21,.077,1.24);
    }
    box(p,metal,0,.89,1.65,3.27,.21,.16);
    custom(p,'worktop',c,0,1.014,1.245);
    box(p,brass,0,1.055,1.9,.35,.018,.008);
    box(p,leather,0,1.137,1.19,1.93,.014,1.12,.02);
    // Anodized base, keycaps, glass, and camera.
    const laptop=at(p,0,1.148,1);
    shadow(laptop,0,0,.02,2.23,1.26);
    box(laptop,0xb6bcb6,0,.029,0,1.34,.058,.768,.038);
    for (let row=0;row<4;row++) for (let key=-5;key<=5;key++) {
      box(laptop,ink,key*.109,.077,-.137+row*.094,.099,.034,.075,.012);
    }
    box(laptop,0x899b98,0,.06,-.28,.43,.01,.149);
    const screen=at(laptop,0,.056,.33);
    screen.rotation.x=.25;
    box(screen,owner%3 ? 0x394554 : 0x285352,0,.363,0,1.339,.74,.069,.033);
    box(screen,0x172f36,0,.361,-.039,1.239,.631,.014);
    for(let line=0;line<6;line++) {
      const w=[.7,.4,.62,.49,.74,.34][line];
      box(screen,[0x8ae7cc,0xbce0fb,0xe8ad84][line%3],.4-w*.5,.57-line*.076,-.051,w,.032,.009);
    }
    emblem(screen,0,.373,.04,.66);
    if (style===3)return;
    const side=owner%2?1:-1;
    mug(p,side*1.32,1.13,.96,owner%3?cream:coral);
    if (style===2) plant(p,-side*1.42,1.13,1.43,.34,cream);
    else if(style===1) notebook(p,-side*1.32,1.13,1.26,blue,-.17);
    else lamp(p,-side*1.49,1.13,1.52,brass);
    if (owner%2===0) {
      const dock=at(p,side*1.3,1.138,1.53,-.17);
      box(dock,pine,0,.029,0,.305,.046,.496);
      box(dock,0x18242e,0,.057,0,.26,.01,.43);
      box(dock,mint,0,.065,0,.128,.01,.019);
    } else {
      for (let j=0;j<2;j++) drum(p,j?brass:ink,1.27,1.17,1.54+j*.1,.053,.55).rotation.z=half;
    }
  }
  function sofa(p,c) {
    shadow(p,0,0,0,7.4,4.05);
    for(const s of [-1,1]) for (const t of [-1,1]) {
      drum(p,wood,s*2.27,.15,t*.94,.186,.30);
      drum(p,brass,s*2.27,.06,t*.94,.19,.079);
    }
    custom(p,'banquette',c,0,.25,0,2.7,1,1.29);
    const back=at(p,0,1.21,-.974);
    back.rotation.x=1.45;
    custom(back,'banquette',c,0,0,0,2.66,1.56,.946);
    const lighter=new Color(c).lerp(new Color(cream),.14);
    for (const s of [-1,1]) {
      shadow(p,s*1.16,.79,.28,2,1.7);
      custom(p,'banquette',lighter,s*1.145,.51,.196,1.138,1,1.076);
      box(p,c,s*2.475,.92,.14,.406,1.08,2.24,.20);
      box(p,lighter,s*2.48,1.448,.14,.362,.05,2.07);
      // Vertical channel stitching on the bolster.
      for (let j=0;j<5;j++) box(p,lighter,s*(.23+.466*j),1.43,-.929,.022,1.06,.028).rotation.x=-.12;
    }
  }

  function meeting(p,c) {
    shadow(p,0,0,0,7,5.9);
    for (const s of [-1,1]) {
      shape(p,planter,wood,s*1.45,.567,0,.76,1.12,1.26);
      drum(p,brass,s*1.45,.078,0,.73,.117,1.11);
      for(const j of [-1,0,1]) {
        const seat=at(p,j*1.81,0,s*1.79,s>0?Math.PI:0);
        drum(seat,ink,0,.088,0,1.12,.135);
        drum(seat,brass,0,.43,0,.121,.642);
        shadow(seat,0,.86,0,1.22,1.08);
        custom(seat,'pad',c,0,.737,0,.73,.88,.72);
        custom(seat,'shell',c,0,.75,-.716,.746,.724,.78);
      }
    }
    custom(p,'banquette',oak,0,1.11,0,3.16,.48,1.04);
    custom(p,'banquette',c,0,1.248,0,1.353,.08,.267);
    for(let i=0;i<3;i++) {
      notebook(p,-1.8+i*1.68,1.245,i===1?-.653:.648,i===1?coral:pine,.22-i*.06);
      mug(p,-1.16+i*1.68,1.245,i===1?-.683:.62,white);
    }
    plant(p,0,1.28,0,.395,brass);
  }
  function recordPlayer(p,c) {
    shadow(p,0,0,0,4.6,1.92);
    for(const s of [-1,1]) {
      for(const k of [-1,1]) drum(p,brass,s*1.49,.158,k*.4,.123,.31);
      box(p,ink,s*1.31,1.66,0,.68,1.02,.694);
      for(const y of [1.53,1.943]) {
        const r=y>1.6?.19:.434;
        drum(p,0x192328,s*1.31,y,.353,r,.048).rotation.x=half;
        drum(p,brass,s*1.31,y,.386,r*.48,.027).rotation.x=half;
      }
    }
    box(p,c,0,.68,0,3.54,.9,1.06);
    box(p,cocoa,0,.68,.521,3.24,.696,.065);
    for(let j=0;j<23;j++) box(p,[ink,coral,pine,cream,oak][j%5],-1.47+j*.09,.675,.553,.074,.612,.065);
    box(p,ink,1.02,.679,.573,1.045,.351,.051);
    drum(p,cream,1.322,.679,.62,.156,.054).rotation.x=half;
    box(p,wood,0,1.208,0,1.61,.176,1);
    drum(p,ink,-.16,1.334,0,.93,.089);
    drum(p,coral,-.16,1.385,0,.266,.032);
    pole(p,cream,[.57,1.493,-.23],[.156,1.43,.24],.044);
  }
  // Cork board with pinned sketches, a photo and color swatches.
  function whiteboard(p,c) {
  for(const sign of [-1,1]){
    box(p,c,sign*1.45,.095,0,.19,.15,1.19);
    box(p,c,sign*1.45,1.27,0,.111,2.34,.13);
    for(const t of [-1,1]) ball(p,ink,sign*1.45,.075,t*.484,.157);
  }
  const board=at(p,0,2.06,0);
  box(board,c,0,0,0,3.18,2.30,.20,.09);
  box(board,0xf5efd9,0,0,.12,2.94,2.08,.06);
  for (let i=0;i<7;i++) {
    const note=at(board,[-1,-.22,.87,-.89,-.21,.48,1][i],[.43,.36,.31,-.48,-.5,-.46,-.51][i],.17);
    note.rotation.z=[.12,-.14,.06,-.21,.06,.17,-.06][i];
    const wide = i<3;
    box(note,wide?white:[gold,rose,mint,0xffdd7f][i-3],0,0,0,wide?.69:.43,wide?.89:.42,.022);
    ball(note,[coral,jade,gold][i%3],0,wide?.36:.16,.04,.085);
    if (i === 0) {
      ball(note,gold,0,0,.033,.48,.48,.035);
      for (const sign of [-1,1]) ball(note,ink,sign*.09,0,.06,.042,.078,.031);
    } else if (i === 2) {
      box(note,blue,0,0,.021,.59,.56,.018);
      ball(note,leaf,0,-.16,.051,.54,.23,.06);
      ball(note,cream,-.11,.08,.041,.15);
    } else if (i === 1) {
      for (let j=0;j<4;j++) box(note,[mint,rose,blue,blue][j],0,.20-j*.139,.039,j==3?.27:.5,.066,.03);
    }
  }

  }
  function library(shelf,c) {
  shadow(shelf,0,.01,0,4.8,2.3);
  box(shelf,cocoa,0,.73,-.3,3.56,1.32,.13);
  for (const y of [.14,.75,1.37]) box(shelf,c,0,y,0,3.66,.126,.84);
  for (const x of [-1.76,0,1.76]) box(shelf,c,x,.73,0,.119,1.3,.82);
  for (const row of [0,1]) for(const sign of [-1,1]) {
    if (row && sign > 0) {
      box(shelf,rose,.88,.48,.072,1.31,.48,.68);
      box(shelf,cream,.88,.52,.426,.42,.12,.03);
    } else for (let j=0;j<7;j++) {
      const book = at(shelf,sign*(.22+j*.184),.20+row*.61,.1);
      const height = .34 + ((j+row*3)%4)*.054;
      if(j===6) book.rotation.z = -sign*.33;
      box(book,[coral,gold,cream,mint,blue,lilac,jade][(j+row+sign+1)%7],0,height/2,0,.166,height,.47,.025);
      box(book,cream,0,.11,.244,.155,.038,.012);
    }
  }
    if(style===0) {
      // Edge compute nodes, a little scope and a ceramic prototype.
      box(shelf,ink,.83,1.498,0,1.72,.129,.689);
      for(let k=0;k<4;k++) {
        const unit=at(shelf,.211+k*.416,1.57,0);
        box(unit,0x445054,0,.36,0,.386,.704,.585);
        for(let j=0;j<5;j++)box(unit,0x142d31,0,.184+j*.077,.301,.307,.044,.027);
        for(let t=0;t<2;t++)ball(unit,t?gold:0x7bf1a6,.154*t-.082,.6,.31,.064);
      }
      box(shelf,pine,-.89,1.83,0,1.32,.722,.63);
      box(shelf,ink,-.89,1.84,.324,1.18,.574,.057);
      for(let j=0;j<18;j++) {
        const point=i=>[-1.38+i*.054,1.82+.14*Math.sin(i*.82)*Math.cos(i*.26),.367];
        pole(shelf,0x8bdebf,point(j),point(j+1),.031);
      }
      ball(shelf,brass,-.53,1.61,.367,.06);
    } else {
      plant(shelf,-1.31,1.439,0,.627,jade);
      notebook(shelf,.97,1.44,0,lilac,.21);
      notebook(shelf,.92,1.56,0,coral,-.17);
      const bot=at(shelf,0,1.45,.035,-.28);
      drum(bot,ink,0,.112,0,.516,.218);
      box(bot,white,0,.48,0,.72,.59,.52,.21);
      box(bot,pine,0,.485,.228,.57,.325,.133,.112);
      for (const sign of [-1,1]) {
        ball(bot,0x9aebbc,.13*sign,.482,.298,.077,.119,.048);
        ball(bot,brass,.36*sign,.45,0,.125,.282,.31);
      }
    }
  }
  // Coffee bar with a lever, cup, beans and stacked saucers.
  function coffeeBar(coffee,c) {
  shadow(coffee,0,.01,0,3.72,2.42);
  box(coffee,c,0,.71,0,2.4,1.34,.96,.09);
  for(const sign of [-1,1]) {
    box(coffee,c,sign*.589,.76,.49,1.13,1.12,.073);
    ball(coffee,gold,sign*.19,.85,.578,.129);
  }
  box(coffee,oak,0,1.42,0,2.58,.16,1.12);
  if(style===1){
    plant(coffee,-.74,1.50,0,.59,cream);
    for(let j=0;j<3;j++){drum(coffee,[jade,coral,white][j],.05+j*.39,1.782,.083,.348,.57);drum(coffee,brass,.05+j*.39,2.08,.083,.369,.069);}return;
  }
  box(coffee,ink,.41,2,-.18,1.23,1.03,.56,.11);
  box(coffee,ink,.41,2.33,.17,1.23,.39,.55,.12);
  box(coffee,cocoa,.41,2.32,.459,.96,.177,.036);
  box(coffee,ink,.41,1.562,.166,1.09,.108,.51);
  for(const j of [0,1,2]) ball(coffee,[gold,leaf,cream][j],.16+j*.25,2.32,.482,.093);
  drum(coffee,ink,.41,2.1,.24,.219,.222);
  mug(coffee,.41,1.62,.27,white);
  for(const j of [0,1,2,3]) drum(coffee,j%2?white:blue,-.58,1.55+j*.066,.14,.53,.066);
  }
  const makers = {
    grove(p,c) {
      shadow(p,0,.016,0,6.1,5.7);
      for(const x of [-1,1]) for(const z of [-1,1]) box(p,c,x*1.12,.18,z*.69,.43,.36,.38,.07);
      box(p,c,0,.39,0,3.62,.27,2.54,.12);
      box(p,brass,0,.54,0,3.48,.052,2.43);
      box(p,pine,0,.804,0,3.35,.54,2.31,.18);
      box(p,jade,0,1.03,0,3.59,.16,2.55,.078);
      box(p,0x43362a,0,1.084,0,3.34,.094,2.3,.05);
      for(let j=0;j<105;j++) {
        const a=j*2.4, r=Math.sqrt((j+.5)/105);
        ball(p,[0x517233,0x708e43,0x81994c,0x425c2c][j%4],1.42*r*Math.cos(a),1.121,
          .94*r*Math.sin(a),.32+.14*Math.sin(j),.09+.06*(j%3),.32);
      }
      for(const {geometry,color} of bonsai()) shape(p,geometry,color,0,0,0,1,1,1);
    },

    desk, sofa, meeting,board:whiteboard, shelf:library, cart:coffeeBar, console:recordPlayer,
    plant:(p,c)=>plant(p,0,0,0,1.08,c,style===1),
    table(p,c) {
      shadow(p,0,0,0,3.73,2.28);
      for (const s of [-1,1]) drum(p,wood,s*.8,.298,0,.45,.593,.79);
      drum(p,c,0,.632,0,2.59,.139,1.542);
      notebook(p,-.54,.71,0,jade,.32);
      notebook(p,-.47,.84,0,cream,-.17);
      mug(p,.49,.71,.123,blue);
      mug(p,.3,.71,-.313,cocoa);
    },
    lamp(p,c) {
      shadow(p,0,0,0,2.3,2.3);
      drum(p,pine,0,.058,0,1.03,.112);
      drum(p,brass,0,1.62,0,.08,3.16);
      drum(p,c,0,2.43,0,.163,.43);
      custom(p,'shade',c,0,2.774,0);
      ball(p,0xffe7b4,0,2.784,0,.78,.32,.78);
    },
    planter(p,c) {
      shadow(p,0,0,0,4.53,2.44);
      box(p,c,0,.521,0,3.73,.97,1.04,.12);
      box(p,cocoa,0,1,0,3.47,.062,.86);
      for(let j=0;j<5;j++) plant(p,-1.43+.716*j,.388,0,.638+j%2*.091,c);
      box(p,brass,0,.186,0,3.735,.054,1.051);
    },
    rug(p,c) {
      const [,w,d]=catalog.rug;
      const wool=new Color(c).lerp(new Color(cream),.17);
      box(p,wool,0,.001,0,w,.009,d,.025);
      for (const s of [-1,1]) {
        box(p,cream,s*(w/2-.17),.007,0,.035,.004,d-.34);
        box(p,cream,0,.007,s*(d/2-.17),w-.34,.004,.035);
        for(let j=-10;j<=10;j++)box(p,cream,j*.272,.009,s*(d/2-.376),.125,.007,.041);
      }
    },
    ottoman(p,c) {
      shadow(p,0,0,0,3,3);
      drum(p,wood,0,.21,0,1.78,.31);
      custom(p,'banquette',c,0,.23,0,1.03,1.79,1);
      custom(p,'pad',new Color(c).lerp(new Color(white),.084),0,.78,0,1.12,1,1.21);
      drum(p,brass,0,.92,0,.09,.025);
      shadow(p,0,.933,0,1.65,1.53);
    },
  };
  function sculpt(p,id,finish) {
    const trim={patisserie:0x174849,printer:0x174849,automaton:0x87c6ac,lagoon:0x174849,plumtree:0xf3a2ae,scope:0x174849,booth:0x174849}[id];
    for(const [name,c,x,y,z,w,h,d,rx,ry,rz] of sets[id])custom(p,name,finish && c===trim?finish:c,x,y,z,w,h,d).rotation.set(rx,ry,rz);
  }
  for(const id in sets)makers[id]=(p,c)=>{sculpt(p,id,c===palette[catalog[id][4]]?null:c);shadow(p,0,0,0,catalog[id][1]*1.4,catalog[id][2]*1.6)};
  if(architecture) {
    if(level!=null) {
      sculpt(at(assembly,35.4,0,10),'lift');
      if(stack){
        owner=-1;
        sculpt(at(assembly,35.4,0,.2),'stairs');
        owner=0;
      }
    }

    const world=at(assembly,0,0,0);
    world.scale.set(floorScale,1,floorScale);
    // Wide plank floor above an exposed walnut edge and inset bronze trim.
    shadow(world,0,-.84,0,46,31);
    for(const x of [-10,0,10]) shadow(world,x,-.83,0,22,28);
    box(world,0x193f3e,0,-.521,0,30.67,.473,20.58,.15);
    box(world,brass,0,-.306,0,30.76,.064,20.66);
    box(world,wood,0,-.216,0,30.8,.162,20.7);
    for(let i=0;i<24;i++) {
      const z=-9.87+i*.855;
      const join=-10+(i*7)%19;
      for (const [left,right] of [[-15.31,join],[join,15.31]]) {
        box(world,[0xdeb890,0xdfbf9e,0xe0ba95,0xeac9a3,0xe0bd94][(i+(left===join?2:0))%5],(left+right)/2,-.075,z,right-left-.009,.15,.848,.025);
      }
    }
    if(level===0) {
      // Checkerboard terrazzo and a brass inlay around the service aisle.
      for(let ix=0;ix<20;ix++)for(let iz=0;iz<13;iz++)
        box(world,(ix+iz)%2?0xe6c3a2:0xf6dfc0,-14.49+ix*1.52,-.019,-9.43+iz*1.57,1.519,.04,1.565);
      for(const x of [-5.25,1.6])box(world,brass,x,.014,0,.055,.011,20);
      for(const x of [-10,-5,0,5,10]){
        const back=at(world,x,0,-9.3);
        box(back,coral,0,3.31,0,5.04,6.64,.41);
        ball(back,cream,0,3.94,.18,4.33,4.67,.31);
        box(back,cream,0,2.14,.18,4.33,3.73,.28);
        ball(back,0x83b6b0,0,3.94,.35,3.94,4.25,.25);
        box(back,0x83b6b0,0,2.76,.35,3.94,2.43,.25);
        for(let j=-6;j<=6;j++){
          const h=.4+1.75*(.5+.47*Math.sin(x+2*j));
          box(back,j%2?0x466d6b:0x598785,j*.294,1.58+h/2,.52,.31,h,.11);
        }
        for(const dx of [-.97,0,.97])box(back,cream,dx,3.55,.61,.063,dx?3.54:4.74,.08);
        box(back,cream,0,3.86,.61,4,.1,.13);
        box(back,wood,0,1.56,.61,4.31,.19,.49);
        box(back,pine,0,.74,.53,5,1.43,.23);
      }
    }
    // Recessed sunroom. Low steel glazing keeps the bay-facing edge open.
    shadow(world,18,-.84,2,15,25);
    box(world,0x193f3e,18.49,-.521,2,6.509,.473,16.58);
    box(world,brass,18.54,-.306,2,6.51,.064,16.66);
    box(world,wood,18.56,-.216,2,6.51,.162,16.7);
    for(let i=0;i<19;i++)box(world,[0xdeb890,0xe5bf98,0xdfbb93][i%3],18.525,-.075,-5.595+i*.855,6.43,.15,.848,.02);
    box(world,cream,18.48,.94,-6.089,6.48,1.87,.34,.086);
    box(world,0x95c8cd,18.48,2.88,-6.084,6.43,2.25,.121);
    for(let j=0;j<6;j++)ball(world,[0x76a29b,0x568484,0x568e8c][j%3],15.96+j,1.886,-5.989,1.446,1.11+.6*Math.cos(j*1.515),.074);
    for(let j=0;j<5;j++)box(world,pine,15.4+j*1.543,2,-5.935,.115,4.15,.165);
    for(const y of [1.661,4.016])box(world,pine,18.5,y,-5.914,6.48,.139,.177);
    box(world,pine,15.301,2.05,-7.964,.188,4.143,4.12);
    box(world,oak,18.48,1.652,-5.865,6.51,.148,.438);
    // A different hand-built miniature lives inside each glazed bay.
    const bay=at(world,18.48,1.76,-5.88);
    if(level===0){
      // Numbered pigeonholes, brass pulls, a red parcel and envelopes.
      box(bay,wood,0,.89,0,5.92,2.06,.19);
      for(let j=0;j<6;j++)for(let i=0;i<3;i++){
        const x=(j-2.5)*.94,y=.25+i*.62;
        box(bay,(i+j)%2?pine:jade,x,y,.15,.9,.58,.12);
        box(bay,brass,x,y+.03,.25,.38,.23,.07);
        box(bay,cream,x,y+.04,.29,.24,.096,.02);
        ball(bay,brass,x,y-.13,.28,.09);
        if((i*7+j)%4===0){
          const letter=at(bay,x+.02,y+.1,.32);
          letter.rotation.z=(i-1)*.19;
          box(letter,white,0,0,0,.61,.35,.04);
          for(const s of [-1,1])pole(letter,brass,[0,-.04,.03],[s*.29,.15,.03],.023);
          ball(letter,coral,0,-.04,.06,.08);
        }
      }
      box(bay,coral,1.4,.17,.38,.95,.39,.36);
      box(bay,cream,1.4,.17,.38,.09,.42,.39);
      for(const s of [-1,1])loop(bay,cream,1.4+.1*s,.46,.41,.21);
    }else if(level===2){
      // Analog test instruments and a bundle of colorful patch leads.
      box(bay,ink,0,1,.02,6.1,2.28,.22);
      for(let j=-2;j<=2;j++){
        const x=1.13*j;
        loop(bay,brass,x,1.42,.13,1);
        ball(bay,cream,x,1.42,.15,.9,.91,.18);
        for(let i=-3;i<=3;i++)box(bay,pine,x+.32*Math.sin(i*.53),1.42+.32*Math.cos(i*.53),.26,.036,.08,.028).rotation.z=-i*.53;
        pole(bay,coral,[x,1.42,.28],[x+.28*Math.sin(j*.9+1),1.42+.26*Math.cos(j*.9+1),.28],.048);
        ball(bay,pine,x,1.42,.29,.116);
        for(let i=0;i<4;i++)box(bay,i===2?coral:mint,x-.3+i*.2,.72,.17,.13,.12,.09);
        for(const s of [-1,1])ball(bay,brass,x+.23*s,.42,.24,.12);
        for(let i=0;i<6;i++){
          const pt=k=>[x+.23+k*.112,.42-.25*Math.sin(k*Math.PI/6),.3];
          if(j<2)pole(bay,[mint,coral,blue,gold][j+2],pt(i),pt(i+1),.052);
        }
      }
    }else if(level===3){
      for(const y of [0,1.13])box(bay,oak,0,y,0,6.2,.12,.5);
      for(let j=0;j<7;j++){
        const x=(j-3)*.84;
        plant(bay,x,.06,.03,.32,(j%2)?cream:coral);
        drum(bay,[blue,jade,cream][j%3],x,1.41,.04,.43,.49);
        drum(bay,brass,x,1.68,.04,.45,.111);
        box(bay,white,x,1.42,.25,.28,.16,.03);
      }
    }else if(level===4){
      box(bay,0x223a52,0,1,.05,6.18,2.46,.23);
      for(const [x,y,r] of [[-1.93,1.33,.38],[.84,.56,.24],[2,1.49,.54]]){
        ball(bay,x>1?gold:mint,x,y,.23,r);
        loop(bay,cream,x,y,.31,r*1.58).scale.y=r*.63;
      }
      const pt=i=>[-2.71+i*.45,1+.48*Math.sin(i*1.82),.31];
      for(let j=0;j<13;j++){
        ball(bay,cream,...pt(j),j%3===0?.131:.071);
        if(j)pole(bay,brass,pt(j-1),pt(j),.027);
      }
    }else{
    // Victorian bay windows stagger up the hill outside the sunroom.
    for(let i=0;i<4;i++) {
      const house=at(world,16.17+i*1.543,1.975+i*.136,-5.935);
      const color=[0xe8ba84,0xdf9a83,0x65968d,0x8d92a9][i];
      box(house,color,0,.018,0,1.16,1.58,.094);
      box(house,color,0,.764,0,.823,.823,.085).rotation.z=Math.PI/4;
      box(house,cream,0,.774,.034,1.28,.089,.13);
      for(const sign of [-1,1])pole(house,cream,[0,1.35,.027],[sign*.636,.744,.027],.103);
      ball(house,pine,0,.977,.062,.167,.167,.031);
      box(house,white,0,.401,.057,1.028,.561,.136);
      for(let j=-1;j<=1;j++){
        box(house,0x39616a,j*.303,.44,.142,.233,.347,.046);
        box(house,cream,j*.303,.485,.168,.241,.03,.034);
      }
      box(house,white,0,.188,.092,1.171,.079,.188);
      box(house,pine,-.216,-.236,.042,.382,.738,.091);
      box(house,cream,.26,-.106,.042,.338,.348,.07);
    }
    for(let i=0;i<2;i++)plant(world,20.43+.493*i,1.747,-5.696,.313+i*.1,cream);
    }
    if(level>=2){
      const lab=level===2, garden=level===3;
      // Each level has a distinct floor finish. Preserve the same pick plane.
      for(let i=0;i<20;i++)for(let j=0;j<12;j++){
        const c=lab?[0xa9b9b3,0xb1c1bf,0xb4c0b8]:garden?[0xb4c481,0xbace98,0xc1ce91]:[0xb47a54,0xc79065,0xb77e57];
        box(world,c[(i*7+j*5)%3],i*1.523-14.48,-.02,j*1.7-9.39,1.519,.045,1.695,.009);
      }
      if(lab){
        box(world,0x344e59,0,3.51,-10.07,30.61,7.08,.47);
        box(world,0x39535a,-15.14,3.5,-1.67,.51,7,16.6);
        // Long ribbon windows and the suspended yellow crane.
        for(let j=0;j<10;j++){
          const x=-13.5+3*j;
          box(world,0x98c7ca,x,4.45,-9.79,2.82,3.9,.15);
          for(let k=-2;k<=2;k++){
            const h=.64+Math.sin(k*6.11+j*1.48)*.5;
            box(world,blue,x+.53*k,2.5+h/2,-9.67,.53,h,.12);
          }
          box(world,0x344e59,x,5,-9.61,3,.14,.12);
          box(world,gold,x,2.51,-9.61,2.93,.13,.22);
          if(j%2) {
            for(const dx of [-1,1])pole(world,ink,[x+dx,6.8,-9.6],[x+dx,6.8,-7.6],.06);
            box(world,cream,x,6.7,-7.6,3.15,.22,.54);
          }
        }
        for(const y of [1,5.6,6.3])box(world,y===1?gold:coral,-14.73,y,-1.66,.19,.23,16.5);
        for(let j=0;j<4;j++){
          const panel=at(world,-14.71,3.4,-7.42+j*3.8,half);
          box(panel,blue,0,0,0,3.36,3.52,.15);
          for(let i=-5;i<=5;i++){
            box(panel,0x7092a0,0,i*.27,.09,3,.02,.02);
            box(panel,0x7092a0,i*.27,0,.09,.02,3,.02);
          }
          loop(panel,cream,0,0,.13,1.8);
          for(let i=0;i<j+2;i++)box(panel,white,-.78+i*.4,.3*Math.sin(i),.17,.27,.54,.14).rotation.z=i*.59;
        }
        for(const x of [-9,2.8]){
          box(world,ink,x,4.1,-6.41,.36,8.2,.42);
          for(let j=0;j<6;j++)box(world,gold,x,j*.63+1,-6.15,.39,.22,.07).rotation.z=-.4;
        }
        box(world,gold,-3.1,8.28,-6.4,12.19,.64,.57);
        for(let i=0;i<8;i++)box(world,ink,-8.3+i*.27,8.28,-6.09,.12,.51,.05).rotation.z=-.44;
        box(world,coral,-.32,7.8,-6.39,1.31,.71,.84);
        pole(world,ink,[-.32,7.71,-6.39],[-.32,5.62,-6.39],.087);
        loop(world,brass,-.32,5.36,-6.39,.78);
      }else if(garden){
        // A timber winter garden with mountains in cut paper relief.
        box(world,0xafd5c2,0,3.29,-10.03,30.64,6.77,.4);
        for(let j=0;j<12;j++){
          const x=-13.5+j*2.4;
          ball(world,j%2?0x67967d:0x80b1a1,x,1.6,-9.79,4.5,4+j%3,.13);
          ball(world,0x497a65,x,1.36,-9.62,3.96,3+.8*Math.cos(j),.12);
        }
        box(world,pine,0,1.07,-9.56,30.6,2.14,.24);
        for(let j=0;j<13;j++){
          const x=-15+j*2.5;
          box(world,wood,x,3.5,-9.35,.18,7,.26);
          if(j%2===0)box(world,oak,x,6.94,-7.16,.27,.28,5.8);
          if(j%2){
            pole(world,brass,[x,6.98,-5],[x,5.49,-5],.045);
            ball(world,0xffd78f,x,5.13,-5,.79,1.21,.79);
          }
        }
        for(const z of [-5,-7,-9.25])box(world,wood,0,7.01,z,30.53,.27,.32);
        box(world,wood,-14.97,2.38,-1.5,.25,4.76,16.83);
        for(let j=0;j<40;j++){
          const h=4.28+.43*Math.cos(j*1.21);
          drum(world,j%2?leaf:0x809356,-14.6,h/2,-9.36+.40*j,.29,h);
        }
        for(let j=0;j<6;j++)plant(world,-14,0,-8.94+j*2.91,1.5,wood);
      }else{
        // Low parapet, downtown relief, mast lights and a string of lanterns.
        for(let j=0;j<28;j++){
          const x=-14.3+j*1.06,h=1.6+3.66*Math.abs(Math.cos(j*1.83));
          const block=at(world,x,0,-9.97);
          box(block,[0x5b8190,0x7c97af,0x678e99][j%3],0,h/2,0,1,h,.5);
          if(j%3===0)drum(block,brass,0,h+.41,0,.069,.99);
          for(let k=0;k<(h-.6)/.61;k++)for(let c=-1;c<=1;c++)
            box(block,(k*5+c+j)%3?0xacc8ca:0xffdea0,c*.26,.45+k*.61,.26,.15,.27,.04);
        }
        for(const y of [.14,1.58]){
          box(world,pine,0,y,-9.51,30.17,.15,.19);
          box(world,pine,-14.93,y,-1,.17,.15,17.26);
        }
        for(let j=0;j<21;j++)box(world,pine,-14.9+j*1.49,.81,-9.51,.093,1.5,.15);
        for(let j=0;j<13;j++)box(world,pine,-14.93,.81,-9.45+j*1.39,.093,1.5,.15);
        for(const x of [-14.5,0,14.5])drum(world,pine,x,3.52,-7.85,.14,7.14);
        for(const start of [-14.5,0]){
          const pt=j=>[start+14.5*j/16,7.08-1.39*Math.sin(j*Math.PI/16),-7.85];
          for(let j=0;j<16;j++){
            pole(world,ink,pt(j),pt(j+1),.045);
            const [x,y,z]=pt(j);
            ball(world,j%4===1?coral:j%4===3?mint:0xffeda3,x,y-.28,z,.29,.57,.29);
          }
        }
      }
    }else{
    // Back wall. Twin-height steel windows with a distant city relief.
    box(world,0xece0cb,0,3.31,-10.075,30.51,6.66,.4,.12);
    box(world,0x729889,-15.08,3.31,-1.64,.4,6.66,17.28,.12);
    box(world,pine,-14.836,.18,-1.61,.15,.36,17.16);
    box(world,pine,0,.18,-9.796,30,.36,.16);
    box(world,cream,0,6.66,-10.074,30.56,.145,.53);
    box(world,cream,-15.08,6.66,-1.64,.53,.145,17.32);
    if(level!==0){
    box(world,0xa1cbd3,-2.92,3.89,-9.811,15.48,4.44,.157);
    ball(world,0xffdf9c,.372,4.89,-9.688,1.38,1.38,.038);
    for (let i=12;i<24;i++) {
      const x=-10.24+i*.639, h=.81+((i*19)%13)*.112;
      const z=-9.67+(i%2)*.067;
      box(world,[0x7ca9b9,0x87afb9,0x7095ad,0x96b5b3][i%4],x,1.68+h/2,z,.73,h,.069);
      for(let j=0;j<Math.floor(h/.34);j++) for(const s of [-1,1]) {
        box(world,(i+j+s)%4===0?0xfde8bb:0xb2d1d7,x+s*.147,1.81+j*.34,z+.048,.135,.191,.02);
      }
      if (i%4===2) pole(world,0x6088a1,[x,1.68+h,z],[x,2.21+h,z],.034);
    }
    // Bay panorama, with the headlands and two vermilion suspension towers
    // in the west panes, downtown beyond the workbenches.
    const bridge=at(world,-6.81,2.35,-9.536);
    box(bridge,0x74a9b7,0,-.27,0,7.55,.73,.063);
    for(const sign of [-1,1]){
      for(const j of [-1,1]) box(bridge,0xb44c36,sign*1.799+.14*j,.725,.049,.103,2.56,.063);
      for(let j=0;j<4;j++)box(bridge,0xc95438,sign*1.799,.32+.505*j,.05,.36,.101,.064);
    }
    box(bridge,coral,0,.072,.049,7.63,.138,.081);
    const height=x=>Math.abs(x)<1.8?.595+1.34*(x/1.8)**2:.371+1.57*((3.85-Math.abs(x))/2.05)**2;
    for(let j=-19;j<19;j++){
      const a=j*.2,b=a+.2;
      pole(bridge,0xc24829,[a,height(a),.052],[b,height(b),.052],.064);
      if(j%2===0)box(bridge,coral,a,.086+height(a)*.5,.039,.021,height(a)-.11,.026);
    }
    const landmark=at(world,2.136,1.781,-9.587);
    shape(landmark,planter,0x6091a2,0,1.42,0,.563,2.84,.061).rotation.z=Math.PI;
    ball(landmark,0x6091a2,0,2.803,0,.423,.61,.053);
    for(let j=0;j<15;j++)box(landmark,0x9bc3c6,0,.31+j*.17,.043,.435-j*.004,.031,.013);
    pole(world,0x739dac,[.731,1.73,-9.542],[.731,4.58,-9.542],.1);
    for(let k=0;k<2;k++)pole(world,white,[.447+.57*k,1.74,-9.53],[.731,4.28,-9.53],.066);
    for(let j=0;j<=8;j++) box(world,ink,-10.68+j*1.94,3.9,-9.448,.107,4.57,.182);
    for(let y of [1.654,4.717,6.126]) box(world,ink,-2.92,y,-9.45,15.72,.106,.22);
    box(world,wood,-2.92,1.59,-9.587,16,.136,.65);
    for(let j=0;j<4;j++){
      box(world,cream,-8.74+3.88*j,5.94,-9.382,3.74,.322,.155);
      drum(world,oak,-8.74+3.88*j,5.79,-9.35,.111,3.79).rotation.z=half;
    }
    // Timber battens, canisters and a gallery clock over the kitchenette.
    box(world,pine,10,3.38,-9.76,9.98,6.48,.224);
    for(let j=0;j<15;j++) box(world,wood,11.321+.24*j,3.38,-9.573,.115,6.45,.161);
    for(let row=0;row<2;row++) {
      const y=3.27+row*1.18;
      box(world,oak,8.06,y,-9.34,5.09,.135,.609);
      for(let j=0;j<6;j++) {
        const x=5.98+j*.56;
        drum(world,[cream,gold,mint,cocoa][(j+row)%4],x,y+.364,-9.372,.442,.59);
        drum(world,brass,x,y+.667,-9.372,.446,.047);
      }
      plant(world,9.861,y+.08,-9.37,.45,white);
    }
    const clock = at(world,12.93,4.29,-9.346);
    clock.scale.x=1/floorScale;
    drum(clock,brass,0,0,0,1.984,.186).rotation.x=half;
    drum(clock,pine,0,0,.116,1.85,.092).rotation.x=half;
    for(let i=0;i<12;i++){
      const a=i*Math.PI/6;
      box(clock,cream,Math.sin(a)*.786,Math.cos(a)*.786,.17,.045,.147,.035).rotation.z=-a;
    }
    pole(clock,cream,[0,0,.199],[.427,.514,.199],.05);
    pole(clock,cream,[0,0,.199],[-.397,.227,.199],.071);
    ball(clock,coral,0,0,.223,.143);
    }
    // Silent acoustic panels and a set of abstract relief prints.
    for(let i=0;i<4;i++){
      const p=at(world,-14.77,3.77,-6.86+i*3.63,half);
      box(p,wood,0,0,0,3.177,3.82,.121);
      box(p,white,0,0,.069,3.029,3.65,.096);
      const theme=[blue,coral,0xb19f86,pine][i];
      box(p,theme,0,0,.136,2.669,3.281,.052);
      ball(p,cream,i%2?.42:-.41,.571,.19,1.214,1.214,.04);
      for(let k=0;k<3;k++) {
        const h=1.27+.68*Math.cos(k+i*.94);
        box(p,[0xcc8049,0x244c4a,0xe1ae77][(k+i)%3],-.777+.777*k,-1.49+h/2,.227,.746,h,.093,.23);
      }
    }
    for (let i=0;i<13;i++) box(world,wood,-14.77,3.4,4.853+i*.154,.143,6.42,.079);
    for (const x of [-13.83,-10.98,4.98,10.98,14.93]) {
      box(world,pine,x,3.33,-9.703,.208,6.624,.276);
      pole(world,ink,[x,6.44,-9.53],[x,6.44,-7.85],.067);
      pole(world,brass,[x,6.44,-7.85],[x,5.176,-7.85],.044);
      custom(world,'shade',x===4.98||x===-10.98?coral:pine,x,4.931,-7.85);
      ball(world,0xffecb6,x,4.949,-7.85,.929,.235,.929);
    }
  }
  }
  for (const obj of items) {
    owner=obj.id;
    style=detail(obj);
    const root=at(assembly,obj.x,0,obj.z,obj.turn*Math.PI/4);
    makers[obj.type](root,palette[obj.finish]);
  }
  assembly.updateMatrixWorld();
  const instances=[];
  for (const [geometry,list] of forms) {
    const flat=geometry===plane;
    const batch=new InstancedMesh(geometry,flat?shade:clay,list.length);
    batch.userData.owners=[];
    list.forEach(([node,color],i)=>{
      batch.setMatrixAt(i,node.matrixWorld);
      batch.userData.owners.push(node.userData.owner);
      if(!flat)batch.setColorAt(i,new Color(color));
    });
    batch.castShadow=batch.receiveShadow=!flat;
    instances.push(batch);
    scene.add(batch);
  }
  return ()=>{
    for (const mesh of instances) { scene.remove(mesh); mesh.dispose(); }
    for (const geometry of [plane,bead,sphere,pin,cylinder,planter,rim])geometry.dispose();
    shade.map.dispose();shade.dispose();clay.dispose();
  };
}
