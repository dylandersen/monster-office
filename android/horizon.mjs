// Original cut-paper backdrop. Four tileable, premultiplied layers for
// the Android sky and sea. Build with @resvg/resvg-js outside the repo.
import {createRequire} from 'node:module';
import {writeFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
const {Resvg}=createRequire(import.meta.url)('@resvg/resvg-js');
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
mkdirSync('build/proofs',{recursive:true});
const W=2048,H=256;
let seed=54;
const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
const {sin,cos,PI}=Math;
const pieces=[];
const fill=c=>'fill="#'+c+'"';
const at=(c,x,y)=>fill(c)+' x="'+x+'" y="'+y+'"';
const oval=(c,x,y,w,h)=>pieces.push('<ellipse '+fill(c)+' cx="'+x+'" cy="'+y+'" rx="'+w+'" ry="'+h+'"/>');
const shape=(c,d)=>pieces.push('<path '+fill(c)+' d="'+d+'"/>');
const box=(c,x,y,w,h,r=0)=>pieces.push('<rect '+at(c,x,y)+' width="'+w+'" height="'+h+'" rx="'+r+'"/>');
const rod=(c,x,y,a,b,w)=>pieces.push('<line stroke="#'+c+'" stroke-linecap="round" stroke-width="'+w+'" x1="'+x+'" x2="'+a+'" y1="'+y+'" y2="'+b+'"/>');
const paper='fffae8',green='478277',pine='2b6363',mint='8fc9af',sky='cfdfc2',cream='fff0c6',sea='62a997';
function cloud(x,y,w){
  const l=x-w*.5;
  box('fbeedc',l,y-w*.065,w,w*.106,w*.058);
  box(paper,l+w*.015,y-w*.088,w*.966,w*.098,w*.051);
  for(let j=0;j<5;j++){
    const size=w*(.068+rand()*.066)*(j===2?1.56:1);
    oval(paper,l+w*(.167+j*.163),y-w*.052,size*1.21,size);
  }
  box('fbeedc',l+w*.23,y+w*.066,w*.38,w*.025,w*.012);
}
function layer(i,content){
  pieces.push('<svg y="'+H*i+'" width="'+W+'" height="'+H+'" overflow="hidden">');
  const index=pieces.length;
  content();
  const body=pieces.slice(index).join('');
  for(const x of [-W,W])pieces.push('<g transform="translate('+x+',0)">'+body+'</g>');
  pieces.push('</svg>');
}
layer(0,()=>{
  for(const [x,y,w]of [[40,71,156],[246,165,228],[371,52,79],[557,128,231],[755,202,112],[843,94,168],[1047,152,135],[1199,76,163],[1332,191,238],[1526,110,87],[1662,77,162],[1819,174,209],[1985,205,64]])cloud(x,y,w);
  for(let j=0;j<33;j++)box(paper,rand()*W,24+rand()*185,14+rand()*65,2+rand()*7,4);
});
function hills(base,peaks,c,amp){
  let d='M 0 256';
  const h=x=>base-amp*(.62+.21*cos(x/W*PI*2*peaks)+.23*sin(x/W*PI*10)+.11*cos(x/W*PI*2));
  for(let x=0;x<=W;x+=4)d+=' L '+x+' '+h(x);
  shape(c,d+' L 2048 256Z');
}
layer(1,()=>{
  hills(175,7,'d1ddc6',152);
  hills(214,6,'a3cdb8',164);
  for(let j=0;j<43;j++){
    let x=W*j/43,h=49+rand()*41,base=167+20*cos(j*1.35);
    oval('86baac',x,base,36+rand()*51,h);
    box('86baac',x-26,base,61,121);
  }
  hills(228,9,'74ab9e',97);
  for(let j=0;j<35;j++){
    const x=rand()*W,y=134+rand()*79;
    oval('74ab9e',x,y,rand()*8+6,rand()*18+12);
    box('74ab9e',x-6,y,13,74);
  }
});
function spruce(x,y,h,c){
  const w=h*(.31+rand()*.23);
  box(pine,x-h*.047,y-h*.6,h*.094,h*.6);
  box(c,x-w/2,y-h,w,h*.796,w*.5);
  rod(pine,x,y-h*.51,x,y-.13*h,h*.053);
  if(h>34)rod(pine,x,y-h*.27,x-w*.25,y-h*.396,h*.034);
}
function home(x,y,w,c,roof,storeys){
  const h=11+storeys*13;
  box(c,x,y-h,w,h,2);
  box(pine,x+w*.38,y-12,w*.2,12,3);
  box(roof,x-3,y-h-4,w+6,7,2);
  if(rand()>.32){
    box(c,x+w*.736,y-h-12,5,13);
    box(roof,x+w*.736-1,y-h-14,7,3);
    shape(roof,'M '+(x-1)+' '+(y-h-1)+' l '+w*.26+' -11 h '+w*.48+' l '+(w*.26+2)+' 11 Z');
  }
  for(let j=0;j<storeys;j++)for(const a of [.22,.5,.78]){
    box(rand()<.35?'ffc753':pine,x+w*a-2.76,y-h+6+13*j,5.512,6.44,1.228);
    box(cream,x+w*a-3.17,y-h+12+13*j,6.45,1.132);
  }
}
layer(2,()=>{
  hills(240,4,sea,99);
  const stucco=[cream,'f6bd8d','e0785f',sky,'f8ab8b','d8e6d0'];
  for(let j=0;j<97;j++){
    const x=j*W/97,y=220-17*sin(j*2*PI/97*5),h=19+46*rand();
    if(j%3)spruce(x,y,h,rand()>.5?green:mint);
    else home(x,y,27+15*rand(),stucco[j%6],rand()>.3?pine:'cc6550',Math.floor(rand()*3)+1);
  }
  for(let j=0;j<63;j++){
    const x=j*W/63;
    oval(j%2===0?green:pine,x,243,33,13+15*rand());
  }
  for(const x of [237,1341]){
    const y=207;
    for(let j=-2;j<=2;j++)home(x+29*j,y,31,j%2?paper:'ed985e','b35348',2);
    shape(cream,'M '+(x-18)+' 225 L '+(x-9)+' 112 h 18 l 9 113Z');
    shape('da5b47','M '+(x-12)+' 164 l 2 -19 l 21 -7 l 2 19Z');
    box(pine,x-13,99,26,18,3);
    box('ffcb49',x-9,104,18,9);
    box(pine,x-17,116,34,5,1);
    shape('da5b47','M '+(x-16)+' 100 l 16 -12 l 16 12Z');
    oval('ffe196',x,87,4,4);
    for(let j=-2;j<=2;j++)if(j)spruce(x+23*j,233,45+rand()*33,pine);
  }
  box(pine,0,242,W,14);
});
layer(3,()=>{
  for(let j=0;j<559;j++){
    const x=rand()*W,y=17+rand()*(H-31),r=1+rand()*2.5;
    box([cream,sky,mint,green,paper][j%5],x,y,6+rand()*62,r,r*.49);
  }
  for(let i=0;i<11;i++){
    const x=i*187+45,y=83+rand()*145,s=.45+.6*rand();
    const mast=51*s;
    const c=i%2?'cc5446':'ffe4a2';
    shape(pine,'M '+(x-29*s)+' '+y+' h '+(58*s)+' l '+(-12*s)+' '+(8*s)+' h '+(-33*s)+'Z');
    rod(pine,x,y,x,y-mast,s*2);
    shape(paper,'M '+(x-3*s)+' '+(y-3*s)+' v '+(-mast*.9)+' l '+(-19*s)+' '+mast*.9+'Z');
    shape(c,'M '+(x+3*s)+' '+(y-3*s)+' v '+(-mast*.73)+' l '+(17*s)+' '+mast*.73+'Z');
    rod(paper,x-17*s,y+8*s,x+29*s,y+8*s,2*s);
  }
});
const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 1024" width="3072" height="1536">'+pieces.join('')+'</svg>';
const png='build/proofs/sky.png';
writeFileSync(png,new Resvg(svg).render().asPng());
execFileSync('cwebp',['-quiet','-lossless','-m','6',png,'-o','app/src/main/assets/coast.webp']);
