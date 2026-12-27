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
        slab(sky,x,-3.638,16.879,2.033,.609,.083);
        slab(ink,x,-5.606,16.924,2.302,.158,.126);
        slab(cream,x-.673,-3.646,16.928,.138,.44,.073,0,0,-.36);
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
        soft(c,x,base-3.177,z,1.7,5.21,3.477);
        if(j%4===0)round(granite,x+side,water+.235,z+1.531,4.722,2.741,4.561);
      }
    }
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
    // A distant orchard softens the line of cottages, using inexpensive
    // three-piece trees. Preserve gaps to see the channel through the hills.
    const grass=base+.031;
    const far=['farpine','faroak','farpoplar'];
    function plant(id,x,z,scale=1,angle=0,ground=grass){
      mount(id,x,ground,z,scale,angle);
      spot(x,ground+.033,z,5.32*scale,4.24*scale);
    }
    for(let j=0;j<27;j++){
      const x=left+3+j*(right-left-6)/26;
      const z=-30.5+4.2*sin(2.675*j+set);
      round(bush[(3*j)%5],x,grass-.43,z-3.854,12.54,4.25+1.95*sin(j),10.07);
      if(j%5!==2)plant(far[(j+set)%3],x,z,1.13+.352*cos(j*3.32+set),1.8*j);
    }
    for(let j=0;j<21;j++){
      const x=left+3+j*(right-left-6)/20;
      const z=-59.77+sin(j*1.67)*2.5;
      round([0x629776,0x4c896f,0x569e75][j%3],x,base-1.4,z,15.77,16+6.8*sin(j*1.539),11.714);
      if(j%3===1)plant(far[(j+set+1)%3],x,z+6.65,1.22+.27*sin(j*1.6),j);
    }
    slab(sand,mid,base+.061,-39.774,right-left,.118,3.241);
    for(let j=-5;j<=5;j++){
      const x=m+9.811*j,z=-47.97+sin(j*4.1)*1.294;
      if(x<left+5 || x>right-5)continue;
      const h=4.318+2.491*(j%3===0?1:0);
      const c=[ivory,0xf08e5f,0xf4c989,0xf7d4aa,cream][(j+5)%5];
      const cap=j%2?red:teal;
      const y=grass+h;
      slab(c,x,grass+h*.5,z,7.334,h,5.783);
      for(const s of [-1,1]){
        slab(cap,x+2.02*s,y+.393,z,5.044,.739,6.591,0,0,-.482*s);
        slab(enamel,x+2.257*s,grass+2.267,z+2.93,1.528,1.87,.288);
        slab(glass,x+2.257*s,grass+2.331,z+3.112,1.311,1.481,.144);
        slab(cream,x+2.257*s,grass+1.391,z+3.115,1.714,.169,.46);
      }
      slab(c,x,y-.356,z,2.317,2.317,5.697,0,0,PI/4);
      slab(enamel,x,grass+1.36,z+2.944,1.61,2.85,.106);
      round(brass,x+.46,grass+1.399,z+3.076,.244);
      slab(cap,x+1.556,y+1.341,z-.822,1.117,2.711,1.107);
      slab(cream,x+1.556,y+2.736,z-.822,1.259,.295,1.256);
      if(j%2===0)plant('farpoplar',x-4.58,z+3.413,.731,j);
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
      if(Math.abs(x-center)>3.75 && Math.abs(x)<85)trim(cream,x,base+.301,30.496,3.276,.031,.116);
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
      for(let j=-2;j<=2;j++)slab(cream,58.5+j*6.356,base+.302,30.496,2.649,.051,.116);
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
      mount('scope',pier+.645,deck,53.912,1.062,.359);
      spot(pier+.645,deck+.019,53.912,3.282,2.925);
      mount('buoyrack',pier-4.117,deck,51.116,.911,.528);
      mount('gull',pier-5.629,deck+1.753,55.071,.89,1.259);
      mount('gull',pier+3.594,deck,54.691,.776,-.92);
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
    if(port){
      pot('palm',55.11,15.574,6.321);
      pot('citrus',79.39,17.368,4.761);
      planter(68.113,12.08,plaza,.663);
      spot(65.771,plaza+.047,18.429,6.744,3.067);
      spot(41.212,plaza+.043,19.786,3.47,3.125);
      spot(89.877,plaza+.043,19.633,3.47,3.125);
      mount('bench',65.771,plaza,18.429,.88,.128);
      mount('quaylight',41.212,plaza,19.786,.87);
      mount('quaylight',89.877,plaza,19.633,.861);
    }else{
      pot('cherry',-48.33,17.663,5.84);
      pot('ginkgo',-73.38,17.863,5.4);
      planter(-62.86,12.911,plaza,.636);
      spot(-36.61,plaza+.043,18.243,3.47,3.125);
      spot(-85.419,plaza+.043,17.15,3.47,3.125);
      mount('boulevard',-36.61,plaza,18.243,.758);
      mount('boulevard',-85.419,plaza,17.15,.762);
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
