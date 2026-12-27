import {detail} from './layout.js';
const cream=0xfff0ca,mint=0x92e9cf,teal=0x194c49,ink=0x253643,brass=0xf6b04a,red=0xe85f45;
const pi=Math.PI;
// Build the transforms once. All moving fixtures share the actors' two prop batches.
export function fixtures(items,altitude=0) {
  return items.filter(o=>['console','booth','automaton','printer','lagoon','cart','patisserie','plumtree','lamp','scope'].includes(o.type)).map(o=>{
    const a=o.turn*pi/4,c=Math.cos(a),s=Math.sin(a);
    let show;
    function put(shape,color,u,v,w,x,y=x,z=x,turn=0,roll=0,tilt=0){
      shape(color,o.x+u*c+w*s,v+altitude,o.z+w*c-u*s,x,y,z,a+turn,roll,tilt);
    }
    const ball=(...xs)=>put(show.ball,...xs),box=(...xs)=>put(show.box,...xs);
    function steam(x,y,z,t){
      for(let i=0;i<6;i++){
        const phase=(t*.67+i/6)%1;
        const w=.115*Math.sin(phase*pi);
        ball(0xfff7e3,x+.066*Math.sin(phase*7+t*2),y+phase*.86,z,w,w*1.55,w);
      }
    }
    function record(x,y,z,t,r){
      for(let i=0;i<3;i++){
        const a=t+i*.31;
        ball(i===0?cream:brass,x+r*Math.sin(a),y,z+r*Math.cos(a),r*.17,.021,r*.25,a);
      }
    }
    return (batch,time,night,carried)=>{
      if(carried===o.id)return;
      show=batch;
      const t=time+o.id*15.91;
      switch(o.type){
        case 'console':record(-.16,1.388,0,t*3.4,.33);break;
        case 'booth':
          record(-2,2.625,0,t*3,.82);record(2,2.625,0,-t*3,.82);
          for(let i=0;i<9;i++){
            const h=.27+Math.sin(5*t+i*.67)**2;
            box(i%3===0?red:i%2?brass:mint,(i-4)*.207,.45+h/2,1.6,.127,h,.085);
          }
          break;
        case 'lamp':
          if(night>.1)ball(0xffda81,0,2.07,0,.52,.47,.52);
          break;
        case 'scope':
          for(let i=0;i<5;i++)ball(i<2?cream:mint,2.9+i*.08,7.1+i*.12,.2+i*.12,.09+.048*Math.sin(t*4+i));
          break;
        case 'cart':if(!detail(o))steam(.4,1.93,.52,t);break;
        case 'patisserie':steam(-.23,7.76,-.48,t);steam(.23,7.76,-.43,t+.5);break;
        case 'automaton':{
          ball(Math.sin(t*4)>0?0xffdd73:red,0,8,0,.7);
          for(const s of [-1,1])ball(ink,1.04*s+.104*Math.sin(t*2),5.92+.09*Math.cos(t*2),1.68,.245,.4,.12);
          break;
        }
        case 'printer':{
          const x=.73*Math.sin(2*t),z=.73*Math.cos(2*t);
          box(ink,0,3.78,z,4.66,.14,.16);
          box(brass,x,3.64,z,1.03,.86,.92);
          box(teal,x,3.21,z,.71,.33,.66);
          box(ink,x,2.72,z,.26,.74,.27);
          ball(cream,x,2.37,z,.21);
          for(let i=0;i<4;i++)box(i<Math.floor(t*3)%5?mint:teal,-1.55+i*.44,.62,2.28,.36,.28,.035);
          break;
        }
        case 'plumtree':
          for(let i=0;i<6;i++){
            const u=(t*.14+i/6)%1;
            ball(i%2?0xffc5c8:0xff9ab0,2.15*Math.sin(i*4.2)+u*Math.sin(6*u+i),.13+(1-u)*5,2.15*Math.cos(i*4.2)+.9*u,.15,.06,.24,t,i+t);
          }
          break;
        case 'lagoon':{
          for(let j=0;j<3;j++){
            const a=t*.53+j*2.1,x=4.53*Math.sin(a),z=2.84*Math.cos(a);
            const turn=Math.atan2(4.53*Math.cos(a),-2.84*Math.sin(a));
            const color=j===0?red:j===1?brass:cream;
            ball(color,x,1.11,z,.45,.23,1.12,turn);
            ball(j===2?red:cream,x,1.19,z,.33,.11,.27,turn);
            ball(color,x-.63*Math.sin(turn),1.14,z-.63*Math.cos(turn),.48,.14,.36,turn+Math.sin(t*7)*.45);
          }
          for(let i=0;i<28;i++){
            const x=Math.sin(i*13.51)*5.72,z=Math.cos(i*11)*2.14;
            ball(i%3?0xa8ece2:mint,x+.24*Math.cos(t+i),1.137,z,.33+.21*Math.sin(3*t+i),.017,.086);
          }
          break;
        }
      }
    };
  });
}
