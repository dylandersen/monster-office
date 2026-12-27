import { starter, item, seatsFor } from './layout.js';
export const levels = ['Café','Loft','Lab','Garden','Roof'];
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
  if(index===2)return compose([
    ['automaton',-5,-7],['printer',10,-8],['printer',18,-8],
    ['shelf',-18,-13],['shelf',-13,-13],['shelf',2,-13],['shelf',7,-13],['shelf',13,-13],['shelf',18,-13],
    ['desk',-17,-7,0,'oak'],['desk',-17,-1,1,'pine'],['desk',-11,1,1,'oak'],
    ['desk',2,-5,0,'petrol'],['desk',3,2,0,'ochre'],['desk',10,1,0,'oak'],['desk',16,1,0,'pine'],
    ['sofa',25,6,0,'ochre'],['table',25,9],['plant',30,5],['console',29,-5],
    ['meeting',-6,9,0,'petrol'],['board',-13,9,2],['board',14,7],['plant',-19,11],
    ['rug',-6,9,0,'ochre'],['rug',24,7,0,'petrol'],['lamp',21,6],
    ['cart',25,-5],['plant',31,-2],['planter',-17,5],['lamp',-12,-7],
    ['sofa',6,9,0,'clay'],['lamp',10,9],['table',6,12],['plant',18,10],['shelf',14,13],
  ],['socket','rivet','lens','quill','spool','pixel','skein']);
  if(index===3)return compose([
    ['lagoon',-3,-2],['plumtree',-16,-9],['plumtree',8,-10],['plumtree',26,-3],
    ['grove',-16,7],['grove',17,-8],['planter',-8,-12],['planter',-3,-12],['planter',2,-12],
    ['sofa',-5,8,0,'sage'],['sofa',12,0,0,'rose'],['sofa',20,2,0,'ivory'],['sofa',25,9,0,'sage'],
    ['ottoman',-15,-2,0,'ochre'],['ottoman',3,9,0,'clay'],['ottoman',8,10,0,'petrol'],
    ['table',12,3],['table',20,5],['table',25,12],['rug',-5,9,0,'rose'],['rug',12,1,0,'sage'],
    ['plant',-21,-2],['plant',7,0],['plant',30,3],['plant',-20,12],['plant',11,12],['plant',16,9],
    ['lamp',-10,8],['lamp',20,10],['lamp',-20,-8],['cart',-5,13,0,'sage'],['cart',-1,13,0,'ivory']
  ],['sprig','fern','velvet','morel','pollen','scoot','nutmeg']);
  if(index===4)return compose([
    ['scope',-10,-7],['booth',9,-9],['plumtree',-18,5],
    ['sofa',-10,2,0,'petrol'],['sofa',-3,3,0,'ochre'],['sofa',14,3,0,'clay'],['sofa',22,4,0,'lilac'],
    ['table',-10,5],['table',-3,6],['table',14,6],['table',22,7],
    ['meeting',26,-3],['ottoman',3,12],['ottoman',7,12,0,'ochre'],['console',16,-9],
    ['rug',7,-1,0,'lilac'],['rug',-10,3,0,'clay'],['cart',-17,-9],['cart',1,-9],
    ['plant',-20,11],['plant',-19,-3],['plant',-4,-11],['plant',21,-9+2],['plant',30,5],['plant',16,11],
    ['planter',-11,11],['planter',-5,11],['planter',22,12],['lamp',-15,1],['lamp',18,4],
  ],['cirrus','kite','halo','glimmer','gale','aurora','nimbus']);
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
  ],['pip','fig',null,null,'miso','sorbet',null,null,'bell','crumb','taffy']);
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
