import {monsters} from '../avatar/monsters.js';
const pi=Math.PI, sin=Math.sin,cos=Math.cos;
const cream=0xfff2cc,blue=0x7fc7ec,teal=0x286264,ink=0x293344,pink=0xff859b,yellow=0xffc640,red=0xe45d43,leaf=0x65ac60,brown=0x945231,white=0xfffaf0;
const palette=[red,yellow,leaf,blue,pink];
const ramp=u=>Math.min(1,Math.max(0,u));
const ease=u=>ramp(u)**2*(3-2*ramp(u));
const pulse=(t,c,w)=>Math.max(0,1-Math.abs(t-c)/w)**2;
export const duration=5.6;

// Author props in the performer's frame. A short wind-up leads the eyes,
// then the action, a second beat of reaction and a damped settle.
export function signature(show,actor,t,action=monsters[actor.id].trick){
  if(!action || t<0||t>duration)return;
  const {model,spine,facePose}=actor;
  const {x,y,z}=model.position;
  const a=model.rotation.y,sa=sin(a),ca=cos(a);
  const k=ease(t/.78)*ease((duration-t)/.91);
  const wind=pulse(t,.83,.78), hit=pulse(t,1.53,.54);
  const p=ease((t-.9)/2.65),arc=sin(pi*p),reply=pulse(t,3.79,.68);
  const wave=sin(t*5.6),f=2*pi*p;
  const scale=model.scale.x/actor.scale;
  let look=sin(f),lookY=arc,arm=.75+arc*.47,swing=.18*wave;
  // Pull the finished object away from the actor's eyeline for the reveal.
  // Hands use the unshifted local origin so the free paw can counterbalance.
  const reveal=ease((t-2.77)/1.1);
  let offsetX=0,offsetY=0,propSize=1;
  function put(shape,color,u,v,w,l,h=l,d=l,turn=0,roll=0,tilt=0){
    u=offsetX+propSize*u;v=offsetY+propSize*v;
    l*=propSize;h*=propSize;d*=propSize;
    shape(color,x+(u*ca+w*sa)*scale,y+v*scale,z+(w*ca-u*sa)*scale,l*k*scale,h*k*scale,d*k*scale,a+turn,roll,tilt);
  }
  const b=(...args)=>put(show.ball,...args),q=(...args)=>put(show.box,...args);
  function star(x,y,z,r,c=yellow) {
    for(let j=0;j<3;j++)q(c,x,y,z,r*.29,r,r*.21,0,j*pi/3+t*.73);
  }
  function flower(x,y,z,r) {
    for(let i=0;i<5;i++)b(pink,x+r*.34*cos(i*1.257),y+r*.34*sin(i*1.257),z,r*.46,r*.46,r*.25);
    b(yellow,x,y,z+.09,r*.42);
  }
  function cloud(h,color){
    for(let i=-1;i<=1;i++)b(color,i*.54,h+(i?0:.24),0,1.04,i?.55:.81,.78);
  }
  function drops(h,snow){
    for(let i=0;i<13;i++){
      const v=(t*(snow?.42:1)+i*.235)%1;
      const x=(i%5-2)*.42+(snow?.19*sin(5*v+i):0);
      if(snow)star(x,h-2.4*v,.5,.23*sin(pi*v),white);
      else b(blue,x,h-2.4*v,.42,.08*sin(pi*v),.25,.08);
    }
  }
  function wheel(x,y,z,r,c){
    for(let j=0;j<12;j++)b(c,x+cos(j*pi/6)*r,y+sin(j*pi/6)*r,z,r*.61);
  }
  function sun(h){
    b(yellow,0,h,.02,.97);
    for(let i=0;i<8;i++)q(cream,.73*sin(f+i*.7854),h+.73*cos(f+i*.7854),0,.11,.31,.11,0,-f-i*.7854);
  }
  const h=1.97+arc*.47;
  switch(action){
    case 'rain':cloud(h,white);drops(h-.1);spine[0]+=.14*k*wave;break;
    case 'snow':drops(3.16,true);b(white,.25,1.7,0,.89,.29,.66);actor.model.rotation.z+=.13*wave*k;break;
    case 'thunder':
      cloud(h,0x8276ba);
      for(let j=0;j<3;j++)q(yellow,.73+(j%2)*.14,h-.21-j*.34,.13,.24,.54,.16,0,j%2?-.96:.67);
      model.position.y+=.38*k*(pulse(t,2,.44)+pulse(t,2.6,.3));break;
    case 'sunrise':offsetX=-1.02*(1-p);sun(1.29+1.33*ease((t-.94)/2));arm=.56+1.31*p;lookY=p;break;
    case 'plane':{
      const x=-.93+2.4*sin(f),y=1.22+arc*1.78;
      look=x;swing=.37*hit;
      for(const s of [-1,1])q(cream,x,y,.98+s*.21,.99,.065,.54,s*.35,.27*cos(f),s*.23);
      q(blue,x,y-.11,.98,.64,.23,.06,0,.27*cos(f));break;
    }
    case 'kite':{
      const x=.79+sin(f)*.93,y=1.32+arc*2.01;
      look=x;
      q(red,x,y,1,.75,.75,.13,0,.79+wave*.16);
      for(let j=0;j<14;j++)b(white,.59+(x-.59)*j/14+.07*sin(j*.31+t),.73+(y-.73)*j/14,.93,.051);
      for(let j=0;j<3;j++)q(blue,x+.12*sin(t*6+j),y-.61-j*.22,1,.29,.13,.09,0,.41*wave);break;
    }
    case 'scope':
      for(const s of [-1,1]){
        b(teal,s*.28,arm,1,.54,.53,.79);b(blue,s*.28,arm,1.33,.41,.41,.19);
        b(white,s*.28-.06,arm+.07,1.44,.085);
      }
      spine[2]+=.45*look*k;break;
    case 'disco':
      b(0x8b8bc7,0,h,.1,.97);
      for(let i=0;i<14;i++)q(palette[i%5],.48*sin(i+t*4),h+.24*sin(i*3.7),.1+.48*cos(i+t*4),.145,.145,.07,i+t*4);
      model.rotation.z+=wave*.26*k;arm=1.38;swing=wave*.39;break;
    case 'whistle':
      b(pink,.06,.69,.88,.6,.43,.46);b(cream,.23,.85,.91,.28);
      for(let i=0;i<3;i++){const u=(t*.57+i/3)%1;wheel(.42+u,1+u,.94,.08+.18*u,cream)}break;
    case 'ribbon':
      for(let i=0;i<31;i++){const a=f*2-i*.14;b(palette[i%5],1.33*cos(a),1.36+.7*sin(a)+i*.025,.44+sin(a)*.31,.22-i*.004)}
      arm=1.27;model.rotation.z+=sin(f)*k*.23;break;
    case 'yarn':
      b(red,-.62+1.14*p,.87+arc,1,.68);
      for(let j=0;j<17;j++)b(pink,-.66+j*.077,.79+arc*sin(pi*j/16),1.24,.109);
      q(brown,.49,1.12,1,.065,1.17,.068,0,.35*wave);break;
    case 'robot':
      offsetX=-.75;offsetY=.18;propSize=.86;look=-.85;
      arm=.83+arc*.28;
      q(teal,0,.7,.97,1.07,.61,.63);
      q(cream,0,1.11+(1-p)*.87,.97,.93,.65,.62,0,.23*(1-p));
      for(const s of [-1,1])b(p>.88?yellow:ink,s*.19,1.1+(1-p)*.87,1.29,.15);
      if(p>.8)star(0,1.86,1,.36);break;
    case 'hammer':{
      offsetX=.72;propSize=.9;look=.92;
      const hammer=Math.max(0,sin((t-.85)*6))**3;
      q(ink,0,.52,1.23,1.15,.21,.75);
      q(brown,.56,1.25+.34*hammer,.97,.13,.95,.13,0,.44+hammer);
      q(teal,.21,.83+.78*hammer,1.03,.68,.43,.51,0,.78*hammer);
      model.rotation.x+=.19*(1-hammer)*k;arm=1+.42*hammer;break;
    }
    case 'ink':
      offsetX=-.57-.49*reveal;offsetY=-.16+.56*reveal;propSize=.85;
      arm=.61+.52*reveal;
      q(cream,0,1,1,1.4,1,.06);
      for(let j=0;j<17*p;j++)b(ink,-.52+.062*j,1+.19*sin(j*.72),1.05,.093);
      q(teal,-.48+1.07*p,1.37+.19*sin(p*12),1.08,.088,.84,.1,0,-.22);
      look=2*p-1;break;
    case 'bell':
      q(brown,0,2.1,0,.16,.59,.16);
      b(yellow,.38*wave,1.95,.56,.83,.68,.76);
      b(red,.49*wave,1.67,.54,.29);
      model.rotation.z+=k*wave*.23;break;
    case 'gear':
      offsetX=.81+.2*reveal;offsetY=.22+.76*reveal;propSize=.85;look=.86;
      wheel(0,1.19,1,.52,teal);
      for(let i=0;i<8;i++)q(yellow,.69*sin(f*2+i*pi/4),1.19+.69*cos(f*2+i*pi/4),1,.23,.29,.23,0,-f*2-i*pi/4);
      arm=1.31;swing=.37*cos(2*f);break;
    case 'pixels':
      for(let i=0;i<25;i++){
        const r=Math.floor(i/5),c=i%5;
        if(['01010','11111','11111','01110','00100'][r][c]==='1')
          q(pink,(c-2)*(.23+.5*(1-p)),2.64-r*.23+(1-p)*sin(i),.16,.23,.23,.23,t*(1-p));
      }
      break;
    case 'flash':
      offsetX=-.86*(1-arc);offsetY=-.13-.21*reveal;look=-.89*reveal;
      q(teal,0,arm,1,1.14,.72,.54);
      b(blue,0,arm,1.29,.55,.55,.21);
      q(cream,-.35,arm+.45,1,.32,.23,.24);
      star(-.35,arm+.49,1.37,.065+1.36*pulse(t,2.6,.42),white);
      actor.body?.material.uniforms.opening.value.multiplyScalar(1-pulse(t,2.6,.45));break;
    case 'stitch':
      offsetX=-.44-.5*reveal;offsetY=-.19+.37*reveal;propSize=.81;
      arm=.63+.32*reveal;look=-.68;
      q(blue,0,.93,1,1.27,.83,.11);
      for(let i=0;i<9*p;i++)q(cream,-.52+i*.13,1,1.08,.04,.17,.047,0,.61);
      q(ink,-.52+1.1*p,1.23+.25*wave,1.11,.045,.68,.05,0,-.44);
      break;
    case 'race':
      for(let i=0;i<5;i++)b(cream,-.68-(timePhase(t,i)*.95),.29+.09*i,0,.19+.2*timePhase(t,i));
      model.position.x+=k*sin(f)*.48;spine[0]+=k*.18;arm=.57;swing=.23*sin(t*14);break;
    case 'sprout':
      offsetX=.78;offsetY=.08;propSize=.85;look=.87;
      q(brown,0,.7,.99,.63,.49,.61);
      q(leaf,0,1+p*.41,1,.08,.22+.86*p,.08);
      for(const s of [-1,1])b(leaf,s*.22*p,1.12+p*.81,1,.59*p,.25,.34,0,s*.48);break;
    case 'acorn':
      for(let i=0;i<3;i++){
        const x=(i-1)*.59,v=.93+.95*Math.abs(sin(f*1.5+i));
        b(brown,x,v,1,.41,.57,.43);b(yellow,x,v+.21,1,.51,.27,.46);
      }break;
    case 'bees':
      flower(-.61,.99,1,.97);
      for(let i=0;i<2;i++){
        const x=.82*cos(f+i*pi),y=1.76+.46*sin(f+i*pi);
        b(yellow,x,y,.91,.51,.36,.34);b(ink,x,y,.94,.11,.38,.33);
        b(white,x,y+.22,.92,.41,.19+.12*sin(t*34),.36);
      }break;
    case 'echo':
      for(const s of [-1,1])for(let i=1;i<=3;i++)b(blue,s*(.94+.21*i),1.11,0,.09,(.41+.26*i)*(.68+.31*wave),.12);
      arm=1.24;facePose[3]=1+wave;break;
    case 'fan':
      propSize=.86;offsetX=-.71-.45*reveal;offsetY=.19*wave;
      look=-.87;spine[3]+=.21*wave*k;
      for(let i=-4;i<=4;i++){
        const r=i*.24*p;
        q(i%2?leaf:mint,.77*sin(r),.78+.52*cos(r),.99,.31,1.25,.09,0,-r);
      }
      arm=.93;break;
    case 'pages':
      propSize=.84;offsetY=-.07;offsetX=-.58;look=-.68;
      for(let i=0;i<9;i++){
        const a=pi*ease((t-.66-i*.21)/1.2);
        q(i%8?cream:teal,.43*cos(a),.75+.43*sin(a),1,.89,.059,.84,0,a);
      }lookY=-.7;break;
    case 'umbrella':
      q(brown,.61,1.56,.74,.073,1.84,.081);
      for(let j=-4;j<=4;j++)b(j%2?red:cream,.55+j*.31*(.32+.68*p),2.43-.037*j*j,.62,.48,.44,.94);
      drops(3.3);arm=1.14;break;
    case 'bow':
      offsetX=-.43-.46*arc;offsetY=-.19+.24*arc;propSize=.77;
      model.rotation.x+=k*arc*.63;
      flower(.48,.77,1.14,1.1);flower(-.28,.78,.98,.82);lookY=-arc;
      break;
    case 'trail':
      for(let j=0;j<12;j++)b(j%2?cream:blue,-1.22+j*.22,.21+.22*sin(f+j*.62),1,.13+.07*sin(t*5+j));
      spine[0]+=k*.26*look;break;
    case 'roll':
      offsetX=.71;offsetY=.17+.61*arc;look=.8;
      b(0xda8b51,0,.95+.42*arc,1,.98,.98,.43);
      for(let j=0;j<31;j++){const r=j*.013;b(cream,r*sin(j*.41+f),.95+.42*arc+r*cos(j*.41+f),1.22,.1)}
      break;
  }
  const hand=offsetX;
  offsetX=offsetY=0;propSize=1;
  for(const s of [-1,1]){
    const reach=hand*s>0;
    const h=arm+s*swing;
    const u=reach?hand:s*.65;
    const c=monsters[actor.id].colors[1];
    if(Math.abs(u)>.76)b(c,(u+s*.51)*.5,.46+h*.44,.54,.28,.28,.73,0,0,-.3);
    b(c,u,h,.74,.37,.38,.38);
  }
  spine[1]+=k*(.17*wind-.17*hit+.09*reply);
  spine[2]+=k*.18*look;
  spine[3]+=.16*k*sin(5*t-.7);
  facePose[1]=.027*Math.tanh(look)*k;facePose[2]=.024*lookY*k;
  facePose[3]+=k*(hit+.91*reply+.33*wave);
  model.scale.y*=1-.106*wind+.07*hit-.062*reply;
  model.position.y+=.18*hit+.1*reply;
}
function timePhase(t,i){return (t*1.51+i*.2)%1}
const mint=0x96dbb4;
