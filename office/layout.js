// One unit grid in world space. Each footprint encloses the entire assembly
// including pulled-out chairs. The shell and wall-mounted fixtures stay fixed.
// Enlarge the architectural envelope and the spacing between groups only.
export const floorScale=1.56;
export const originalScale=1.10;
export const bounds={x:14.6*floorScale,z:9.55*floorScale,terrace:21.05*floorScale,returnZ:-5.66*floorScale};
export const palette = {
  oak:0xd5a069, walnut:0x956047, ivory:0xf0e5d0, clay:0xc2654b,
  ochre:0xdca24a, pine:0x215450, sage:0x80a38c, petrol:0x407086,
  ink:0x374355, lilac:0x9685ab, rose:0xcd8887, moss:0x899556,
  cherry:0xf33e52, tangerine:0xff7826, sunflower:0xffcf19, lagoon:0x06c995, cobalt:0x3069ff, violet:0x9c46f7,
};
export const colors = Object.values(palette);
export const catalog = {
  automaton:['Assembly stand',8.7,6.9,8.3,'pine'],
  printer:['3D printer',5.7,4.5,4.95,'pine'],
  lagoon:['Lily pool',15.3,11.2,1.18,'sage'],
  plumtree:['Flowering plum',6.5,6.5,7.8,'rose'],
  scope:['Observatory',9.2,7.1,7.9,'ochre'],
  booth:['DJ booth',7.7,3.5,2.74,'pine'],
  patisserie:['Pastry counter',10.4,4.5,3.96,'pine'],
  desk:    ['Workstation',3.96,3.52,1.16,'oak'],
  sofa:    ['Sofa',5.48,2.78,1,'clay'],
  plant:   ['Floor plant',2,2,1.54,'ivory'],
  grove:   ['Juniper bonsai',5.1,5.1,2.3,'walnut'],
  lamp:    ['Floor lamp',1.46,1.46,2.1,'ochre'],
  shelf:   ['Bookshelf',3.9,1.19,1.1,'walnut'],
  table:   ['Coffee table',2.65,1.64,.57,'oak'],
  meeting: ['Meeting table',6.6,5,1,'pine'],
  planter: ['Divider',3.85,1.24,1,'sage'],
  cart:    ['Espresso bar',3.5,1.62,1.25,'pine'],
  board:   ['Whiteboard',3.9,1.42,1.62,'ink'],
  ottoman: ['Ottoman',2.18,2.18,.6,'petrol'],
  console: ['Record console',3.65,1.25,1,'walnut'],
  rug:     ['Woven rug',7.06,6.24,.02,'sage'],
};
export const options={
  desk:['Task lamp','Sketchbook','Desk plant','Minimal'],
  shelf:['Compute nodes','Robot prototype'],
  cart:['Espresso machine','Tea service'],
  plant:['Bird of paradise','Jade plant'],
};
export function detail(o) {
  if(o.style!=null)return o.style;
  if(o.type==='desk')return [2,1,0][o.id%3];
  if(o.type==='plant')return o.id%3===0?1:0;
  if(o.type==='cart')return o.id===19?1:0;
  if(o.type==='shelf')return o.id%2;
}
export const states = ['idle','listening','thinking','reading','working','waiting','celebrating'];
export const defaults = [
  ['desk',-3.35,-4.8,0,'oak'], ['desk',.7,-4.8,0,'oak'],
  ['desk',5.65,-3.67,1,'walnut'], ['desk',-3.35,.1,1,'walnut'],
  ['desk',1.72,.12,0,'ivory'], ['desk',6.45,1.22,1,'walnut'],
  ['sofa',-10.45,-4.26,1,'clay'],
  ['desk',-1.64,5.44,0,'oak'], ['desk',2.42,5.44,0,'oak'],
  ['sofa',17.38,4.05,0,'pine'],
  ['meeting',-9.75,4.25,0,'pine'], ['board',-13.82,3.37,2,'walnut'],
  ['table',-9.25,-1.25,0,'walnut'], ['lamp',-13.75,-1.75,0,'ochre'],
  ['console',-10.25,-8,0,'walnut'], ['shelf',-5.24,-8.55,0,'pine'],
  ['shelf',-1.25,-8.55,0,'walnut'], ['cart',10,-8.39,0,'pine'],
  ['cart',6.35,-8.39,0,'walnut'], ['plant',13.21,-8.1,0,'clay'],
  ['plant',-13.42,-8.15,0,'ivory'], ['plant',-5.23,7.86,0,'pine'],
  ['plant',-13.34,8.16,0,'sage'], ['planter',-.28,2.83,0,'pine'],
  ['planter',17.3,1.89,0,'oak'], ['table',17.15,6.61,0,'oak'],
  ['ottoman',14.07,7.3,0,'ochre'], ['lamp',20,6.22,0,'ink'],
  ['plant',19.92,8.3,0,'ivory'], ['plant',2.72,-8.19,0,'ivory'],
  ['plant',-6.5,-2.75,0,'ochre'],
  ['grove',12.85,-2.12,0,'walnut'],
  ['plant',19.77,-4.51,0,'sage'], ['plant',17.6,-4.5,0,'clay'],
  ['rug',-9.94,4.83,0,'petrol'], ['rug',17.14,5.76,0,'clay'], ['rug',-10.41,-3.82,0,'oak'],
];
export function item(type,x,z,turn=0,finish=catalog[type][4],id=0) {
  return {type,x,z,turn,finish,id};
}
// Keep the original furniture IDs and seat order stable for saved teams.
const wings = [
  ...[-17,-11,-5,1,7,13].map((x,i)=>['desk',x,-12.8,0,i%2?'oak':'ivory']),
  ...[-6,0,6].map(z=>['desk',-19.35,z,1,'walnut']),
  ...[-5,1,7].map(z=>['desk',26.8,z,0,'ivory']),
  ['plant',-21,-12,0,'clay'],['plant',-20,11,0,'pine'],
  ['shelf',19,-13.8,0,'pine'],['board',21.6,-10.8,6,'walnut'],
  ['lamp',30.7,-6,0,'ochre'],['plant',31,6,0,'clay'],
  ['shelf',31.7,0,6,'walnut'],['planter',23.5,1,2,'sage'],
  ['rug',-10.7,11.65,0,'sage'],['sofa',-10.7,10.35,0,'sage'],
  ['table',-10.7,13.2,0,'oak'],['lamp',-14.7,11.4,0,'ochre'],
  ['rug',6,11.55,0,'ochre'],['sofa',6,10.4,0,'walnut'],
  ['table',6,13.3,0,'walnut'],['plant',10.8,12,0,'ivory'],
  ['planter',-2,11.75,0,'pine'],['plant',30.4,12.3,0,'ochre'],
  ['cart',25.65,12.75,0,'pine'],['cart',21.7,12.75,0,'walnut'],
];
export function expandOffice(room) {
  const items=room.items.slice(), people=room.people.slice();
  let id=Math.max(0,...items.map(o=>o.id));
  for(const args of wings) {
    const obj=item(...args,++id);
    if(!fits(obj,items)) continue;
    items.push(obj);
    people.push(...seatsFor([obj]).map(()=>null));
  }
  return {items,people};
}
export function starter() {
  const items = defaults.map(([type,x,z,t,c],i)=>item(type,+(x*originalScale).toFixed(3),+(z*originalScale).toFixed(3),t,c,i+1));
  const people = ['moss','orbit','boba','nori',null,'bloom','flit',null,'pinch','ripple','dumpling',null].map((id,i)=>
    id ? {id,state:['working','thinking','reading','working','','listening','thinking','','celebrating','working','waiting'][i]} : null);
  people.push({id:'pebble',state:'listening'},null,{id:'lumen',state:'celebrating'},null,
    {id:'wisp',state:'reading'},null,null);
  return expandOffice({items,people});
}
// Re-seat the present team. Preserve an occupant's seat whenever it belongs
// to the new group and leave spare seats in the least relevant zones.
export function stageTeam(seats,people,scene) {
  const team=people.filter(Boolean);
  const rank=seat=>{
    if (scene==='focus') return seat.desk?0:seat.meeting?2:1;
    if (scene==='standup') return seat.meeting?0:seat.desk?1:2;
    return seat.desk?2:seat.meeting?1:0;
  };
  const slots=seats.map((s,i)=>i).sort((a,b)=>rank(seats[a])-rank(seats[b]) ||
    Number(!!people[b])-Number(!!people[a])).slice(0,team.length);
  const moving=people.filter((p,i)=>p && !slots.includes(i));
  const next=seats.map(()=>null);
  slots.forEach((slot,i)=>{
    const {id}=people[slot] ?? moving.shift();
    let state;
    if (scene==='focus') state=seats[slot].desk?['working','thinking','working','reading'][i%4]:'reading';
    else if (scene==='standup') state=i===0?'celebrating':i%4===0?'thinking':'listening';
    else state=['celebrating','idle','celebrating','waiting'][i%4];
    next[slot]={id,state};
  });
  return next;
}
export function local(obj,x,z) {
  const yaw=obj.turn*Math.PI/4;
  return {x:obj.x+x*Math.cos(yaw)+z*Math.sin(yaw),z:obj.z+z*Math.cos(yaw)-x*Math.sin(yaw),yaw};
}
export function seatsFor(items,people=[]) {
  let desk=0, couch=0;
  const seats=[];
  for (const obj of items) {
    if (obj.type==='desk') seats.push({...local(obj,0,-.28),name:'Desk '+(++desk),y:1.025,desk:true,owner:obj.id});
    if (obj.type==='meeting') {
      for (const side of [-1,1]) for(let i=-1;i<=1;i++){
        const pt=local(obj,i*1.81,side*1.79);
        seats.push({...pt,yaw:pt.yaw+(side===1?Math.PI:0),name:'Meeting · '+(i+(side===1?5:2)),y:.86,meeting:true,owner:obj.id});
      }
    }
    if (obj.type==='ottoman') seats.push({...local(obj,0,0),name:'Ottoman',y:.933,owner:obj.id});
    if (obj.type==='sofa') {
      couch++;
      for(const sign of [-1,1]) seats.push({...local(obj,sign*1.16,.28),name:'Sofa '+couch+(sign<0?' · L':' · R'),y:.79,owner:obj.id});
    }
  }
  // Overflow in custom layouts stays on the floor, outside the seat count.
  for(const person of people) if(person?.spot) {
    const {x,z}=person.spot;
    seats.push({x,z,y:0,yaw:0,name:'On the floor',standing:true,owner:person.id});
  }
  return seats;
}
export function footprint(obj) {
  const [,w,d]=catalog[obj.type];
  return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,z])=>local(obj,x*w/2,z*d/2));
}
function overlaps(a,b) {
  for(const poly of [a,b]) for(let i=0;i<2;i++) {
    const axisX=poly[i].x-poly[i+1].x, axisZ=poly[i].z-poly[i+1].z;
    const dot=p=>axisX*p.x+axisZ*p.z;
    const A=a.map(dot), B=b.map(dot);
    if(Math.max(...A)<=Math.min(...B)+.001 || Math.max(...B)<=Math.min(...A)+.001) return false;
  }
  return true;
}
export function fits(obj,items) {
  const shape=footprint(obj);
  if (shape.some(p=>p.x < -bounds.x || p.x>bounds.terrace || Math.abs(p.z)>bounds.z)) return false;
  if(overlaps(shape,[{x:bounds.x,z:-bounds.z},{x:bounds.terrace,z:-bounds.z},{x:bounds.terrace,z:bounds.returnZ},{x:bounds.x,z:bounds.returnZ}]))return false;
  // Rugs occupy the floor independently of furniture placed on top of them.
  return !items.some(o=>o.id!==obj.id && (o.type==='rug')===(obj.type==='rug') && overlaps(shape,footprint(o)));
}
export function placeNear(obj,items,point=obj,rings=75) {
  const next={...obj};
  for(let r=0;r<rings;r++) for(let i=0;i<=r*6;i++) {
    const a=i/(6*r+1)*Math.PI*2;
    next.x=Math.round((point.x+Math.sin(a)*r*.45)*4)/4;
    next.z=Math.round((point.z+Math.cos(a)*r*.45)*4)/4;
    if(fits(next,items))return next;
  }
}
export function valid(room,monsters) {
  if(!room || typeof room!=='object')return false;
  const {items,people}=room;
  return Array.isArray(items) && items.every(o=>o && Number.isSafeInteger(o.id)&&o.id>0&&o.id<Number.MAX_SAFE_INTEGER&&
    typeof o.type==='string'&&Object.hasOwn(catalog,o.type)&&
    (o.style==null||(Number.isInteger(o.style)&&o.style>=0&&o.style<options[o.type]?.length))&&
    Number.isFinite(o.x)&&Number.isFinite(o.z)&&Number.isInteger(o.turn)&&o.turn>=0&&o.turn<8&&
    typeof o.finish==='string'&&Object.hasOwn(palette,o.finish)) && new Set(items.map(o=>o.id)).size===items.length &&
    items.every(o=>fits(o,items)) &&
    Array.isArray(people) && people.length===seatsFor(items,people).length &&
    people.every((p,i)=>!p?.spot || (i>=people.length-people.filter(v=>v?.spot).length &&
      Number.isFinite(p.spot.x) && Number.isFinite(p.spot.z) &&
      p.spot.x>=-bounds.x && p.spot.x<=bounds.terrace && Math.abs(p.spot.z)<=bounds.z)) &&
    people.every(p=>p===null||(p && typeof p.id==='string'&&Object.hasOwn(monsters,p.id)&&states.includes(p.state))) &&
    new Set(people.filter(Boolean).map(p=>p.id)).size===people.filter(Boolean).length;
}
export function illustratedPositions(width,height,seats) {
  const cols=Math.max(1,Math.ceil(Math.sqrt(seats.length*width/Math.max(height,1))));
  const rows=Math.ceil(seats.length/cols);
  const step=Math.min(width/cols,height/rows);
  return seats.map((_,i)=>{
    const x=width/2+step*(i%cols-(cols-1)/2), y=height/2+step*(Math.floor(i/cols)-(rows-1)/2-.06);
    return {x,y,dx:x,dy:y+step*.26,unit:step*.48};
  });
}
