import { starter, item, seatsFor } from './layout.js';
export const levels = ['Café','Loft'];
export const pitch = 13.2;
export const landing = {x:31,z:10};
export const cab = {x:35.4,z:10};
function compose(list, cast) {
  const items=list.map(([type,x,z,turn,color],i)=>item(type,x,z,turn,color,i+1));
  const people=seatsFor(items).map((_,i)=>cast[i]?{id:cast[i],state:['idle','reading','celebrating','listening','thinking','working'][i%6]}:null);
  return {items,people};
}
export function floorRoom(index) {
  if(index===1)return starter();
  return compose([
    ['patisserie',-3,-9],
    ['sofa',-14,-8,0,'clay'],['sofa',-14,1,4,'pine'],
    ['sofa',7,-7,0,'petrol'],['sofa',7,2,4,'clay'],
    ['sofa',-4,10,0,'ochre'],['sofa',16,9,0,'pine'],
    ['table',-14,-3.5],['table',7,-2.5],['table',-4,13],['table',16,12],
    ['rug',-14,-3.5,0,'ochre'],['rug',7,-2.5,0,'sage'],['rug',16,11,0,'rose'],
    ['cart',15,-10,0,'clay'],['cart',19,-10],['grove',-15,10],
    ['shelf',-17,-13],['shelf',-12,-13],['plant',-20,-8],['plant',12,-7],
    ['plant',-20,2],['lamp',-10,1],['lamp',3,-7],['lamp',21,9],
    ['planter',-6,4],['planter',-1,4],['planter',4,6],['console',28,-6],
    ['meeting',26,1,0,'clay'],['plant',31,-6],['board',17,1],['ottoman',-9,11],
  ],['pip','fig','mallow','taffy','miso','sorbet','crumb']);
}

export function building(loft) {
  const used=new Set(loft.people.filter(Boolean).map(p=>p.id));
  return levels.map((_,i)=>{
    if(i===1)return loft;
    const room=floorRoom(i);
    room.people=room.people.map(p=>p && !used.has(p.id)?p:null);
    return room;
  });
}
export function restore(value,loft,valid){
  if(value?.version===6 && Array.isArray(value.rooms) && value.rooms.length===levels.length && value.rooms.every(valid))
    return value.rooms;
  return building(valid(value)?value:loft);
}
