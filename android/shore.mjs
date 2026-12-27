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
    const spot=(x,y,z,w,d)=>room.add(shadow,0xffffff,matrix(x,y,z,w,d,1,-PI/2),false,true);
    function mount(id,x,y,z,s=1,yaw=0){
      const place=matrix(x,y,z,s,s,s,0,yaw);
      for(const [shape,c,...args] of kit.models[id].parts)room.add(kit.index(shape),c,place.clone().multiply(matrix(...args)));
    }
    const bank=port?stone:tiles;
    const enamel=port?teal:pine;
    const left=port?-36.5:-91,right=port?91:45.5;
    const mid=(left+right)/2;
    const face=16.12;
    const base=-6.84;
    // The arcade and entrance at street level, built from fired brick
    // or green slate. Steps touch the sidewalk at the last tread.
    start(8);
    const center=port?2.641:6.91;
    const wall=port?-29: -23.97;
    const end=port?33.74:38.13;
    const w=end-wall,m=(wall+end)*.5;
    slab(port?0x395f69:mortar,m,-3.864,4.34,w,6.104,23.44);
    slab(port?0x3a6071:mortar,0,-3.85,-9.83,47.7,6.031,13.73);
    for(let row=0;row<6;row++){
      const n=22+(row%2);
      for(let j=0;j<n;j++)slab(bank[(j+row*2)%5],wall+(j+.5)*w/n,-1.467-row*.982,16.012,w/n-.017,.949,.426);
    }
    for(const [y,h,d,c]of [[-1.047,.41,1.006,enamel],[-1.361,.22,.949,brass],[-5.839,.277,.611,sand],[-6.414,1.022,.639,ink]])
      slab(c,m,y,face,w+.342,h,d);
    for(let n=-4;n<=4;n++){
      const x=center+n*6.472;
      if(Math.abs(n)<2)continue;
      soft(cream,x,-3.641,16.206,4.691,3.596,.414);
      soft(enamel,x,-3.653,16.422,4.296,3.232,.331);
      soft(glass,x,-3.661,16.58,3.735,2.807,.253);
      slab(cream,x,-5.428,16.641,5.031,.283,.888);
      for(const dx of [-.891,.891])slab(enamel,x+dx,-3.614,16.707,.161,2.99,.181);
      slab(enamel,x,-3.139,16.719,3.967,.173,.177);
      for(const dx of [-1.377,0,1.377])slab(sky,x+dx,-2.678,16.693,.773,.331,.086,0,0,.046);
      for(let j=-2;j<=2;j++)round(bush[(j+2)%5],x+j*.8,-5.01,16.926,1.136,.824+(j%2)*.214,.78);
      slab(oak,x,-5.513,17.258,4.21,.577,.446);
    }
    for(const s of [-1,1]){
      slab(enamel,center+s*3.788,-4.154,16.463,7.57,5.141,.518);
      for(let j=0;j<3;j++){
        const x=center+s*(1.293+2.466*j);
        slab(glass,x,-4.691,16.773,2.194,3.207,.164);
        slab(sky,x,-3.758,16.877,1.806,.363,.092);
        slab(ink,x,-5.59,16.894,2.317,.148,.12);
      }
      bar(brass,center+s*.384,-4.792,16.964,.152,1.068);
      slab(cream,center+s*7.63,-3.994,16.486,.712,5.58,1.242);
      slab(ink,center+s*7.63,-5.993,16.615,1.072,1.018,1.441);
      round(brass,center+s*7.63,-3.814,17.113,.826);
    }
    mount(port?'portname':'headsign',center,-2.002,17.04,1.044);
    for(let j=0;j<4;j++)slab(cream,center,base+.19*(3.47-j),17.386+j*.677,14.756+j*.928,.348,.783);
    // Pilasters at the corners anchor the full building to its podium.
    for(const x of [wall+.338,end-.338])slab(enamel,x,-3.733,16.117,.753,5.812,1.064);
    for(const s of [-1,1]){
      const u=s>0?end:wall;
      for(let j=0;j<4;j++){
        const z=12.7-j*6.1;
        slab(enamel,u,-3.751,z,.627,3.632,4.103);
        soft(glass,u+s*.26,-3.774,z,.309,3.096,3.821);
        slab(cream,u+s*.414,-5.418,z,.543,.219,4.652);
        slab(enamel,u+s*.386,-3.028,z,.116,.152,3.817);
        slab(enamel,u+s*.388,-3.689,z,.135,3.161,.146);
      }
    }
    room.write();

    start(10);
    slab(port?0x417675:0xa55f4c,m,6.18,3.249,w-.56,12.94,24.91);
    slab(port?0x417675:0xa55f4c,0,6.18,-10.792,47.312,12.94,4.16);
    slab(port?teal:0x915442,0,6.08,-13.62,47.69,12.77,4.613);
    for(const y of [.21,11.96]){
      slab(enamel,m,y,15.692,w+.291,.831,1.229);
      slab(cream,m,y+.426,15.802,w+.257,.193,1.417);
    }
    const glassPanel=port?0x77aaa7:0x8babab;
    for(let j=-4;j<=4;j++){
      const x=center+6.621*j;
      soft(cream,x,6.383,15.771,5.637,8.655,.788);
      soft(enamel,x,6.39,16.083,5.342,8.192,.59);
      soft(glassPanel,x,6.39,16.318,4.923,7.785,.281);
      for(const y of [4.38,7.69])slab(enamel,x,y,16.486,5.175,.286,.17);
      slab(enamel,x,6.23,16.494,.237,7.984,.17);
      slab(sand,x,2.243,16.464,6.087,.297,.949);
      for(const dx of [-1,1])slab(sky,x+dx*1.16,8.82,16.474,1.714,1.297,.12);
      if(j%3===1 || j%3===-1)for(let k=-3;k<=3;k++)round(bush[(k+3)%5],x+.752*k,2.777,16.879,1.221,1.422,.871);
    }
    for(const x of [wall+.327,end-.327]){
      slab(enamel,x,5.97,15.926,.753,12.925,1.114);
      const side=x<0?-1:1;
      for(const z of [-5.998,.078,6.16,12.245]){
        soft(cream,x,6.14,z,.759,8.377,4.744);
        soft(enamel,x+side*.322,6.137,z,.477,8.061,4.433);
        soft(glassPanel,x+side*.449,6.169,z,.364,7.68,4.042);
        slab(enamel,x+side*.639,6.121,z,.176,7.774,.251);
        for(const y of [4.134,7.639])slab(enamel,x+side*.644,y,z,.178,.233,4.341);
        slab(cream,x+side*.223,2.16,z,.911,.342,5.053);
      }
      for(const y of [.21,11.96]){
        slab(enamel,x,y,3.256,1.186,.833,24.716);
        slab(cream,x,y+.43,3.241,1.237,.157,24.799);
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
    // The banks continue off the edges of the harbor, leaving a navigable
    // channel between them. The facing remains visible from the cable car.
    const support=(x,z,w,d,soil=true)=>{
      slab(granite,x,(water+base-1.2)*.5,z,w,base-water+.75,d);
      slab(0xa08c78,x,base-1.21,z,w+.41,1.503,d+.273);
      slab(sand,x,base-.432,z,w+.399,.471,d+.356);
      slab(soil?0x92b760:0xd9bd94,x,base-.162,z,w+.447,.386,d+.447);
    };
    support(mid,-11,right-left,101.717);
    for(const side of [-1,1]){
      const x=side<0?left:right;
      for(let j=0;j<29;j++){
        const z=-55+j*3.21;
        const c=cobble[(j*7)%5];
        soft(c,x,base-3.177,z,1.7,5.21,3.477);
        if(j%4===0)round(granite,x+side,water+.235,z+1.531,4.722,2.741,4.561);
      }
    }
    const count=37;
    for(let j=0;j<count;j++){
      const x=left+(j+.5)*(right-left)/count;
      soft(cobble[(j*7)%5],x,base-3.124,39.853,3.656,5.379,1.377);
      if(j%3)round(j%2?0x626d7d:0x89a092,x,water+.137,40.524,4.22,1.922+(j%3)*.769,4.827);
      if(j%5===1){
        bar(wood,x,base-2.21,40.942,1.42,7.676);
        bar(sand,x,base+1.581,40.942,1.441,.33);
      }
    }
    // Low grassy knolls and rocky slopes wrap around both corners.
    function tree(x,z,h,c){
      spot(x,base+.109,z,h*.845,h*.69);
      bar(wood,x,base+h*.244,z,h*.068,h*.486);
      const y=base+h*.674;
      const shape=h*.426;
      soft(c,x,y,z,shape,.733*h,shape);
      round(c,x+shape*.194,y-h*.047,z+shape*.143,shape*.827,.664*h,shape*.92);
      round(lime,x+shape*.073,y+h*.166,z+shape*.317,shape*.583,.268*h,shape*.422);
    }
    for(let j=0;j<44;j++){
      const x=left+1.24+j*(right-left-2.48)/43;
      const z=-25-9.38*sin(j*5.37);
      round(bush[(3*j)%5],x,base-.34,z-9,14.568,4.912+2.44*sin(j),13.473);
      if(j%3)tree(x,z-4.69,7.81+3.196*cos(j*3.32),bush[(j+2)%5]);
    }
    // A line of workers' cottages and the old orchard behind the office.
    // Break up the rear boundary with layered hills and cypress trees.
    for(let j=0;j<26;j++){
      const x=left+3+j*(right-left-6)/25;
      const z=-59.77+sin(j*1.67)*2.5;
      round([0x629776,0x4c896f,0x569e75][j%3],x,base-1.4,z,13.77,16+6.8*sin(j*1.539),10.714);
      if(j%3===1)tree(x,z+4.21,8.94,bush[(j+2)%5]);
    }
    slab(sand,mid,base+.061,-39.774,right-left,.118,3.241);
    for(let j=-5;j<=5;j++){
      const x=m+9.811*j,z=-47.97+sin(j*4.1)*1.294;
      if(x<left+5 || x>right-5)continue;
      const h=4.318+2.491*(j%3===0?1:0);
      const c=[ivory,0xf08e5f,0xf4c989,0xf7d4aa,cream][(j+5)%5];
      const cap=j%2?red:teal;
      const y=base+h;
      slab(c,x,base+h*.5,z,7.334,h,5.783);
      for(const s of [-1,1]){
        slab(cap,x+2.02*s,y+.393,z,5.044,.739,6.591,0,0,-.482*s);
        slab(enamel,x+2.257*s,base+2.267,z+2.93,1.528,1.87,.288);
        slab(glass,x+2.257*s,base+2.331,z+3.112,1.311,1.481,.144);
        slab(cream,x+2.257*s,base+1.391,z+3.115,1.714,.169,.46);
      }
      slab(c,x,y-.356,z,2.317,2.317,5.697,0,0,PI/4);
      slab(enamel,x,base+1.36,z+2.944,1.61,2.85,.106);
      round(brass,x+.46,base+1.399,z+3.076,.244);
      slab(cap,x+1.556,y+1.341,z-.822,1.117,2.711,1.107);
      slab(cream,x+1.556,y+2.736,z-.822,1.259,.295,1.256);
      if(j%2===0)tree(x-4.58,z+3.413,5.936,leaf);
    }
    for(const x of port?[-34.7,39.68,48.4]:[-33.1,-27.21,42.62]){
      for(const [j,z]of [-12,-1.4,9.84,16.99].entries()){
        const t=(j+(port?2:0))%5;
        if(j===2 && x===42.62)continue;
        tree(x,z,7.491+2.596*sin(j+x),bush[t]);
        round(bush[4-t],x+1.095,base+.524,z+2.44,4.035,2.672,3.684);
      }
    }
    // Granite promenade, lanes, crosswalks, a channel bridge and piers.
    const curb=port?left+.32:right-.32;
    slab(0xe4c699,m,base+.077,16.086,w+3.58,.266,17.013);
    slab(0xd7b989,mid,base+.016,29.802,right-left,.396,16.328);
    slab(asphalt,mid,base+.198,30.496,right-left+.336,.176,9.913);
    for(const z of [25.594,35.411]){
      slab(cream,mid,base+.294,z,right-left+.43,.171,.419);
      slab(cream,mid,base+.302,z+(z<30?.48:-.48),right-left+.589,.044,.085);
    }
    for(let j=0;j<19;j++)slab(cream,left+3.04+j*(right-left-6.08)/18,base+.301,30.496,3.276,.031,.116);
    for(let j=-5;j<=5;j++)slab(cream,m,base+.304,30.496+j*.732,3.957,.046,.336);
    for(const z of [-9,2.2,14.87,36.47]){
      bar(ink,curb,base+.6,z,.612,1.827);
      bar(brass,curb,base+1.46,z,.77,.244);
    }
    if(!port){
      slab(teal,58.5,base-1.038,30.496,28.021,2.087,10.41);
      slab(asphalt,58.5,base+.084,30.496,26.77,.393,9.969);
      for(const z of [25.59,35.46]){
        slab(cream,58.5,base+.247,z,27.549,.241,.543);
        slab(red,58.5,base-.695,z,27.001,1.196,.654);
        for(let j=-6;j<=6;j++){
          const x=58.5+j*2.137;
          slab(teal,x,base+.91,z,.452,2.031,.456);
          if(j%3===0)round(0xf6c55e,x,base+2.116,z,.74);
          if(j<6)slab(teal,x+1.068,base+1.94,z,2.322,.211,.245);
        }
        for(const s of [-1,1]){
          slab(teal,58.5+10.635*s,base-3.893,z,2.468,6.18,1.722);
          slab(cream,58.5+7.292*s,base-2.786,z,7.493,.596,.716,0,0,-s*.445);
        }
      }
      for(let j=-2;j<=2;j++)slab(cream,58.5+j*6.356,base+.302,30.496,2.649,.051,.116);
    }
    for(const x of [m-24.67,m-11.32,m+11.49,m+24.88]){
      const y=base+.186;
      mount('boulevard',x,y,23.18,.829);
      spot(x,y+.049,23.18,3.966,3.511);
    }
    mount('mailbox',m+7.99,base+.186,21.305,1.041);
    spot(m+7.99,base+.223,21.305,4.39,3.98);
    mount('bookstall',m+(port?-19.36:17.81),base+.18,21.09,.969);
    spot(m+(port?-19.36:17.81),base+.249,21.09,9.226,6.471);
    for(const x of [m-17.77,m+17.16,m+28.197]){
      spot(x,base+.121,38.472,7.996,2.68);
      soft(cream,x,base+.722,38.412,6.27,1.53,1.892);
      for(let j=-3;j<=3;j++)round(bush[(j+4)%5],x+j*.847,base+1.766,38.42,1.729,2.243+sin(j*x)*.677,1.879);
    }
    const pier=m-12.42;
    for(let j=0;j<14;j++)slab(board[j%5],pier,base-.294,40.66+j*1.177,7.78,.455,1.164);
    for(const side of [-1,1]){
      for(let j=0;j<4;j++){
        const x=pier+3.353*side,z=41+j*4.839;
        bar(wood,x,base-2.585,z,.918,8.424);
        bar(cream,x,base+.944,z,.967,.609);
        bar(coral,x,base+1.42,z,.978,.513);
        if(j<3)slab(wood,x,base+.553,z+2.417,.176,.209,4.956);
      }
    }
    for(let j=0;j<3;j++)slab(board[j],pier-2+j*1.27,base+.644,52.562,1.201,1.76,1.267);
    // City edge beyond the palms. Keep the central bay unobstructed.
    const row=port?48:-43;
    for(let j=0;j<4;j++){
      const x=row+12.4*j*(port?1:-1),z=j%2===0?-4:-9;
      const h=13.6+8.81*(1+sin(2.24*j));
      soft([cream,0xf6b986,0xc67a61,sand][j],x,base+h*.5,z,11.66,h,17.331);
      slab(j%2?red:enamel,x,base+h,z,12.126,1.399,17.739);
      slab(cream,x,base+h-.694,z,12.247,.351,17.796);
      for(const u of [-1,1]){
        slab(sand,x+u*2.93,base+h+1.003,z-.53,2.413,1.227,2.884);
        for(let k=-1;k<=1;k++)slab(ink,x+u*2.93,base+h+1.742,z-.53+.352*k,1.793,.333,.18);
      }
      slab(ink,x,base+1.929,z+8.31,10.743,3.72,1.766);
      slab(j%2?red:jade,x,base+4.394,z+9,12.171,.518,2.542,.194);
      for(let s=-4;s<=4;s++)soft(s%2?cream:j%2?coral:jade,x+s*1.261,base+4.003,z+10.116,1.252,.991,.398);
      for(let n=-2;n<=2;n++)slab(glass,x+1.981*n,base+1.784,z+9.131,1.697,3.09,.251);
      for(let b=1;b<Math.floor((h-2)/5);b++)for(const u of [-3.09,0,3.09]){
        soft(enamel,x+u,base+2.64+b*5,z+8.677,1.921,3.126,.543);
        soft(j%2?sky:glass,x+u,base+2.796+b*5,z+8.83,1.596,2.396,.458);
      }
    }
    room.write();
  }
}
