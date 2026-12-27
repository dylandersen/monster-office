import {monsters} from '../avatar/monsters.js';
import {signature,duration} from './signatures.js';

export const sceneNames=[
  ['Birthday cake','Pass the pastry'],['Round of applause','Paper plane'],
  ['Robot builders','Team photo'],['Firefly circle','Spring bloom'],
  ['Dance break','Shooting stars']
];
export const favorites={birthday:'bell',relay:'crumb',applause:'moss',flight:'orbit',build:'socket',shutter:'lens',
  fireflies:'velvet',bloom:'sprig',dance:'halo',wishes:'cirrus'};
export const themes=[
  ['birthday','relay'],
  ['applause','flight'],
  ['build','shutter'],
  ['fireflies','bloom'],
  ['dance','wishes']
];
const ramp=x=>Math.max(0,Math.min(1,x));
const ease=x=>ramp(x)**2*(3-2*ramp(x));
const {sin,cos,PI}=Math;

// A single clock keeps the passing prop and partners synchronized. Each
// participant supplies its real position, including when furniture moves.
export function ensemble(show){
  let time=0,next=3,round=0,scene,manual,request;
  function reset(){scene=manual=request=null;time=round=0;next=3}
  function cue(id){manual=id;time=0;next=duration+4;scene=null}
  function perform(number){reset();request=number;next=0}
  function replace(old,actor){
    if(!scene)return;
    const i=scene.cast.indexOf(old);
    if(i>=0)scene.cast[i]=actor;
    if(!i)scene.lead=actor;
  }
  function tick(dt,crew,busy,level){
    time+=dt;
    if(manual && time>duration)manual=null;
    if(scene && time>duration)scene=null;
    if(time<next)return;
    const candidates=[...crew.values()].filter(a=>a.model.visible && !busy(a));
    if(!candidates.length){next=time+1;return}
    const performers=candidates.filter(a=>monsters[a.id].trick);
    let lead=(performers.length?performers:candidates)[Math.floor(round/2)%(performers.length||candidates.length)];
    const floor=level>=0?level:lead.level;
    const theme=themes[floor][request??Math.floor(round/2)%2];
    const group=request!=null || round%2===1;
    if(group)lead=candidates.find(a=>a.level===floor && a.id===favorites[theme])??lead;
    const pos=lead.model.position;
    const others=candidates.filter(a=>a!==lead && a.level===lead.level).sort((a,b)=>a.model.position.distanceTo(pos)-b.model.position.distanceTo(pos));
    const cast=[lead,...others.slice(0,4)];
    const action=group && others.length?theme:monsters[lead.id].trick??'birthday';
    request=null;
    const count=!group?1:['flight','relay','build'].includes(action)?2:cast.length;
    scene={lead,cast:cast.slice(0,count),action};round++;time=0;next=8.3;
  }
  function act(actor){
    if(manual===actor.id){
      if(monsters[actor.id].trick)signature(show,actor,time);
      else if(time<4.6)show.party(actor,time);
      return true;
    }
    if(!scene)return;
    const {lead,cast,action}=scene;
    const i=cast.indexOf(actor);
    if(i<0)return;
    const t=time,delayed=t-i*.22;
    const k=ease(t/.66)*ease((duration-t)/.83),p=ease((t-1)/2.43);
    const {model,spine,facePose}=actor;
    const {x,y,z}=model.position;
    const hop=(phase,height)=>{
      const u=ramp(phase/1.21);
      model.scale.y*=1-.14*sin(2*PI*u)*k;
      model.position.y+=height*Math.max(0,sin((u-.23)*4.5))*k;
    };
    const star=(x,y,z,c,w)=>{for(let j=0;j<3;j++)show.box(c,x,y,z,.096*w,.47*w,.1*w,0,j*PI/3+t)};
    if(action==='birthday'){
      if(!i && t<4.6)show.party(actor,t);
      else if(i){hop(delayed-2,.45);spine[2]+=sin(t*8)*k*.17;facePose[3]+=k}
    }else if(action==='applause'){
      const clap=.48+.27*cos(t*13+i);
      for(const s of [-1,1])show.ball(monsters[actor.id].colors[1],x+s*clap,y+.58,z+.85,.42*k);
      hop(delayed-1.5,.31);model.rotation.z+=sin(t*6)*.11*k;
    }else if(action==='relay'||action==='flight'){
      if(i>1)return;
      const a=lead.model.position,b=cast[1].model.position;
      if(!i){
        const arc=sin(PI*p);
        const X=a.x+(b.x-a.x)*p,Y=a.y+(b.y-a.y)*p+1.39+2*arc,Z=a.z+(b.z-a.z)*p+.73;
        if(action==='relay'){
          show.ball(0xe49556,X,Y,Z,.85*k,.24*k,.65*k);
          for(let j=-1;j<=1;j++)show.box(0xffe1a3,X+j*.2,Y+.08,Z,.083*k,.096*k,.56*k,0,.44);
        }else{
          for(const s of [-1,1])show.box(0xffeed6,X,Y,Z+s*.21,1.11*k,.08*k,.51*k,s*.35,.45*cos(PI*p));
        }
      }
      spine[0]+=k*(i?-.16:.16);facePose[2]=.035*sin(PI*p);
      hop(t-(i?3.06:.41),.51);
    }else if(action==='build'){
      if(i>1)return;
      // The mechanic passes a lit power cell to the assembler, who
      // snaps the head on. Both recoil and jump when the eyes come on.
      const a=lead.model.position,b=cast[1].model.position;
      if(!i){
        signature(show,actor,t,'robot');
        const u=ease((t-1.1)/1.62);
        const ox=b.x+(a.x-b.x)*u-.75*u,oz=b.z+(a.z-b.z)*u+.92;
        const oy=b.y+(a.y-b.y)*u+1.24+1.47*sin(PI*u);
        const size=k*(1-ease((t-2.7)/.38));
        show.box(0xffab4b,ox,oy,oz,.42*size,.61*size,.43*size,0,PI*u);
        show.box(0xffeed9,ox,oy+.31,oz,.21*size,.12*size,.23*size);
        if(t>3.3 && t<4.85)star(a.x-.78,a.y+2.22,a.z+.79,sin((t-3.3)*2.02)*.69,0xffdf72);
      }else signature(show,actor,t,'hammer');
      if(t>3.6)hop(t-3.6,.27);
    }else if(action==='shutter'){
      if(!i)signature(show,actor,t,'flash');
      else {model.rotation.z+=k*(i%2?.24:-.23);hop(t-2.08,.29);facePose[3]+=k}
    }else if(action==='dance'){
      model.rotation.z+=sin(5*delayed)*.39*k;
      spine[0]+=.17*k*cos(6*delayed);
      model.position.y+=k*Math.abs(sin(4*delayed))*.41;
      if(!i)signature(show,actor,t,'disco');
    }else if(action==='bloom'){
      signature(show,actor,delayed*duration/(duration-i*.22),i%2?'bees':'sprout');
    }else if(action==='fireflies'||action==='wishes'){
      const wish=action==='wishes';
      for(let j=0;j<4;j++){
        const r=delayed*2.3+j*1.571;
        const lift=wish?3.5*p:.65*sin(r);
        star(x+cos(r)*1.14,y+1.55+lift,z+sin(r)*.94,wish?0xffefc6:0xffff74,k*(.6+.36*sin(r*2)));
      }
      facePose[1]=.024*cos(2.3*delayed);facePose[2]=wish?.031*p:.024*sin(2.3*delayed);
      spine[2]+=.24*k*cos(2.3*delayed);
    }else if(!i)signature(show,actor,t,action);
    else return;
    return true;
  }
  function reserved(index,person){
    return manual===person.id || !!scene?.cast.some(a=>a.index===index);
  }
  return {tick,act,cue,reset,reserved,perform,replace};
}
