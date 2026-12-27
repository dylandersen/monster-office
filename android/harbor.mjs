import {catalog,palette,item,seatsFor,fits} from '../office/layout.js';
import {sets} from '../office/headquarters-data.js';
import {matrix,assembly} from './kit.mjs';

const pi=Math.PI, half=pi/2, tau=pi*2;
const pine=0x194946, jade=0x316f60, teal=0x216472, navy=0x263e57, ink=0x213234,
  ochre=0xe8a347, gold=0xffcb58, honey=0xffe69b, rose=0xe38681, clay=0xcf5a48, brick=0x943f3b,
  wood=0x80513c, oak=0xc98b55, cream=0xffedc7, ivory=0xfff7dc, sage=0x8abd95,
  sea=0x5fc9b7, foam=0x99e6d3, blue=0x408fa9, lilac=0x8f79b9;

function presets(){
  return [
    ['Mail hall',[
      ['sorter',-1.4,-7.2],['pigeonholes',-17,-13],['pigeonholes',-10,-13],['pigeonholes',13,-13],
      ['pushcart',7.9,-5],['pushcart',-10,-6],['pushcart',20.7,-6,2],
      ['desk',-16,-5,1,'oak'],['desk',-10,1,0,'pine'],['desk',-4.1,1,0,'oak'],['desk',1,1,0,'pine'],
      ['desk',6.1,1,0,'oak'],['desk',13.6,-5,7,'pine'],['desk',15.7,1.9,0,'clay'],
      ['grove',-17.4,6.4],['board',-10,7.2,1],['rug',-.4,9.2,0,'petrol'],
      ['meeting',-.4,9.2,0,'walnut'],['ottoman',6.7,9,0,'clay'],['lamp',10.1,8],
      ['sofa',15,8,0,'clay'],['rug',15,10,0,'ochre'],['table',15,11.2,0,'oak'],
      ['planter',-16.5,.4,0,'sage'],['plant',-21,-10.6],['plant',9.8,-10.6],['lamp',17.6,-10],
      ['lamp',-19.8,-2],['plant',20,3],['plant',-12,12],['shelf',-6.5,12.6,0,'pine'],
      ['sofa',26.6,-2,0,'pine'],['rug',26.6,.4,0,'clay'],['table',26.6,1.4],
      ['cart',25.3,-6.6],['cart',29.4,-6.6,0,'oak'],['console',26.5,6.6],
      ['ottoman',29.7,10.7,0,'ochre'],['plant',31.3,3.9],['pushcart',23.6,11.8],
    ],['sprocket','thimble','dot','mallow','chestnut','truffle','bark']],
    ['Tide lab',[
      ['nautilus',-4.8,-6.6],['gardenreef',-16,-10],['gardenreef',5,-10],['gardenreef',14,-11],['gardenreef',26,-5],
      ['desk',-14,-3,1,'ivory'],['desk',-9,1.1,1,'petrol'],['desk',-2.6,1.2,0,'ivory'],
      ['desk',4.5,-3.5,7,'pine'],['sofa',11,-2,0,'petrol'],['sofa',18,-2,0,'sage'],
      ['rug',11,.1,0,'lilac'],['table',11,1.4],['table',18,1.4],
      ['divingbell',-20,-5.91],['divingbell',-.05,-11.97],['divingbell',8.01,6.6],
      ['meeting',-13,8.1,0,'petrol'],['rug',-13,8.1,0,'pine'],['board',-18,6.1,2],
      ['gardenreef',-3.7,9],['gardenreef',15,7],['plant',-20,1.6],['plant',3.13,6.1],
      ['lamp',-7.8,11],['lamp',8,-5],['lamp',21,3.6],['sail',25,4],
      ['console',30,1.3,2],['sofa',25,9.3,0,'lilac'],['table',25,12.3],['plant',29.7,10.2],
      ['rug',25,10],['shelf',4.5,12.2,0,'pine'],['plant',20,-10.5],['ottoman',1.21,11.6,0,'rose'],
      ['ottoman',14,12.1,0,'ochre'],['ottoman',17.1,12,0,'lilac'],
    ],['scallop','kelp','inky','puddle','fizz',null,'drift','bram']],
    ['North Light',[
      ['lanternhouse',-2,-6],['signal',-14,-11.8],['signal',13.6,-11.9],['signal',27,-6.89],
      ['sofa',-12.91,-3,0,'pine'],['sofa',-3.4,4,0,'clay'],['sofa',9.14,-2.36,0,'petrol'],
      ['desk',15.6,-5.9,7,'ivory'],['desk',16.2,1.1,0,'walnut'],['desk',23.71,-1.4,0,'ivory'],
      ['sail',-13,1.1],['sail',9.1,1.7],['sail',26.51,3.6],
      ['rug',-12.7,-1.5,0,'ochre'],['rug',-3.4,5.2,0,'rose'],['table',-3.4,7.1],
      ['meeting',5,10,0,'ivory'],['rug',5,10,0,'lagoon'],
      ['plumtree',-17.8,8.6],['plumtree',25.1,10.9],
      ['console',-18,-7],['plant',-20.1,-12.58],['plant',5.94,-10.9],['plant',19.4,-11.4],
      ['plant',-8.51,5.8],['plant',31.13,5.3],['plant',-20.82,-.8],['plant',14.28,11.1],
      ['lamp',-8,2.1],['lamp',7,5.3],['lamp',12.55,-7.48],['lamp',22,4.01],
      ['cart',-9,12.4,0,'pine'],['cart',-4.6,12.37,0,'walnut'],['shelf',11.76,12.94,0,'oak'],
      ['ottoman',11.61,9.9,0,'lilac'],['ottoman',17.8,7.04,0,'clay'],['ottoman',20.64,11.92,0,'ochre'],
    ],['sol','beacon','nova','eclipse','breeze',null,'bramble']]
  ];
}

export function harborLayouts(kit){
  for(const [type,m] of Object.entries(kit.models))if(m.spec)catalog[type]=m.spec;
  return presets().map(([name,parts,cast],i)=>{
    const items=parts.map(([type,x,z,turn,finish],j)=>item(type,x,z,turn,finish,j+1));
    for(const obj of items){
      if(!fits(obj,items)){
        const clash=items.filter(o=>o!==obj && !fits(obj,[o]));
        throw Error('Invalid layout '+name+' '+obj.type+' '+obj.id+' / '+clash.map(o=>o.type+o.id).join(','));
      }
    }
    const people=seatsFor(items).map((_,j)=>cast[j]?{id:cast[j],state:['listening','thinking','idle','working','reading','celebrating'][j%6]}:null);
    return {name,items,people};
  });
}

// Static architecture for Lantern House. Each rail, terrazzo square and
// miniature shop window can share a draw with the same profile elsewhere.
function waterfront(out,kit,shadow,i){
  const room=assembly(out,'floor'+(5+i)+'.batch');
  const put=(shape,c,...args)=>room.add(kit.index(shape),c,matrix(...args));
  const slab=(...a)=>put('brick',...a), bead=(...a)=>put('bead',...a), pill=(...a)=>put('plush',...a);
  const bar=(...a)=>put('rivet',...a), disk=(...a)=>put('rod',...a);
  const mount=(model,x,y,z,s=1,angle=0)=>{
    const t=matrix(x,y,z,s,s,s,0,angle);
    for(const [shape,c,...args]of kit.models[model].parts)room.add(kit.index(shape),c,t.clone().multiply(matrix(...args)));
  };
  const shade=(x,y,z,w,d)=>room.add(shadow,0xffffff,matrix(x,y,z,w,d,1,-half),false,true);
  function rod(c,x,y,z,X,Y,Z,d=.11){
    const span=Math.hypot(X-x,Y-y,Z-z);
    const tilt=-Math.asin((X-x)/span);
    const pitch=Math.atan2(Z-z,Y-y);
    bar(c,(x+X)/2,(y+Y)/2,(z+Z)/2,d,span+.035,d,pitch,0,tilt);
  }
  // Elevator cut-out and two open flights. The walkable apron faces the quay.
  for(const id of i===2?['lift']:['lift','stairs']){
    for(const [shape,c,x,y,z,w,h,d,rx,ry,rz]of sets[id]){
      const profile=({drum:'rod',box:'brick',ball:'bead'})[shape];
      room.add(kit.index(profile),c,matrix(x-26.4,y,z+(id==='lift'?10:.2),w,h,d,rx,ry,rz),id==='stairs');
    }
  }
  const trim=[pine,navy,teal][i],rail=[ochre,sea,clay][i];
  const planks=[0xe1bb8d,0xeecc99,0xd6ae81,0xe3c193,0xe2b687];
  for(const [x,z,w,d]of [[0,0,47.4,32],[28.69,3.4,10.11,25.2],[-26.43,13.99,5.72,4.02],[-26.42,6.82,5.7,1.49]]){
    shade(x,-.946,z,w*1.49,d*1.52);
    slab(trim,x,-.591,z,w,.611,d);
    slab(gold,x,-.306,z,w+.066,.074,d+.053);
    slab(wood,x,-.19,z,w+.096,.159,d+.078);
    slab(i===1?teal:wood,x,-.067,z,w,.116,d);
    if(x!==0){
      const n=Math.ceil(d/1.18);
      for(let r=0;r<n;r++)slab(planks[r%5],x,-.053,z+(r+.5-n/2)*d/n,w,.106,d/n-.011);
    }
  }
  if(i!==2){
    const tiles=i===0?[0xf3dab6,0xf0d8b8,0xf0d2ab,0xeccaa7]:[0xb5dacd,0xb7d5cb,0xadd2cd,0xbcdbcb];
    for(let a=0;a<24;a++)for(let b=0;b<16;b++){
      const x=(a-11.5)*1.975,z=(b-7.5)*2;
      const edge=a===0 || a===23 || b===0 || b===15;
      const k=(a*73+b*17)%4;
      slab(edge?(i===0?0xc88a67:0x648f99):tiles[k],x,-.057,z,1.968,.114,1.996);
      if(edge || a%4===2&&b%4===1)slab(edge?cream:i===0?0xcb9165:0x689e9d,x,.001,z,.366,.003,.366,0,pi*.25);
    }
    for(const s of [-1,1]){
      for(const z of [13.91,13.73])slab(trim,0,.002,z*s,43.41,.004,.051);
      for(const x of [21.49,21.68])slab(trim,s*x,.002,0,.052,.004,27.74);
    }
  }else{
    for(let a=0;a<32;a++){
      const split=(a*17)%25-12;
      for(const [left,right]of [[-23.67,split],[split,23.67]]){
        slab(planks[(a+(right===split?1:3))%5],(left+right)*.5,-.065,a-15.5,right-left-.031,.13,.983);
        for(const x of [left+.265,right-.265])bar(wood,x,-.012,a-15.5,.09,.028);
      }
    }
    // Compass rose inlaid in the viewing deck.
    for(const r of [10.87,9.46,4.08])put('hoop',pine,-11.2,.002,7.6,r,.092,r);
    for(let k=0;k<16;k++){
      const a=tau*k/16;
      const r=k%2===0?3.2:3.85;
      slab(k%4===0?clay:ivory,-11.2+r*Math.sin(a),.004,7.6+r*Math.cos(a),k%2?.22:.52,.009,k%2?1.49:2.81,0,a);
    }
  }
  // Harbor-side parapet with enamel post caps.
  function railRun(x,z,X,Z,n,pier=true){
    for(let j=0;j<=n;j++){
      const a=x+(X-x)*j/n,b=z+(Z-z)*j/n;
      const big=j%3===0 || j===n;
      bar(big?trim:wood,a,.88,b,big?.317:.138,1.77);
      if(big){
        bar(rail,a,1.824,b,.451,.232);
        bead(honey,a,2.039,b,.409);
        bar(trim,a,.267,b,.484,.5);
      }
    }
    for(const y of [.63,1.25,1.71])rod(y<1?trim:pier?oak:cream,x,y,z,X,y,Z,y<1?.136:.21);
  }
  railRun(33.34,-8.81,33.34,15.63,12);
  railRun(-23.45,4.56,-23.45,-15.21,10);
  if(i===0){
    // Brass-and-wood train hall. Four great headlight windows each look
    // out over an entire little street of stepped rooflines.
    slab(0xcb7754,0,4.733,-15.735,47.53,9.52,.591);
    for(const [y,c,w,h]of [[.46,pine,47.4,.91],[1.73,jade,47.4,1.71],[2.51,wood,47.47,.221],[9.12,cream,47.61,.25],[9.49,pine,47.76,.49],[9.766,gold,47.79,.127]]){
      slab(c,0,y,-15.392,w,h,.513);
    }
    for(let j=-2;j<=2;j++){
      const x=j*9.22;
      for(const [c,w,y,z]of [[cream,8.66,4.83,-15.45],[pine,8.25,4.73,-15.24],[0x99cbca,7.98,4.66,-15.121]]){
        disk(c,x,y,z,w,.213,w,half);
        slab(c,x,3.522,z,w,2.331,.221);
      }
      for(let k=-6;k<=6;k++){
        const h=1.16+.813*Math.sin(k*7.34+x)+.393*(k%2);
        const u=x+.61*k;
        slab(k%2?0x437279:0x749290,u,2.51+h*.5,-14.98,.648,h,.144);
        if(h>1)for(const t of [0,.53]){
          slab(k%3===1?honey:foam,u,2.927+t,-14.895,.22,.22,.049);
        }
      }
      for(let q=1;q<8;q++)rod(pine,x,4.69,-14.82,x+3.997*Math.cos(q*pi/8),4.69+3.997*Math.sin(q*pi/8),-14.82,.122);
      for(const a of [-2,0,2])slab(pine,x+a,3.32,-14.82,.15,2.675,.167);
      slab(wood,x,2.467,-14.81,8.41,.292,.661);
      slab(pine,x,4.652,-14.74,8.14,.21,.17);
      disk(gold,x,4.69,-14.61,.642,.169,.642,half);
    }
    for(let j=-2.5;j<=2.5;j++){
      const x=j*9.22;
      bar(pine,x,4.64,-14.883,.763,9.29);
      for(const y of [.834,2.47,7.894,8.842]){
        bar(gold,x,y,-14.883,1.005,.248);
        bar(jade,x,y+.217,-14.883,1.217,.221);
      }
      for(const s of [-1,1])if(Math.abs(x+s*2)<23)rod(pine,x,7.72,-14.87,x+s*1.72,9.237,-14.87,.361);
    }
    mount('depotclock',-.06,7.47,-14.036,1.046);
    mount('departure',13.841,6.881,-14.406,1.015);
    mount('stationname',-13.835,6.639,-14.257,.892);
    // Arrival side. A glazed bakery kiosk with candy-striped valance.
    slab(pine,28.538,2.562,-9.252,10.49,5.17,.529);
    for(let j=-4;j<=4;j++){
      const x=28.515+j*1.129;
      slab(j%2?0x50908a:0x74aaa0,x,3.1,-8.966,1.01,3.719,.099);
      slab(j%2?clay:cream,x,5.117,-8.496,1.115,.312,1.665,.25);
      pill(j%2?clay:cream,x,4.861,-7.749,1.115,.529,.194);
      bead(honey,x,4.662,-7.673,.128);
    }
    for(const y of [1.278,4.89])slab(oak,28.487,y,-8.816,10.645,.243,.918);
  }else if(i===1){
    // Underwater observation gallery. Colored depth layers, fields of
    // hand-laid kelp and cut-paper shoals behind the movable reef tanks.
    slab(navy,0,5.104,-15.721,47.553,10.21,.628);
    const water=[0x204662,0x22536c,0x1e6379,0x27788a,0x318d99,0x3f9da4,0x59ada8,0x71bfb2,0xa0d9c3];
    for(let j=0;j<water.length;j++)slab(water[j],0,1.419+j*.914,-15.372,46.378,.932,.195);
    for(let j=-14;j<=14;j++){
      const x=j*1.55;
      const h=1.541+Math.sin(j*7)*.64+.8*Math.cos(j);
      bead(j%2?teal:0x296276,x,.42+h*.4,-15.093,3.62,h*1.36,.646);
      for(let k=0;k<3;k++){
        const l=.929+2.714*(.5+.5*Math.cos(j*5+k));
        bead([0x277968,0x2b877d,0x479e89][k],x+.265*(k-1),1.221+l*.39,-14.841,.437,l,.216,0,0,(k-1)*.32);
      }
      if(j%3){
        const u=x+Math.cos(j)*1.3,y=4.46+Math.sin(j*.457)*1.42;
        for(let a=0;a<3;a++){
          const aX=u+(a-1)*.74,aY=y+.624*Math.sin(2.97+j+a*1.9),c=j%2?foam:0x28577a;
          bead(c,aX,aY,-15.119,.914,.334,.208,0,0,.18);
          for(const k of [-1,1])bead(c,aX-.452,aY+k*.066-.077,-15.118,.315,.109,.104,0,0,-k*.6);
        }
      }
    }
    for(const [y,c,h]of [[.602,teal,1.204],[1.254,gold,.218],[1.54,navy,.342],[9.222,teal,.469],[9.55,cream,.18],[9.938,navy,.636]]){
      slab(c,0,y,-14.987,47.553,h,.959);
    }
    for(let j=-3;j<=3;j++){
      const x=j*7.66;
      bar(navy,x,5.046,-14.883,.633,9.977);
      for(const y of [1.941,8.697])bar(gold,x,y,-14.883,.888,.28);
      for(let k=-1;k<=1;k++)slab(cream,x+.119*k,5.261,-14.582,.044,5.991,.067);
    }
    slab(teal,28.476,3.21,-9.207,10.821,6.43,.676);
    slab(cream,28.493,6.48,-9.19,10.88,.274,.989);
    for(const x of [26.09,30.847])mount('porthole',x,3.05,-8.848,1.098);
    mount('tidesign',28.511,5.858,-8.424,1.017);
    for(const x of [-15.32,0,15.32])for(const s of [-1,1]){
      rod(ochre,x,9.34,-15.028,x+1.887*s,8.641,-13.745,.154);
      put('shade',clay,x+1.887*s,8.402,-13.745,.91,.636,.91);
      bead(honey,x+1.887*s,8.087,-13.745,.528,.32,.529);
    }
  }else{
    // Sun deck. Two lengths of festoon lights sag naturally between
    // turned bollards, above a line of enamel signal flags.
    railRun(-23.43,-15.37,23.21,-15.37,24,false);
    railRun(23.21,-15.37,23.21,-8.91,4,false);
    railRun(23.21,-8.91,33.34,-8.91,6,false);
    const rope=(a,b,z,peak,n)=>{
      const y=t=>peak-1.65*4*t*(1-t);
      for(let j=0;j<n;j++){
        const t=j/n,u=(j+1)/n,x=a+(b-a)*t;
        rod(ink,x,y(t),z,a+(b-a)*u,y(u),z,.089);
        if(j===0)continue;
        bar(ink,x,y(t)-.172,z,.163,.354);
        bead([gold,cream,rose,honey,foam][j%5],x,y(t)-.479,z,.423,.565,.423);
      }
    };
    for(const x of [-22.92,-7.5,7.5,22.92,33.1]){
      const y=x>28?6.532:8.414,z=x>28?-8.737:-15.27;
      bar(wood,x,y/2,z,.366,y);
      for(const h of [.377,y-.632,y])bar(pine,x,h,z,.447,.531);
      bead(gold,x,y+.399,z,.535);
      if(x===22.92){
        bar(wood,x,3.21,-8.737,.366,6.562);
        bead(gold,x,6.67,-8.737,.535);
      }
    }
    rope(-22.92,-7.5,-15.27,8.414,12);
    rope(-7.5,7.5,-15.27,8.414,12);
    rope(7.5,22.92,-15.27,8.414,12);
    rope(22.92,33.1,-8.737,6.532,9);
    for(const x of [-23.11,33.15]){
      for(const z of [1,10]){
        const c=x<0?clay:teal;
        bar(pine,x,1.465,z,.36,2.966);
        put('wheel',c,x,2.437,z,1.787,1.47,1.787,half);
        for(const q of [-1,1]){
          slab(ivory,x+.678*q,2.437,z,.41,.31,.448);
          slab(ivory,x,2.437+.678*q,z,.31,.41,.448);
        }
      }
    }
  }
  room.write();
}

export function bakeHarbor(out,kit,shadow,events){
  return harborLayouts(kit).map(({name,items,people},j)=>{
    waterfront(out,kit,shadow,j);
    const seats=seatsFor(items).map((s,i)=>({...s,...people[i]}));
    return {name,events:events[j],items:items.map(o=>({...o,w:catalog[o.type][1],d:catalog[o.type][2]})),seats};
  });
}
