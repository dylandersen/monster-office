// The buildings sit on opposing banks of a working harbor. Their service
// floors extend to the street. Below a cutaway room the facade stays closed.
import {matrix,assembly} from './kit.mjs';
const {PI,sin,cos}=Math;
const pine=0x174849,jade=0x347463,cream=0xffeec6,ivory=0xfff4d6,brass=0xe7ae50,coral=0xd75641,red=0xbc513f,
  green=0x4e915e,olive=0x739f55,lime=0x95ba62,leaf=0x41815e,fern=0x80b970,
  asphalt=0x537078,ink=0x273e41,glass=0x6da8a4,teal=0x286673,blue=0x497588,
  mortar=0x97634d,sand=0xe2b88b,granite=0x606675,wood=0x88563e,oak=0xc88a5d,sky=0x9cd5cd;
const tiles=[0xbf684d,0xc57452,0xcc7357,0xbb6146,0xc97055];
const stone=[0x598285,0x61908c,0x5e8689,0x538085,0x65908f];
const bush=[leaf,green,olive,lime,fern];
const board=[0xc78f5b,0xd99c62,0xd3955f,0xe1ae73,0xd1a572];
const cobble=[0xb2a294,0xa99887,0xa39687,0xaf9f8e,0xc9b294];

export function bakeShore(out,kit,shadow){
  for(const port of [false,true]){
    const set=port?1:0;
    let room;
    const start=n=>{room=assembly(out,'floor'+(n+set)+'.batch')};
    const draw=(shape,c,...args)=>room.add(kit.index(shape),c,matrix(...args));
    const slab=(...args)=>draw('brick',...args),soft=(...args)=>draw('plush',...args);
    const round=(...a)=>draw('bead',...a),bar=(...a)=>draw('rivet',...a);
    const trim=(...a)=>draw('batten',...a),pin=(...a)=>draw('pier-pin',...a);
    function link(color, a, b, diameter){
      const [x,y,z]=a,[u,v,w]=b, length=Math.hypot(u-x,v-y,w-z);
      pin(color,(x+u)*.5,(y+v)*.5,(z+w)*.5,diameter,length+.019,diameter,
        Math.atan2(w-z,v-y),0,Math.asin((x-u)/length));
    }
    const spot=(x,y,z,w,d)=>room.add(shadow,0xffffff,matrix(x,y,z,w,d,1,-PI/2),false,true);
    function mount(id,x,y,z,s=1,yaw=0){
      const place=matrix(x,y,z,s,s,s,0,yaw);
      for(const [shape,c,...args] of kit.models[id].parts)room.add(kit.index(shape),c,place.clone().multiply(matrix(...args)));
    }
    const bank=port?stone:tiles;
    const enamel=port?teal:pine;
    const left=port?-36.5:-91,right=port?91:45.5;
    const mid=(left+right)/2;
    const outward=port?1:-1,outer=outward*91,stop=outward*88.5;
    const base=-6.84;
    const pavement=base+.214;
    const wall=port?-29:-23.97, end=port?33.74:38.13;
    const w=end-wall,m=(wall+end)*.5;
    const center=port?2.641:6.91;
    const tooth=port?ivory:sand;

    // Each bay is built outward from its mounting plane. The back of the
    // frame keys into masonry, while the glass, sill and louvers stay clear
    // of the string courses. Turn the same assembly onto the return walls.
    start(8);
    const face=16.222;
    const window=port?'portBay':'studioBay';
    slab(port?0x3e7178:mortar,m,-3.877,4.34,w,6.074,23.44);
    slab(port?0x395f69:mortar,0,-3.86,-9.83,47.7,6.031,13.73);
    for(let row=0;row<6;row++){
      const n=22+row%2;
      for(let j=0;j<n;j++)
        draw('batten',bank[(j+row*2)%5],wall+(j+.5)*w/n,-1.467-row*.982,16.012,w/n-.018,.949,.42);
    }
    const bands=[[-1.055,.426,1.01,enamel],[-1.358,.185,.937,brass],
      [-5.919,.219,.714,tooth],[-6.376,.713,.728,ink]];
    for(const [y,h,d,c] of bands)slab(c,m,y,16.086,w+.535,h,d);
    for(const s of [-1,1]){
      const edge=s>0?end:wall;
      slab(enamel,edge-s*.29,-3.684,16.16,.711,5.603,1.044);
      slab(bank[1],edge,-3.82,4.34,.311,5.937,23.374);
      for(const [y,h,d,c] of bands)slab(c,edge,y,4.398,d*.79,h,23.492);
      for(let i=0;i<4;i++)mount(window,edge+s*.157,-3.604,12.697-i*5.597,.905,s*PI/2);
      for(let n=2;n<=4;n++)mount(window,center+s*n*6.472,-3.637,face);
      // Warm lobbies, divided folding doors and two enamel wall lamps.
      slab(enamel,center+s*3.788,-4.154,16.463,7.57,5.141,.518);
      for(let j=0;j<3;j++){
        const x=center+s*(1.293+2.466*j);
        slab(port?0x72bab7:0x678f96,x,-4.55,16.783,2.171,2.824,.157);
        trim(sky,x,-3.638,16.879,2.033,.609,.083);
        trim(ink,x,-5.606,16.924,2.302,.158,.126);
        trim(cream,x-.673,-3.646,16.928,.138,.44,.073,0,0,-.36);
      }
      bar(brass,center+s*.395,-4.778,17.012,.157,1.16);
      slab(tooth,center+s*7.63,-3.94,16.46,.838,5.527,1.232);
      slab(ink,center+s*7.63,-6.024,16.615,1.072,1.018,1.441);
      mount('sconce',center+s*7.63,-3.944,17.043,.906);
    }
    mount(port?'portname':'headsign',center,-2.046,17.081,1.044);
    for(let j=0;j<4;j++){
      const height=.174*(4-j);
      slab(cream,center,pavement+height/2,17.226+j*.703,14.646+j*.7,height,.73);
    }
    room.write();

    // Lower floors are closed when viewing an upper room. The studio has
    // factory fanlights. On the club side a gallery of Juliet balconies
    // sits between striped sunshades. Both terminate below the next slab.
    start(10);
    const stucco=port?0x5c9b96:0xb85e46;
    slab(stucco,m,5.926,3.249,w-.56,12.822,24.91);
    slab(stucco,0,5.92,-10.792,47.312,12.701,4.16);
    slab(stucco,0,5.91,-13.62,47.69,12.72,4.613);
    for(const y of [.199,11.831]){
      slab(enamel,m,y,15.692,w+.291,.807,1.229);
      slab(tooth,m,y+.394,15.802,w+.257,.192,1.417);
    }
    const glassPanel=port?0x76b9b9:0x80a6ad;
    const balcony=(x)=>{
      slab(cream,x,2.039,16.945,5.568,.38,2.332);
      slab(enamel,x,2.276,17.903,5.344,.26,.241);
      for(let u=-3;u<=3;u++)bar(enamel,x+u*.829,2.987,17.919,.126,1.432);
      for(const s of [-1,1]){
        slab(enamel,x+s*2.49,3.698,17.157,.163,.189,1.729);
        round(brass,x+2.49*s,3.789,17.924,.297);
      }
      slab(brass,x,3.712,17.919,5.263,.169,.189);
    };
    for(let j=-4;j<=4;j++){
      const x=m+6.581*j;
      const pane=j%3===0?glassPanel:port?0x66a9ab:0x72959c;
      for(const [color,z,bw,bh,bd] of [[tooth,15.818,5.683,8.834,.661],
        [enamel,16.122,5.292,8.368,.432],[pane,16.352,4.853,7.916,.252]])
        draw('fanlight',color,x,6.344,z,bw,bh,bd);
      const cross=7.747;
      slab(enamel,x,cross,16.502,5.099,.239,.166);
      slab(enamel,x,5.053,16.511,.223,5.458,.154);
      slab(tooth,x,2.192,16.398,5.903,.298,.959);
      if(port){
        for(const s of [-1,1]){
          slab(0xa2d6c8,x+s*1.221,6.746,16.49,1.944,1.439,.074);
          slab(enamel,x+s*.276,4.594,16.541,.135,.698,.122);
        }
        if(j%2===0)balcony(x);
        else for(let k=-3;k<=3;k++){
          const c=k%2===0?ivory:coral;
          slab(c,x+k*.772,7.61,17.052,.779,.219,1.801,.315);
          soft(c,x+k*.772,7.156,17.89,.776,.542,.214);
        }
      }else{
        slab(enamel,x,4.974,16.504,5.117,.231,.174);
        for(const s of [-1,1]){
          slab(sky,x+s*1.221,6.88,16.486,1.944,1.168,.07);
          slab(brass,x+s*.781,8.739,16.49,.149,2.536,.133,0,0,-s*.663);
        }
        slab(brass,x,9.05,16.49,.147,2.583,.142);
        if(Math.abs(j)%3===1){
          slab(wood,x,2.565,16.844,5.065,.685,.88);
          for(let k=-2;k<=2;k++)round(bush[k+2],x+.951*k,3.088,16.857,1.324,1.064+.364*cos(k*2.7),.959);
        }
      }
    }
    for(const s of [-1,1]){
      const x=s>0?end-.271:wall+.271;
      slab(enamel,x,5.908,15.738,.741,12.781,1.134);
      // A thin outer skin gives even the end bays a flat backing on the
      // building's rounded corners. Sills are set above the bottom trim.
      slab(stucco,x,6.128,3.247,.181,11.938,24.837);
      for(const z of [-5.916,.088,6.092,12.096]){
        soft(tooth,x+s*.146,6.283,z,.422,8.38,4.762);
        soft(enamel,x+s*.33,6.283,z,.373,8.012,4.445);
        soft(glassPanel,x+s*.533,6.283,z,.267,7.636,4.043);
        slab(enamel,x+s*.671,6.24,z,.157,7.746,.232);
        for(const y of [4.962,7.705])slab(enamel,x+s*.676,y,z,.164,.227,4.165);
        slab(tooth,x+s*.419,2.195,z,1.051,.298,5.015);
      }
      for(const y of [.199,11.831]){
        slab(enamel,x,y,3.256,1.186,.807,24.716);
        slab(tooth,x,y+.394,3.241,1.237,.192,24.799);
      }
    }
    room.write();

    start(12);
    // Only the structure remains when the model is opened to all floors.
    for(const [x,z]of [[-23.431,-15.322],[23.293,-15.31],[33.291,-8.77],[-23.363,15.563],[33.343,15.594]]){
      slab(enamel,x,6.195,z,.52,12.581,.521);
      for(const y of [.37,11.592]){
        slab(enamel,x,y,z,.839,1.01,.791);
        slab(brass,x,y+.46,z,.901,.214,.921);
      }
      const s=x>0?-1:1;
      slab(enamel,x+s*.799,11.643,z,2.43,.37,.332,0,0,s*.811);
    }
    slab(enamel,.15,12.327,-15.276,47.427,.721,.698);
    room.write();

    start(14);
    const water=-12.8;
    // Two islands with a navigable channel between them. The long base
    // bevels need short infill at the ends to support the corner lots.
    const support=(x,z,w,d,soil=true)=>{
      slab(granite,x,(water+base-1.2)*.5,z,w,base-water+.75,d);
      slab(0xa08c78,x,base-1.21,z,w+.41,1.503,d+.273);
      slab(sand,x,base-.432,z,w+.399,.471,d+.356);
      slab(soil?0x92b760:0xd9bd94,x,base-.162,z,w+.447,.386,d+.447);
    };
    support(mid,-11,right-left,101.717);
    // Short return walls close the seam behind the last road bollards.
    for(const x of [left,right]){
      slab(0x968578,x,base-3.217,38.537,1.568,5.977,3.742);
      soft(0xbca895,x,base-3.224,39.847,1.907,5.414,1.625);
      slab(sand,x,base-.411,37.817,1.353,.519,4.238);
    }
    slab(0xb99e81,outer-outward*.518,base-.633,28.73,2.589,1.092,22.979);
    slab(0xe9d2a9,outer-outward*.687,base-.104,27.883,2.869,.358,24.014);
    for(const side of [-1,1]){
      const x=side<0?left:right;
      for(let j=0;j<29;j++){
        const z=-55+j*3.21;
        const c=cobble[(j*7)%5];
        slab(c,x,base-3.177,z,1.7,5.21,3.217);
        if(j%4===0)round(granite,x+side,water+.235,z+1.531,4.722,2.741,4.561);
      }
    }
    // A single cap meets the paving at the curved edge of the quay blocks.
    trim(0xdfbd98,mid,base-.279,39.828,right-left+.551,.789,.977);
    const count=37;
    for(let j=0;j<count;j++){
      const x=left+(j+.5)*(right-left)/count;
      soft(cobble[(j*7)%5],x,base-3.124,39.853,(right-left)/count+.025,5.379,1.377);
      if(j%3){
        const r=1.631+.566*cos(j*3.612+set);
        round(j%2?0x626d7d:0x89a092,x,water+.137,40.584,2.313*r,1.417*r,2.462*r);
      }
      if(j%5===1 && Math.abs(x-(m-12.42))>5 && Math.abs(x-outer)>3.42){
        bar(wood,x,base-2.21,40.942,1.42,7.676);
        bar(sand,x,base+1.581,40.942,1.441,.33);
      }
    }
    // The far shore uses the same profiles as the foreground. Cluster the
    // crowns in small groves, leaving windows onto the lane and the channel.
    const grass=base+.031;
    const far=['farpine','faroak','farpoplar'];
    function plant(id,x,z,scale=1,angle=0,ground=grass){
      mount(id,x,ground,z,scale,angle);
      spot(x+.281*scale,ground+.033,z+.146*scale,6.074*scale,4.893*scale);
    }
    function grove(x,z,i){
      const size=.934+.238*cos(i*1.99);
      plant(far[i%3],x,z,1.218*size,.714*i);
      plant(far[(i+1)%3],x+3.792,z+1.757,.843*size,2.243*i);
      if(i%2)plant(far[(i+2)%3],x-2.793,z+2.896,.777*size,i);
      round(bush[(i+2)%5],x+.837,grass-.225,z-2.352,10.913,3.412*size,6.841);
      round(bush[i%5],x-3.373,grass-.158,z-.256,5.474,2.638,4.77);
    }
    const copses=port?[-34,-19,-6,9,22,35,49,58,77,85]:[-86,-76,-56,-38,-26,-11,2,15,28,39];
    copses.forEach((x,i)=>grove(x,-29.582+3.19*sin(1.897*i+set),i+set));
    const hills=[0x65987b,0x508b77,0x599a7f,0x76a673];
    for(let i=0;i<14;i++){
      const x=left+4+i*(right-left-8)/13;
      const z=-59.98+1.117*sin(i*1.24+set);
      const h=18.41+6.29*cos(.973*i+set)+3.781*sin(2.763*i);
      round(hills[(i+set)%4],x,base-1.402,z,19.73+3.28*sin(i*2.72),h,12.198);
      if(i%2!==0)plant(far[(i+set+1)%3],x,z+6.52,1.051+.155*sin(i*1.6),i);
    }
    const pathZ=-39.774;
    trim(sand,mid,grass+.03,pathZ,right-left-3.211,.116,3.241);
    const doorstep=(x,z,width)=>{
      const end=pathZ-1.457;
      trim(0xeac99a,x,grass+.032,(z+end)*.5,width,.069,end-z);
      trim(cream,x,grass+.101,z+.227,width+.267,.215,.928);
    };
    const disk=(c,x,y,z,w,d)=>pin(c,x,y,z,w,d,w,PI/2);
    // Plaster, roof and shutters follow the palette of each neighborhood.
    // X, street setback, width, eaves, roof type (gable, side, terrace).
    const cottages=port?[
      [-29,-47.66,7.32,5.88,0],[-18.31,-48.98,8.44,4.02,1],[-7,-47.64,7.06,6.51,2],
      [5.1,-48.34,8.93,4.58,0],[16.3,-46.92,6.62,5.97,1],[26.5,-47.12,7.39,4.24,0],
      [39.7,-48.57,7.43,6.89,2],[50.7,-46.81,8.51,4.16,1],[83.1,-47.91,7.27,5.19,0]
    ]:[
      [-83.3,-46.94,7.23,4.53,0],[-48.4,-48.89,8.79,4.27,1],[-36,-47.82,7.74,6.52,0],
      [-25.8,-46.9,6.74,5.99,2],[-14.5,-47.55,8.19,4.06,0],[-3.5,-48.21,7.18,6.09,1],
      [9.3,-46.8,7.47,5.06,0],[20.1,-48.68,8.16,4.17,1],[34.9,-47.5,7.94,6.27,0]
    ];
    const stuccos=port?[0xffebbf,0xf1a275,0x91cdc0,0xffda95,0xfff5d6]:[0xf9d79c,0xea9768,0xffefc8,0xdba6a1,0xf5bd6f];
    const roofs=port?[0x407780,red,0x7182a4,0xc47b48]:[pine,0x9d4650,0xba5737,0x415c6d];
    cottages.forEach(([x,z,width,height,style],i)=>{
      const y=grass+height,d=5.91,front=z+d/2;
      const plaster=stuccos[(i+set)%5],roof=roofs[(i*3+set)%4],paint=i%2?enamel:roof;
      const pane=i%3===2?0xffca6e:0x7eb6bd;
      const door=x+(style===1?width*.27:0);
      spot(x+.521,grass+.023,z+.7,width*1.743,d*1.907);
      spot(x+.281,grass+.019,front,1.599*width,3.044);
      doorstep(door,front,2.054);
      trim(plaster,x,grass+height*.5,z,width,height,d);
      trim(roof,x,grass+.282,z,width+.123,.452,d+.101);
      if(style!==1){
        for(const side of [-1,1]){
          trim(paint,x+side*width*.5,grass+2.327,z+.65,.194,1.879,1.594);
          trim(pane,x+side*(width*.5+.104),grass+2.326,z+.65,.138,1.523,1.273);
        }
      }
      if(style!==2){
        const across=style===1,run=across?d:width,rise=across?1.764:2.224+.65*sin(i+set);
        const angle=Math.atan2(2*rise,run);
        draw('pediment',plaster,x,y+rise*.487,z,run,rise,across?width:d,0,across?PI/2:0);
        const half=(run+.911)*.5,beam=half/cos(angle);
        for(const s of [-1,1]){
          const off=s*half/2;
          if(across)trim(roof,x,y+rise*.443,z+off,width+.746,.494,beam+.078,s*angle);
          else trim(roof,x+off,y+rise*.443,z,beam+.078,.491,d+.821,0,0,-s*angle);
        }
        trim(paint,x,y+rise,z,across?width+.861:.411,.449,across?.411:d+.883);
        if(!across && rise>1.91){
          disk(paint,x,y+.809,front-.008,.945,.281);
          disk(pane,x,y+.809,front+.121,.649,.169);
        }
        const cx=x+(i%2?1:-1)*width*.283;
        trim(roof,cx,y+rise*.594,z-1.121,.903,rise*1.2+.573,1.061);
        trim(cream,cx,y+rise*1.194+.236,z-1.121,1.122,.293,1.271);
      }else{
        trim(roof,x,y,z,width+.456,.508,d+.389);
        trim(cream,x,y+.233,z,width+.537,.154,d+.464);
        trim(plaster,x-width*.23,y+.936,z-.734,width*.43,1.698,3.751);
        trim(roof,x-width*.23,y+1.719,z-.734,width*.472,.318,4.114);
        for(let j=-2;j<=2;j++)trim(paint,x+width*.211*j,y+.689,front-.201,.182,.831,.186);
        trim(paint,x,y+1.141,front-.201,width*.888,.189,.189);
      }
      const light=(dx,cy,w,h)=>{
        trim(paint,x+dx,grass+cy,front+.011,w,h,.281);
        trim(pane,x+dx,grass+cy+.046,front+.117,w-.259,h-.318,.159);
        trim(cream,x+dx,grass+cy-h*.5,front+.141,w+.256,.179,.41);
      };
      if(style===1){
        light(-width*.149,2.185,3.295,1.771);
        trim(enamel,x-width*.149,grass+2.172,front+.221,.156,1.614,.113);
        trim(roof,x-width*.149,grass+3.207,front+.516,3.94,.216,1.186,.224);
      }else{
        for(const s of [-1,1])light(s*width*.291,2.137,1.536,1.776);
      }
      // A small back window catches the light when the camera swings around.
      const side=i%2?1:-1;
      trim(enamel,x+width*.16*side,grass+2.344,z-d/2,1.809,1.796,.226);
      trim(pane,x+width*.16*side,grass+2.348,z-d/2-.126,1.469,1.447,.19);
      if(height>5.82){
        trim(cream,x,y-2.324,front,width+.118,.193,.327);
        for(const s of [-1,1])light(s*width*.219,height-1.298,1.277,1.433);
      }
      trim(enamel,door,grass+1.503,front+.066,1.623,2.924,.244);
      trim(i%3?roof:jade,door,grass+1.405,front+.183,1.298,2.706,.166);
      disk(brass,door+.414,grass+1.452,front+.293,.212,.136);
      if(i%2===0)plant('farpoplar',x-width*.583,front+1.528,.68,i);
    });
    // An observatory above the bookshops, and a sail mill above the bakery.
    // Keep their silhouettes clear of the line of trees and the low roofs.
    const drum=(...a)=>draw('rim24',...a);
    if(!port){
      const x=-65.8,z=-48.317,y=grass;
      const celadon=0x84b4ad,midnight=0x294763,indigo=0x495890;
      spot(x+.95,y+.019,z+.925,19.985,18.333);
      doorstep(x,z+5.446,3.854);
      drum(midnight,x,y+.481,z,11.211,1.001);
      drum(cream,x,y+3.481,z,10.321,5.436);
      drum(celadon,x,y+5.953,z,11.246,.974);
      drum(midnight,x,y+6.445,z,11.645,.526);
      draw('egg',indigo,x,y+6.412,z,10.658,10.28,10.658);
      drum(brass,x,y+6.794,z,11.402,.351);
      for(let j=-3;j<=3;j++){
        const a=j*.694;
        const panel=(c,h,r,w,t)=>draw('fanlight',c,x+r*sin(a),y+h,z+r*cos(a),w,t,j?.396:.733,0,a);
        if(!j){
          panel(midnight,2.251,5.394,2.462,4.528);
          panel(jade,2.132,5.539,1.981,4.064);
          trim(brass,x,y+1.968,z+5.931,.129,3.666,.116);
          for(const s of [-1,1])disk(brass,x+s*.274,y+1.782,z+5.942,.204,.169);
        }else{
          panel(midnight,3.562,5.092,1.716,2.671);
          panel(j%2?0xf8cc72:sky,3.566,5.247,1.269,2.204);
          trim(cream,x+5.386*sin(a),y+3.392,z+5.386*cos(a),1.417,.187,.223,0,a);
        }
      }
      // The telescope has an inset blue lens and a brass focus ring.
      const tilt=.913,azimuth=-1.109;
      const lens=(c,r,t,d)=>{
        const q=t*sin(tilt);
        drum(c,x+q*sin(azimuth),y+7.111+t*cos(tilt),z+q*cos(azimuth),r,d,r,
          Math.atan2(sin(tilt)*cos(azimuth),cos(tilt)),0,-Math.asin(sin(tilt)*sin(azimuth)));
      };
      lens(midnight,2.941,6.021,5.324);
      lens(brass,3.172,5.641,.721);
      lens(celadon,3.177,7.842,.38);
      lens(brass,3.747,8.755,1.125);
      lens(midnight,3.171,9.293,.192);
      lens(0x84cfe7,2.634,9.388,.159);
      // Stepped brass diamonds follow the curvature of the dome.
      for(const [a,latitude,size] of [[-.197,.425,.646],[.137,.668,.424],[.462,.392,1.061],[.798,.586,.507],[1.061,.336,.611]]){
        const r=5.28*cos(latitude);
        const anchor=matrix(x+r*sin(a),y+6.412+5.128*sin(latitude),z+r*cos(a),1,1,1,0,a);
        for(const [color,w,h,depth] of [[brass,.768,1.128,0],[cream,.276,.409,.148]]){
          const jewel=matrix(0,depth*sin(latitude),depth*cos(latitude),w*size,h*size,.365,-latitude,0,PI/4);
          room.add(kit.index('batten'),color,anchor.clone().multiply(jewel));
        }
      }
      plant('farpine',x-8.876,z+.857,.943,1.27);
      plant('farpoplar',x+7.939,z+2.496,1.21,.85);
      plant('faroak',x+10.713,z+.57,.758,.27);
    }else{
      const x=67.196,z=-47.652,y=grass;
      const bay=0x215b68,barn=0xb43c32;
      spot(x+.792,y+.031,z+.783,16.99,15.635);
      doorstep(x,z+4.445,3.724);
      drum(bay,x,y+.483,z,8.764,1.021);
      draw('funnel',ivory,x,y+5.656,z,8.267,10.34,8.267,PI);
      drum(teal,x,y+5.446,z,7.836,.472);
      drum(bay,x,y+10.456,z,6.377,.748);
      draw('cone',barn,x,y+12.204,z,7.143,3.565,7.143);
      round(brass,x,y+13.918,z,.783);
      draw('fanlight',bay,x,y+2.201,z+3.911,2.398,4.537,1.184);
      draw('fanlight',coral,x,y+2.063,z+4.242,1.962,4.142,.723);
      trim(brass,x,y+1.908,z+4.621,.128,3.568,.159);
      for(const s of [-1,1]){
        trim(bay,x+s*2.543,y+3.425,z+2.723,1.221,2.268,.641,-.096,s*.729);
        trim(sky,x+s*2.743,y+3.424,z+2.999,.923,1.894,.149,-.096,s*.729);
        disk(brass,x+s*.266,y+1.728,z+4.622,.242,.142);
      }
      bar(wood,x,y+9.77,z+3.537,.85,3.551,.85,PI/2);
      const vane=(a,c,r,b,w,h,t)=>{
        const dx=b*cos(a)+r*sin(a),dy=r*cos(a)-b*sin(a);
        trim(c,x+dx,y+9.77+dy,z+t,w,h,.218,0,0,-a);
      };
      for(let i=0;i<4;i++){
        const a=.548+i*PI/2;
        vane(a,bay,3.156,0,.301,6.864,4.984);
        vane(a,0xffdd99,4.271,.817,1.423,4.419,4.931);
        vane(a,barn,6.213,.798,1.446,.541,5.007);
        for(const r of [2.212,3.83,5.39])vane(a,oak,r,.761,1.598,.122,5.075);
      }
      bar(bay,x,y+9.77,z+5.076,1.597,.718,1.597,PI/2);
      bar(brass,x,y+9.77,z+5.438,1.079,.531,1.079,PI/2);
      plant('faroak',x-8.356,z+1.352,.927,-.218);
      plant('farpoplar',x+8.434,z+.754,1.231,.246);
      plant('farpoplar',x+10.973,z+2.734,.843,.726);
    }
    // Stepping stones connect the workshops to the hill lane. Keep the
    // middle distance low so the gables are visible from across the water.
    for(let j=0;j<10;j++){
      const turn=Math.max(0,(j-6)/3);
      const x=(port?67.08:-65.66)+1.168*sin(PI*j/9)+(port?3.217:-.481)*turn*turn;
      const angle=.091*cos(.348*j)+(port?.558:0)*turn;
      trim(j%3?0xefd3a2:sand,x,grass+.025,-36.691+j*2.843,2.814,.147,2.573,0,angle);
    }
    if(port){
      // A strip of flower beds behind the winter garden.
      for(let i=0;i<3;i++){
        const x=72.4+2.488*i,z=-17.815;
        spot(x+.313,grass+.021,z+.305,4.229,10.12);
        trim(wood,x,grass+.236,z,2.273,.528,7.021);
        trim(0x64513e,x,grass+.501,z,1.967,.116,6.658);
        for(let j=-2;j<=2;j++){
          const u=z+j*1.286,y=grass+.955+.092*cos(i+j*1.653);
          draw('grove-bud',i%2?olive:leaf,x,y-.244,u,1.986,1.232,1.734);
          for(const s of [-1,1]){
            const tint=[0xffac42,0xea7491,0xffeccc][i];
            draw('grove-bud',tint,x+s*.391,y+.311,u+.175*s,.729,.658,.724);
          }
        }
      }
      // A painted marker for each variety, and a watering can by the path.
      for(let i=0;i<3;i++){
        const x=72.39+i*2.488;
        trim(oak,x,grass+.805,-14.281,.131,1.675,.14);
        trim(cream,x,grass+1.734,-14.28,1.29,.853,.176);
        disk([0xffac42,0xea7491,0xffeccc][i],x,grass+1.755,-14.162,.481,.138);
      }
      const x=77.661,z=-12.715;
      spot(x+.237,grass+.016,z,3.648,2.025);
      drum(teal,x,grass+.712,z,1.538,1.461);
      drum(brass,x,grass+1.374,z,1.593,.137);
      drum(ink,x,grass+1.464,z,1.326,.076);
      link(teal,[x-.529,grass+.436,z],[x-1.798,grass+1.477,z],.337);
      pin(brass,x-1.811,grass+1.498,z,.706,.23,.706,0,0,.867);
      for(const t of [-1,1])trim(teal,x+.973,grass+.893+t*.412,z,.786,.172,.236,0,0,-t*.352);
      trim(teal,x+1.309,grass+.893,z,.193,.683,.236);
      plant('faroak',55.31,-17.388,.983,-.323);
      plant('farpoplar',58.616,-15.714,.862,.247);
    }else{
      // A quiet lily pool between the observatory and the bookshop.
      const x=-74.931,z=-17.477;
      drum(0x8bad70,x,grass+.036,z,14.398,.224,9.264,0,.278);
      drum(0x4d9992,x,grass+.096,z,12.86,.24,8.085,0,.278);
      drum(0x72bcb2,x-.164,grass+.158,z-.197,11.761,.182,7.22,0,.278);
      for(const [i,[dx,dz,r]] of [[-3.54,1.418,1.74],[-2.14,2.169,1.252],[2.33,-1.614,1.438],[3.564,-.458,1.166]].entries()){
        pin(i%2?lime:green,x+dx,grass+.262,z+dz,r,.119,r);
        if(i%2===0){
          draw('grove-blossom',i?ivory:0xffa6b5,x+dx,grass+.433,z+dz,.917,.341,.917);
          draw('grove-bud',brass,x+dx,grass+.512,z+dz,.334,.314,.334);
        }
      }
      for(let j=0;j<3;j++)trim(0xc1e4cc,x-1.318+j*1.281,grass+.258,z-.536+.623*j,1.769,.038,.151,0,.243);
      // Rushes break the oval rim of the pond without screening the lilies.
      for(const [dx,dz] of [[-5.414,.664],[4.427,1.116]]){
        for(const s of [-1,1]){
          const u=x+dx+s*.437,h=1.476+s*.271;
          pin(leaf,u,grass+h*.5,z+dz,.158,h,.158);
          pin(wood,u,grass+h+.277,z+dz,.353,.681,.353);
          draw('grove-bud',green,u+.273*s,grass+.782,z+dz,.421,1.32,.367,0,0,-s*.521);
        }
      }
      plant('farpine',-83.089,-17.158,.935,-1.126);
      plant('faroak',-53.583,-18.437,.939,.357);
    }
    // The ride passes overhead. Keep taller crowns beside the buildings,
    // leaving the front corners, entrances and sight line to the tram open.
    const garden=port?[
      ['cypress',-32.2,-12.2,1.26,.2],['cloudpine',-32.9,-3.7,.81,.39],
      ['citrus',-33.1,4.12,.87,-.82],['palm',-33.41,14.31,1.051,.126],
      ['cherry',39.49,-13.7,1.188,-.44],['cypress',37.24,-5.2,.922,-.27],
      ['palm',38.39,3.41,1.041,-1.51],['citrus',38.799,11.17,.779,.45],
    ]:[
      ['cypress',-28.42,-13.516,1.097,.25],['cherry',-30.391,-5.634,1.109,-.285],
      ['ginkgo',-26.794,2.619,.819,.622],['citrus',-31.51,8.817,.949,-.05],
      ['cloudpine',42.43,-10.11,1.01,.18],['cypress',42.36,-1.26,1.053,1.392],
      ['ginkgo',41.97,6.385,.874,-.215],['cherry',42.298,15.277,.89,.03],
    ];
    for(const placement of garden)plant(...placement);
    const flowers=port?'hydrangea':'sunbush';
    for(const [x,z,s] of port?[[-34.6,8,.88],[-32.7,9.16,1.07],[37.79,6.83,.846]]:
      [[40.84,10.12,1.087],[42.91,10.5,.896],[-28.29,6.16,1.164]]){
      mount(flowers,x,grass,z,s,.247*x);
      spot(x,grass+.023,z,3.541*s,2.843*s);
    }

    // Segmented paving leaves the door steps, wheels and painted crossings
    // at fixed heights even where the road spans the two separate batches.
    const curb=port?left+.32:right-.32;
    const paving=port?0xe9ceac:0xe4bd94;
    slab(paving,m,base+.068,17.909,w+3.58,.292,7.247);
    // End both lanes on land, preserving the exact bridge joint. The full
    // turning envelope of the bus is clear between -85 and +193 world X.
    const seam=port?left:right;
    const street=(c,y,z,height,depth,extra=0)=>{
      const inner=seam-outward*extra;
      trim(c,(inner+stop)*.5,y,z,Math.abs(stop-inner),height,depth);
    };
    slab(paving,mid,base+.016,30.52,right-left,.396,18.878);
    slab(paving,outer-outward*1.475,base-.034,30.477,3.486,.475,18.863);
    for(const z of [24.709,36.255]){
      street(port?teal:red,pavement+.009,z,.034,.382);
      for(let j=0;j<24;j++)trim(cream,left+3.92+(right-left-7.84)*j/23,pavement+.029,z,.483,.033,.483,0,PI/4);
    }
    street(asphalt,base+.198,30.496,.176,9.913,.168);
    for(const z of [25.594,35.411]){
      street(cream,base+.294,z,.171,.419,.215);
      street(cream,base+.302,z+(z<30?.48:-.48),.044,.085,.2945);
    }
    for(let j=0;j<19;j++){
      const x=left+3.04+j*(right-left-6.08)/18;
      if(Math.abs(x-center)>3.75 && Math.abs(x)<85)trim(cream,x,base+.289,30.496,3.276,.055,.116);
    }
    for(let j=-5;j<=5;j++)trim(cream,center,base+.304,30.496+j*.732,3.957,.046,.336);
    terminus();
    function terminus(){
      // Different enamel rails and reflectors mark the two ends of the line.
      const hue=port?teal:pine, cap=port?coral:brass;
      const x=stop+.343*outward;
      slab(cream,stop,pavement+.071,30.495,.48,.219,10.226);
      trim(cream,stop-outward*1.514,pavement+.095,30.496,.316,.056,9.048);
      for(let j=-2;j<=2;j++){
        const z=30.496+2.485*j;
        spot(x,pavement+.042,z,1.752,1.561);
        bar(hue,x,pavement+.758,z,.465,1.639);
        bar(cream,x,pavement+1.411,z,.471,.293);
        bar(cap,x,pavement+1.631,z,.506,.219);
        if(j<2){
          for(const y of [.568,1.143])trim(hue,x,pavement+y,z+1.2425,.196,.16,2.512);
        }
      }
      // A low roundel faces the approaching lane. Double-sided enamel
      // inlays keep the back legible from a side view of the islands.
      const post=30.496+outward*4.97;
      bar(hue,x,pavement+2.354,post,.194,2.381);
      bar(cream,x,pavement+3.329,post,1.946,.287,1.946,0,0,PI/2);
      bar(red,x,pavement+3.329,post,1.68,.375,1.68,0,0,PI/2);
      for(const side of [-1,1])trim(cream,x+side*.205,pavement+3.329,post,.081,.328,1.133);
      // Ends of the stone seawall and inset cap stones beyond the last shop.
      for(let j=0;j<8;j++){
        const z=17.507+j*2.935;
        slab(port?0xe5ccaa:0xe2ba93,outer+outward*.11,base+.159,z,.872,.509,2.899);
      }
      const corner=outer+outward*.938;
      bar(wood,corner,base-2.121,40.872,1.514,7.82);
      bar(cap,corner,base+1.223,40.872,1.594,.398);
      bar(sand,corner,base+1.664,40.872,1.558,.417);
      round(0x82948e,corner-outward*.238,water+.214,41.015,3.625,1.662,3.096);
      if(port)mount('gull',corner,base+1.872,40.872,.854,-1.37);
    }
    for(const z of [-9,2.2,14.87,36.47]){
      bar(ink,curb,base+.6,z,.612,1.827);
      bar(brass,curb,base+1.46,z,.77,.244);
    }
    if(!port){
      slab(teal,58.5,base-.613,30.496,28.021,1.237,10.41);
      slab(asphalt,58.5,base+.084,30.496,26.77,.393,9.969);
      for(const z of [25.59,35.46]){
        slab(cream,58.5,base+.247,z,27.549,.241,.543);
        slab(red,58.5,base-.358,z,27.001,.926,1.417);
        // Keep the handrails and brass caps clear of the travel envelope.
        const outerRail=z<30?25.181:35.818;
        for(let j=-6;j<=6;j++){
          const x=58.5+j*2.137;
          trim(teal,x,base+.91,outerRail,.452,2.031,.456);
          if(j%3===0)round(0xf6c55e,x,base+2.116,outerRail,.74);
          if(j<6)trim(teal,x+1.068,base+1.94,outerRail,2.322,.211,.245);
        }
        mount('span',58.5,base-3.419,z);
        for(const s of [-1,1]){
          slab(teal,58.5+10.635*s,base-3.893,z,2.468,6.18,1.722);
        }
      }
      for(let j=-2;j<=2;j++)trim(cream,58.5+j*6.356,base+.302,30.496,2.649,.051,.116);
    }
    for(const offset of port?[-29.15,-9.82,11.361,29.14]:[-29.15,10.219,29.14]){
      const x=center+offset;
      const y=pavement;
      mount(port?'quaylight':'boulevard',x,y,23.18,port?.897:.778);
      spot(x,y+.049,23.18,3.966,3.511);
    }
    const kiosk=center+(port?-18.639:18.92);
    mount(port?'gelato':'espresso',kiosk,pavement,21.133,.929,port?.112:-.099);
    spot(kiosk,pavement+.032,21.133,9.63,6.825);

    if(port){
      planter(center-25.32,20.843,pavement,.884);
      mount('parasol',center+18.65,pavement,20.213,.886);
      spot(center+18.65,pavement+.043,21.166,8.425,6.268);
      for(const s of [-1,1])mount('lounger',center+18.65+s*1.646,pavement,21.634,.921,-s*.162);
    }else{
      mount('bike',center+24.27,pavement,21.192,.903,-.35);
      spot(center+24.27,pavement+.041,21.192,6.662,2.443);
      mount('pixelbot',center-10.471,pavement,20.23,1.092,.146);
      spot(center-10.471,pavement+.031,20.22,4.719,3.779);
      spot(center-18.815,pavement+.045,19.943,7.54,3.842);
      mount('bench',center-18.815,pavement,19.943,1,.169);
      mount('sunbush',center-22.865,pavement,19.916);
      spot(center-22.865,pavement+.033,19.916,3.621,2.786);
    }
    // The studio jetty is a commuter stop. The club has a wider lookout
    // at the end of its boardwalk, with a telescope and a tied dinghy.
    const pier=m-12.42;
    const deck=pavement+.045;
    const rail=port?teal:pine;
    const cap=port?coral:brass;
    function pile(x,z,height=1.716){
      const bottom=water-.26;
      bar(wood,x,(bottom+deck+height)/2,z,.917,deck+height-bottom);
      bar(cream,x,deck+height-.481,z,.98,.521);
      bar(cap,x,deck+height-.114,z,1.01,.306);
    }
    function plank(x,z,w,i){
      slab(board[i%board.length],x,deck-.22,z,w,.44,1.165);
      for(const s of [-1,1])draw('pier-pin',wood,x+s*(w/2-.489),deck,z,.126,.044);
    }
    const step=1.177;
    for(let j=0;j<14;j++)plank(pier,40.322+j*step,port&&j>=8?12.122:7.78,j);
    for(const side of [-1,1]){
      const x=pier+3.353*side;
      trim(wood,x,deck-.559,47.958,.51,.593,16.467);
      for(let j=0;j<4;j++){
        const z=40.749+j*4.774;
        if(!port || j<3)pile(x,z);
        if(j<(port?2:3)){
          slab(rail,x,deck+1.029,z+2.387,.19,.236,4.814);
          for(const d of [-1,1])trim(oak,x,deck+.532,z+2.387+d*1.006,.128,.136,2.423,d*-.419);
        }
      }
      if(port){
        const edge=pier+5.629*side;
        for(const z of [49.751,55.071])pile(edge,z);
        slab(rail,edge,deck+1.029,52.411,.186,.236,5.379);
        slab(rail,pier+side*4.481,deck+1.029,49.996,2.356,.236,.174,0,.22*side);
        slab(wood,edge,deck-.559,52.546,.51,.593,7.136);
      }
    }
    if(port){
      mount('scope',pier+.645,deck-.012,53.912,1.062,.359);
      spot(pier+.645,deck+.019,53.912,3.282,2.925);
      mount('buoyrack',pier-4.117,deck,51.116,.911,.528);
      mount('gull',pier-5.629,deck+1.753,55.071,.89,1.259);
      mount('gull',pier+3.594,deck-.012,54.691,.776,-.92);
      spot(pier-4.117,deck+.023,51.116,3.473,2.345);
      spot(pier+3.594,deck+.023,54.691,1.572,1.244);
      const boatX=pier+10.052,boatZ=51.313,heading=-1.957;
      mount('dinghy',boatX,water-.18,boatZ,.943,heading);
      // The bow tips toward the last pile. The painter sags a little
      // before it reaches the cleat so the boat reads at a low angle.
      const knot=[pier+5.629,deck+.777,55.071];
      const bow=[boatX+3.128*cos(heading),water+1.132,boatZ-3.128*sin(heading)];
      const bend=[.5*(knot[0]+bow[0]),.5*(knot[1]+bow[1])-.551,.5*(knot[2]+bow[2])];
      bar(sand,knot[0],knot[1],knot[2],1.003,.191);
      link(sand,knot,bend,.106);
      link(sand,bend,bow,.106);
      bar(brass,bow[0],bow[1],bow[2],.267,.301);
      planter(center+12.61,38.067,pavement,.912);
      planter(center-23.32,38.123,pavement,.909);
      mount('bench',center+19.158,pavement,38.103,.917,.079);
      spot(center+19.158,pavement+.023,38.103,6.812,2.994);
    }else{
      mount('ferryStop',pier,deck,51.761,.982);
      spot(pier,deck+.019,51.761,7.833,5.368);
      mount('gull',pier+3.353,deck+1.753,55.071,.92,-.76);
      mount('clock',pier-5.991,pavement,37.814,.861);
      spot(pier-5.991,pavement+.023,37.814,3.483,2.652);
      planter(center+17.22,38.117,pavement);
      planter(center-25.984,38.154,pavement,.831);
    }
    // The avenue bends out to the artisan shops. Only the two end lots
    // reach the quay; courtyards frame the shop signs from across the road.
    const shops=port?['surf','bakery','florist','inn']:['arcade','records','cinema','books'];
    const row=port?48:-43, direction=port?1:-1;
    const plaza=grass+.109;
    const plazaMid=port?65.604:-61.6;
    slab(port?0xf2d8b2:0xd5ac84,plazaMid,plaza-.136,6.13,port?50.632:52.633,.272,31.197);
    for(const [i,id] of shops.entries()){
      const x=row+direction*12.4*i,z=port?[3.81,2.12,1.428,4.247][i]:[4.842,1.341,3.127,5.016][i];
      mount(id,x,plaza,z);
      spot(x,plaza+.036,z+6.263,16.662,5.423);
      // A separate path runs from the shop threshold to the patterned curb.
      const border=port?0xe4bb93:0xecc9a4;
      const depth=21.137-z-7;
      const gate=x+({surf:-1.78,inn:-2.072,records:-3.479}[id]??0);
      slab(border,gate,plaza+.017,21.137-depth*.5,4.406,.05,depth);
      for(let j=0;j<3;j++)draw('batten',tooth,gate,plaza+.052,20.64-j*(depth-1)*.5,4.113,.029,.144);
    }
    // Small loading steps and the last paving flags meet the hill lane.
    if(port){
      trim(sand,72.8,plaza+.018,-6.804,3.628,.097,1.129);
      for(let i=0;i<2;i++)trim(0xe4bb93,70.661+1.224*i,plaza+.015,-9.338+1.211*i,3.047,.069,1.476,0,.698);
    }else{
      for(const side of [-1,1])trim(sand,-67.8+side*1.659,plaza+.017,-5.077,3.091,.113,1.314);
      for(let i=0;i<3;i++)trim(0xecc9a4,-66.141,plaza+.014,-9.16+1.371*i,2.832,.072,1.188);
    }
    function planter(x,z,y,scale=1){
      spot(x,y+.037,z,6.145*scale,3.49*scale);
      soft(port?cream:wood,x,y+.461*scale,z,4.88*scale,.922*scale,1.88*scale);
      slab(port?teal:sand,x,y+.723*scale,z,4.913*scale,.191*scale,1.911*scale);
      for(const s of [-1,1])mount(flowers,x+s*1.077*scale,y+.851*scale,z,scale,s*.155);
    }
    function pot(id,x,z,h,y=plaza){
      const r=h*.308;
      spot(x,y+.027,z,r*1.56,r*1.37);
      draw('funnel',port?0x4a9293:0xc16648,x,y+.281*r,z,r,r*.562,r);
      draw('rod',tooth,x,y+.495*r,z,r*1.048,r*.104);
      draw('rod',wood,x,y+.563*r,z,r*.867,r*.055);
      mount(id,x,y+.563*r,z,h/8,x*.41);
    }
    // Anchor the lamps just below the beveled rim of the plaza.
    const footing=plaza-.019;
    if(port){
      pot('palm',55.11,15.574,6.321);
      pot('citrus',79.39,17.368,4.761);
      planter(68.113,12.08,plaza,.663);
      spot(65.771,plaza+.047,18.429,6.744,3.067);
      spot(41.212,plaza+.043,19.786,3.47,3.125);
      spot(89.877,plaza+.043,19.633,3.47,3.125);
      mount('bench',65.771,plaza,18.429,.88,.128);
      mount('quaylight',41.212,footing,19.786,.87);
      mount('quaylight',89.877,footing,19.633,.861);
    }else{
      pot('cherry',-48.33,17.663,5.84);
      pot('ginkgo',-73.38,17.863,5.4);
      planter(-62.86,12.911,plaza,.636);
      spot(-36.61,plaza+.043,18.243,3.47,3.125);
      spot(-85.419,plaza+.043,17.15,3.47,3.125);
      mount('boulevard',-36.61,footing,18.243,.758);
      mount('boulevard',-85.419,footing,17.15,.762);
      // Brass queue ropes and stars in the pavement outside the cinema.
      for(const s of [-1,1]){
        for(let i=0;i<3;i++){
          const x=-67.8+s*2.34,z=12.051+3.197*i;
          bar(brass,x,plaza+.775,z,.16,1.551);
          bar(ink,x,plaza+.077,z,.728,.154);
          round(brass,x,plaza+1.551,z,.308);
          if(i<2)for(const d of [-1,1])
            draw('batten',red,x,plaza+1.142,z+1.598+d*.796,.113,.14,1.675,d*-.264);
        }
      }
      for(let j=-2;j<=2;j++){
        const x=-67.8+j*1.726;
        draw('stud',red,x,plaza+.052,19.713,1.593,.106,1.593);
        for(let i=0;i<5;i++){
          const a=i*.4*PI;
          draw('pediment',cream,x+.289*sin(a),plaza+.111,19.713-.289*cos(a),.571,.758,.048,-PI/2,0,-a);
        }
      }
    }
    room.write();
  }
}
