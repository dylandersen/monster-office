// Timed at 30 Hz by sculpt.mjs. Passing props are affine combinations
// of the *actual* start and end seats, even after rearranging the room.
const {sin,cos,PI}=Math, full=2*PI;
const cut=x=>Math.max(0,Math.min(x,1));
const step=x=>cut(x)**2*(3-2*cut(x));
const beat=(t,start,len)=>sin(PI*cut((t-start)/len))**2;
const gold=0xf9b83d,honey=0xffe991,white=0xfff7dd,rose=0xf9938e,ink=0x173641,pine=0x13524d,
  sea=0x60c3b2,ruby=0xd84242,blue=0x4374ae,lime=0xa4d765,lilac=0xa793dd,wood=0x995541;
const colors=[sea,gold,rose,lilac,blue];

export const acts=[
  [['First-class mail','sprocket',2],['A parcel with paws','mallow',3]],
  [['Bubble ballet','scallop',3],['A fish out of focus','inky',2]],
  [['Semaphore','sol',3],['Catch a falling star','nova',2]]
];

export function portPerformance(show,actor,idx,t,span){
  const {model,spine,facePose,index:r}=actor;
  const sign=r===0?1:-1;
  const k=step(t/.56)*step((5.6-t)/.73);
  const lead=r===0, wind=beat(t,.22+r*.14,.74), go=beat(t,.84+r*.14,.62);
  const catchIt=beat(t,2.46+r*.42,.51),rise=beat(t,3.27+r*.22,.91);
  const u=step((t-1.12)/1.89),arc=sin(PI*u);
  let lean=sign*(.19*wind-.22*go-.19*catchIt+.05*rise);
  let joy=go-wind*.3+.9*rise;
  let gaze=arc-.1*wind,head=sign*(.68*.75-u);
  let armL=.75,armR=.75, reach=.62;
  let hop=.39*go+.57*rise, bounce=catchIt-.74*rise;
  const q=(c,x,y,z,w,h=w,d=w,yaw=0,roll=0,tilt=0)=>show.box(c,x,y,z,w*k,h*k,d*k,yaw,roll,tilt);
  const b=(c,x,y,z,w,h=w,d=w,yaw=0,roll=0,tilt=0)=>show.ball(c,x,y,z,w*k,h*k,d*k,yaw,roll,tilt);
  function star(x,y,z,d,c,a){
    for(let i=0;i<3;i++)q(c,x,y,z,d*.36,d,d*.236,0,a+i*PI/3);
    b(honey,x,y,z+d*.132,d*.37);
  }
  function glints(x,y,s,f,c=gold){
    for(let j=0;j<5;j++){
      const a=j*full/5+.7*f+.21;
      const radius=s*(.6+.97*f);
      star(x+radius*cos(a),y+radius*sin(a)-.51*f*f,.69,.283*sin(PI*cut(f)),j%2?white:c,2.81*f+j);
    }
  }
  if(idx===0){
    // Stamp on the downbeat, curl back, send it in one high parabolic arc.
    const press=beat(t,.54,.66),seal=step((t-.83)/.12);
    if(lead){
      const x=span*u-.86+.15*arc,y=1.28+2.25*arc-.14*press+.13*catchIt;
      const twist=.03+.91*arc;
      q(white,x,y,.971,1.15,.798,.123,twist);
      for(const s of [-1,1]){
        q(gold,x+s*.228*cos(twist),y+.212,1.047-s*.228*sin(twist),.636,.06,.061,twist,s*.55);
      }
      b(ruby,x,y+.036,1.059,.24*seal,.24*seal,.127*seal);
      const a=1-step((t-1.18)/.35);
      q(wood,-.86,2.59-.774*press,.983,.68*a,.19*a,.68*a);
      b(ruby,-.86,2.876-.774*press,.983,.45*a,.474*a,.45*a);
      armL=1.13+.51*go;armR=1.77-.58*press;lean+=press*.17;
      glints(-.86,1.39,.61,cut((t-.85)/.69));
    }else{
      gaze=arc+.2;head=-1+u*.62;armL=.73+.63*u;armR=.62+rise;
      hop=go*.13+.44*rise;
      glints(-.86,1.413,.87,cut((t-3.03)/1.01),rose);
    }
  }else if(idx===1){
    // The lid bucks twice. A tiny paper puppy pops out in a shower of confetti.
    const pop=step((t-2.03)/.58),shake=(beat(t,.54,.53)+beat(t,1.41,.51))*.144;
    const bark=beat(t,2.93,.44)+beat(t,3.55,.44);
    if(lead){
      const x=-1.154+shake*sin(t*25),y=1.11+shake;
      q(ruby,x,y,.851,1.323,.891,.842);
      q(honey,x,y,1.281,.208,.901,.064);
      q(rose,x-.743*pop,y+.532+.91*sin(pop*PI)+.93*pop,.82,1.421,.25,1.013,0,1.52*pop);
      const faceY=y+.23+.791*pop+.28*bark;
      b(white,x,faceY,.854,.961*pop,.94*pop,.825*pop);
      for(const s of [-1,1]){
        b(wood,x+.444*s,faceY+.021+bark*.213,.899,.254*pop,.67*pop,.431*pop,0,s*(.37+.32*bark));
        b(ink,x+.199*s,faceY+.107,1.223,.124*pop);
      }
      b(ink,x,faceY-.054,1.297,.165*pop);
      b(rose,x,faceY-.23,1.262,.122*pop,.179*pop,.089*pop);
      glints(-1.048,2.222,1.12,cut((t-2.17)/1.06));
      armL=.729+.41*shake+.26*pop;
    }else{
      const cheers=beat(t,2.31+r*.15,.72)+beat(t,3.31+r*.15,.72);
      hop=cheers*.71; armL=armR=.877+.877*cheers;
      lean=.155*cheers;head=-1;
      glints(0,2.215,.96,cut((t-2.82-r*.29)/1.12),colors[r]);
    }
    gaze=.45*pop-.17;joy=pop+shake;
  }else if(idx===2){
    const seq=t-r*.3,swirl=step((seq-.61)/2.79),lift=step((seq-.31)/1.21);
    const hit=beat(seq,3.58,.525);
    const wand=.836+.31*lift,y=.714+lift+.154*sin(seq*5);
    q(pine,wand,y-.176,.9,.086,.776,.106,0,-.11);
    for(let i=0;i<10;i++)b(sea,wand+.259*cos(i*.6283),y+.403+.259*sin(i*.6283),.9,.174);
    for(let j=0;j<3;j++){
      const p=step((seq-.99-j*.33)/2.31),angle=p*3.64+j*.71;
      const w=(.24+j*.08)*sin(p*PI)**.51;
      const x=.95+1.34*sin(angle)*p-1.39*p;
      const h=1.94+p*2.02+.18*j+.17*cos(9*p);
      for(let a=0;a<13;a++){
        const f=full*a/13;
        b(a%3?colors[(r+j)%5]:white,x+cos(f)*w,h+sin(f)*w,.56,.337*w);
      }
      b(white,x-.42*w,h+.54*w,.608,.422*w);
    }
    armR=y;armL=.754-.26*swirl;head=1-swirl*1.44;gaze=lift;
    lean=-.173+.42*swirl+.23*hit;
    hop=.29*hit;joy=.89*swirl-hit;
    glints(-.441,3.215,.75,cut((seq-3.421)/.82),sea);
  }else if(idx===3){
    const flash=beat(t,2.371,.414),snap=beat(t,2.31,.52),startled=beat(t,2.54,.79);
    if(lead){
      const h=1.06+.722*step((t-.811)/.714)-.41*step((t-3.2)/.45)+.08*snap,x=.911;
      q(pine,x,h,1.111,1.207,.75,.46);
      q(rose,x-.26,h+.39,1.114,.245,.132,.213);
      b(gold,x,h,1.41,.582,.582,.231);
      b(ink,x,h,1.521,.433,.433,.113);
      q(white,x+.38,h+.28,1.41,.249,.158,.092);
      star(x+.38,h+.28,1.659,1.95*flash,white,.36*t);
      const print=step((t-3.28)/.81);
      q(white,x,h-.56*print,.97,1.121*print,1.274*print,.077);
      q(sea,x,h-.47*print,1.015,.91*print,.91*print,.062);
      b(gold,x,h-.444*print,1.101,.52*print,.315*print,.123);
      gaze=.49-print;armR=h;armL=1.107+.494*print;
      hop=.154*snap;lean=-.14+.17*snap;
    }else{
      const fly=step((t-.643)/2.573),a=sin(PI*fly);
      const x=-1.283+.423*sin(t*3.4),y=.96+a*1.31+.96*startled;
      b(gold,x,y,.76,1.138,.699,.592,0,-.19+.43*startled);
      for(const s of [-1,1])b(ruby,x-.641,y+.112*s,.721,.411,.181,.161,0,-s*.771);
      b(ink,x+.255,y+.068,.997,.136);
      b(white,x-.062,y,.739,.201,.721,.611);
      head=-.6;hop=.73*startled;joy=fly-1.4*startled;gaze=a+.3*startled;
      glints(-1.212,2.22,.76,cut((t-2.63)/.79));
    }
  }else if(idx===4){
    const seq=t-r*.237,signal=step((seq-.59)/.53)-step((seq-3.58)/.69);
    const switchAt=step((seq-1.51)/.39)-step((seq-2.452)/.424);
    for(const s of [-1,1]){
      const a=-.66+signal*(1.16+(.51-.92*switchAt)*s);
      const x=s*.75,y=1.03+signal*.42;
      const X=x+s*.91*cos(a),Y=y+.91*sin(a);
      q(wood,(x+X)*.5,(y+Y)*.5,.682,1.33,.083,.095,0,s*a);
      q(s<0?ruby:blue,X,Y,.682,.576,.894,.082,sin(t*6)*.283,s*a);
      q(white,X,Y,.741,.593,.171,.086,sin(t*6)*.283,s*a);
      if(s===1)armR=y;else armL=y;
    }
    lean=signal*.179*(1-2*switchAt);hop=.341*(beat(seq,.69,.49)+beat(seq,2.46,.48));
    gaze=signal*.71;head=.82-1.64*switchAt;joy=signal;reach=.75;
  }else{
    const take=step((t-.658)/2.511),flight=sin(PI*take);
    if(lead){
      for(let j=0;j<4;j++){
        const p=step((t-.71-j*.069)/2.44),height=1.544+sin(PI*p)*2.021;
        star(.981-.076*j+p*span,height,.667,.991-j*.264,j===0?gold:colors[j],p*6.78);
      }
      armR=.828+.8*go;head=1.041;
    }else{
      const opening=step((t-1.882)/.86);
      q(pine,.917,.83,.681,.983,.688,.681);
      q(honey,.917,1.17,.681,1.121,.142,.829);
      q(ruby,1.34+.16*opening,1.37+.342*opening,.681,1.09,.189,.768,0,-1.351*opening);
      armR=.964+.25*take;head=-.54+take;
      glints(.86,1.472,1.211,cut((t-3.12)/1.079));
      bounce=beat(t,3.15,.53);
    }
    gaze=.167+flight*.92;joy=.92*take;
    hop=(lead?.53*go:.65*beat(t,3.54,.69));
  }
  model.position.y+=hop*k;
  model.rotation.z+=lean*k*.61;
  model.rotation.x+=.137*k*(wind+catchIt);
  model.scale.y+=k*(-.121*bounce-.087*wind+.123*hop);
  spine[0]+=k*lean;spine[1]+=k*(wind-go)*.25;
  spine[2]+=k*head*.299;spine[3]+=k*(wind*.49-go*.52+.117*sin(t*6));
  facePose[1]+=k*head*.058;facePose[2]+=k*gaze*.045;facePose[3]+=k*joy;
  for(const s of [-1,1]){
    const y=s===1?armR:armL;
    b(0xffe6ab,s*reach,y+.46*hop,.706,.367,.353,.442);
  }
  return actor;
}

export function bakeActing(choreography,player){
  return acts.map((row,i)=>row.map(([name,lead,count],n)=>{
    for(let role=0;role<count;role++)choreography('duet'+(5+i)+'-'+n+'-'+role,
      (show,t,span)=>portPerformance(show,player(lead,i+5,role),i*2+n,t,span));
    return {name,lead,count};
  }));
}
