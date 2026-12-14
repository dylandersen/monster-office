// node office/sample-breaks.mjs /tmp/takes
// blender -b office/workroom.blend -P office/render-breaks.py -- /tmp/takes
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {starter} from './layout.js';
import {navigation,planTrip,sampleTrip} from './routines.js';
import {reactions} from './reactions.js';

const folder=process.argv[2];
mkdirSync(folder,{recursive:true});
const {items,people}=starter();
const nav=navigation(items);
const cast=people.map(p=>['nori','bloom'].includes(p?.id)?p:null);
const takes=[1,4].map(kind=>{
  const trip=planTrip(items,cast,nav,kind);
  const samples=Array.from({length:72},(_,i)=>sampleTrip(trip,trip.travel-1.6+i/24));
  const image=trip.call+'.webp';
  writeFileSync(join(folder,image),Buffer.from(reactions[trip.call].split(',')[1],'base64'));
  return {name:kind===1?'ask':'music',id:cast[trip.index].id,home:trip.home,
    partner:cast[trip.partner]?.id,image,samples};
});
writeFileSync(join(folder,'takes.json'),JSON.stringify(takes));
