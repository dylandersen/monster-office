import { monsterList, monsters } from '../avatar/index.js';
import { item, catalog, palette, seatsFor, starter, illustratedPositions, footprint, fits, valid, placeNear, stageTeam, options, detail, originalScale, expandOffice } from './layout.js';
import { picker } from './picker.js';
import { supportAt } from './drop.js';
import { thumbnails as original } from './thumbnails.js';
import { extras } from './headquarters-thumbs.js';
const thumbnails={...original,...extras};

import {levels,restore,floorRoom} from './floors.js';
import {sound,effect} from './sound.js';
const $ = id => document.getElementById(id);
const icons = {
  time:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
  weather:'M6 16a4 4 0 0 1 0-8A6 6 0 0 1 18 9a3.5 3.5 0 1 1 0 7H6M9 19l-1 2m6-2-1 2',
  sound:'M3 9h4l6-5v16l-6-5H3ZM17 9q3 3 0 6M20 6q5 6 0 12',
  cheer:'M12 3l3 6 6 1-4.6 4.6 1 6.4-5.4-3-5.4 3 1-6.4L3 10l6-1z',
  photo:'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
  chevron:'M6 9l6 6 6-6', check:'M5 12l4 4L19 6',
  working:'M4 5h16v12H4zM2 20h20M8 10l2 2-2 2m5 0h3',
  thinking:'M9 17c0-3-4-3-4-8a7 7 0 0 1 14 0c0 5-4 5-4 8zM10 21h4M12 17v-5m-2-2 2 2 2-2',
  listening:'M3 15v-3a9 9 0 0 1 18 0v3M3 13h4v7H5a2 2 0 0 1-2-2zm18 0h-4v7h2a2 2 0 0 0 2-2z',
  reading:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  waiting:'M5 3h14M5 21h14M7 3v4q0 2 5 5-5 3-5 5v4m10-18v4q0 2-5 5 5 3 5 5v4',
  celebrating:'M3 21 7 8l9 9zM6 13l5 5M12 8l1-5m3 7 4-4m-2 7 4-1M6 4h.1M20 19h.1',
  idle:'M20 15A9 9 0 0 1 9 4a9 9 0 1 0 11 11Z',
  look:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M7 10h6m-3-3v6',
  move:'M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3m14-6 3 3-3 3',
  remove:'M11 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM1 20v-1a6 5 0 0 1 12 0v1M15 11h7',
  rotate:'M20 9a8.5 8.5 0 1 0 0 7M20 3v6h-6',
  copy:'M9 9h12v12H9zM5 15H3V3h12v2',
  delete:'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7',

  pause: 'M8 5v14M16 5v14', play: 'M6 4v16l13-8z',
  undo: 'M9 4L4 9l5 5M4 9h10a6 6 0 0 1 0 12h-4',
  plus: 'M12 5v14M5 12h14', minus: 'M5 12h14', close: 'M5 5l14 14M19 5 5 19',
  expand: 'M4 10V4h6M14 4h6v6M20 14v6h-6M10 20H4v-6',
  shrink: 'M10 4v6H4M20 10h-6V4M14 20v-6h6M4 14h6v6',
  fit: 'M8 4H4v4m12-4h4v4M4 16v4h4m8 0h4v-4M9 9h6v6H9z',
  left: 'M6 6 2 10l4 4M2 10c1-3 8-4 13-3 9 1 9 10 0 11h-4',
  right: 'M18 6l4 4-4 4m4-4C21 7 14 6 9 7c-9 1-9 10 0 11h4',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6',
  redo:'M15 4l5 5-5 5M20 9H10a6 6 0 0 0 0 12h4',
  labels:'M3 4h18v13H11l-6 4v-4H3zM7 9h10M7 13h5',
  swap: 'M4 8h16l-4-4m4 12H4l4 4',
};
function icon(name) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
}
for (const el of document.querySelectorAll('[data-icon]')) el.innerHTML = icon(el.dataset.icon);

for(const button of document.querySelectorAll('.poses button,.moves button')) {
  button.insertAdjacentHTML('afterbegin',icon(button.dataset.state||button.id));
}
import {journey} from './transit.js';
import {sceneNames} from './ensemble.js';
const syncTour=picker($('tour'),icon);
const syncDetails=picker($('details'),icon);
const syncTeam=picker($('team'),icon);

const store='monster-office.room.v5';
const undo=[], redo=[];
const preference=matchMedia('(prefers-reduced-motion: reduce)');
let paused=preference.matches;
let room=starter();
try {
  const saved=JSON.parse(localStorage.getItem(store));
  const previousLoft=!saved && JSON.parse(localStorage.getItem('monster-office.room.v4'));
  if(saved && valid(saved,monsters)) room=saved;
  else if(valid(previousLoft,monsters)) room=expandOffice(previousLoft);
  else if(!saved) {
    const previous=JSON.parse(localStorage.getItem('monster-office.room.v3'));
    const old=JSON.parse(localStorage.getItem('monster-office.room.v1'));
    if(valid(previous,monsters)) {
      // Keep the previous save intact. Spread its centers, never the objects.
      const items=previous.items.map(o=>({...o,x:+(o.x*originalScale).toFixed(4),z:+(o.z*originalScale).toFixed(4)}));
      const expanded={items,people:previous.people};
      room=expandOffice(valid(expanded,monsters)?expanded:previous);
    } else if(Array.isArray(old) && old.length===8) {
      const migrated={items:room.items,people:room.people.map((_,i)=>old[i]??null)};
      if(valid(migrated,monsters)) room=migrated;
    }
  }
} catch { /* The application also works from a file without browser storage. */ }
const archive='monster-office.hq.v6';
let data;
try {data=JSON.parse(localStorage.getItem(archive))} catch {}
let rooms=restore(data,room,r=>valid(r,monsters)),currentFloor=1;
room=rooms[currentFloor];
const query=new URLSearchParams(window.location.search);
const floorButtons=['HQ',...levels].map((title,i)=>{
  const button=document.createElement('button');
  button.textContent=title;
  button.title=title+' ('+i+')';
  button.setAttribute('aria-pressed',String(i===2));
  button.onclick=()=>switchFloor(i-1);
  $('floors').append(button);
  return button;
});
function persist(){
  try {
    localStorage.setItem(archive,JSON.stringify({version:6,rooms}));
    localStorage.setItem(store,JSON.stringify(rooms[1]));
  }catch{}
}
// Materialize a migrated building once. Keep older storage keys and avoid
// overwriting an unreadable archive before the owner makes an edit.
if(!data) {
  try {
    if(!localStorage.getItem(archive))localStorage.setItem(archive,JSON.stringify({version:6,rooms}));
  }catch{}
}
function switchFloor(index,visit){
  if(drag || !Number.isInteger(index) || index>=levels.length || index< -1 || (index<0 && !world))return;
  const tower=index<0;
  choose();closeEditor();visits.clear();
  undo.length=redo.length=0;
  currentFloor=index;
  if(!tower)sceneNames[index].forEach((name,j)=>$('team').options[j+1].textContent=name);
  effect('click');
  document.body.classList.toggle('tower',tower);
  document.body.dataset.floor=index;
  $('space').querySelector('h1').textContent=tower?'Headquarters':index===1?'The loft':levels[index];
  floorButtons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index+1)));
  if(!tower){
    room=rooms[index];items=room.items;plan=room.people;
    seats=seatsFor(items,plan);positions=[];rebuildTargets();refresh();
    if(illustrated)resizeFlat();
  }else{
    $('count').textContent=rooms.reduce((n,r)=>n+r.people.filter(Boolean).length,0)+' teammates';
  }
  $('tour').value='';syncTour();
  world?.setFloor(index,rooms,visit);
  if(!preference.matches)$('scene').animate?.([{transform:tower?'scale(1.12)':'scale(.78)',opacity:.4},{transform:'scale(1)',opacity:1}],{duration:480,easing:'cubic-bezier(.2,.8,.2,1)'});
  message(visit?.title??(tower?'Select a floor to visit':undefined));
}
let items=room.items,plan=room.people,seats=seatsFor(items,plan);
let editing=false, activeItem, screen, unit;
const editor=$('editor');
let world, selected, inspect, destination, drag, positions = [], zoom = 1;
let illustrated = false, startupTimer;
const viewport = $('viewport'), inspector = $('inspector'), roster = $('roster');
const cards = monsterList.map(m => {
  const card = document.createElement('button');
  card.className = 'pick';
  card.dataset.id = m.id;
  card.style.setProperty('--tile',m.tile);
  card.innerHTML = `<span><bot-avatar type="${m.id}" inline paused size="80%" aria-hidden="true"></bot-avatar></span>${m.name}`;
  card.addEventListener('click', () => {
    if (destination != null) return assign(m.id, destination);
    if(!seats.length){message('Add a workstation or sofa in Items first');return;}
    choose(selected === m.id ? undefined : m.id);
  });
  roster.append(card);
  return card;
});
// Temporary occupancy never enters layout history unless the user makes a move.
const visits=new Map();
function visitor(i) { return [...visits.values()].find(v=>v.seat===i); }
function ownerIndex(i) { return visitor(i)?.home??i; }
function visibleIndex(i) { return visits.get(i)?.seat??i; }
function setVisit(index,next) {
  if(next) visits.set(index,next);
  else visits.delete(index);
  if(next && destination===next.seat) {
    destination=undefined;
    message();
  }
  refresh();
  positionInspector();
}
let targets=[], objects=[];
function rebuildTargets(){
  $('targets').replaceChildren();
  $('objects').replaceChildren();
  objects=items.map((obj,i)=>{
    const el=document.createElement('button');
    el.className='object';
    el.dataset.key=obj.id;
    el.setAttribute('aria-label',catalog[obj.type][0]+' '+(i+1));
    el.addEventListener('click',()=>edit(obj.id));
    $('objects').append(el);
    return el;
  });
  targets = seats.map((seat,i) => {
  const target = document.createElement('button');
  target.className = 'seat';
  target.dataset.index = i;
  target.disabled = true;
  target.addEventListener('click', () => {
    if (selected) return assign(selected, i);
    if (plan[ownerIndex(i)]) return showInspector(ownerIndex(i));
    choose();
    destination = i;
    message('Pick a monster for ' + seat.name.toLowerCase());
    if (document.body.classList.contains('focus')) $('present').click();
    target.classList.add('over');
  });
  $('targets').append(target);
  return target;
  });
}
rebuildTargets();
const tiles=Object.entries(catalog).map(([type,[name]])=>{
  const card=document.createElement('button');
  card.className='tile';
  card.dataset.kind=type;
  card.innerHTML='<span><img alt="" draggable="false" src="'+thumbnails[type]+'"></span>'+name;
  card.title='Add '+name;
  card.onclick=()=>addItem(type);
  $('inventory').append(card);
  return card;
});
$('find').oninput = () => {
  const term = $('find').value.trim().toLowerCase();
  cards.forEach((card,i) => {
    const m = monsterList[i];
    card.hidden = !(m.id+' '+m.family.toLowerCase()).includes(term);
  });
  tiles.forEach(el=>el.hidden=!el.textContent.toLowerCase().includes(term)&&!el.dataset.kind.includes(term));
  $('no-match').hidden = (editing?tiles:cards).some(el=>!el.hidden);
  (editing?$('inventory'):roster).scrollTop=0;
};

let feedback;
function message(text) {
  const mobile = getComputedStyle($('space').parentElement).gridTemplateRows.split(' ').length > 1;
  $('hint').textContent = text || (editing?'Drag items · R to rotate':mobile || illustrated ? 'Tap a monster, then a seat' :
    zoom>1 ? 'Drag to pan · Shift-drag to rotate' : 'Drag the room to rotate');
  clearTimeout(feedback);
  $('hint').classList.toggle('feedback',!!text);
  if(text)feedback=setTimeout(()=>$('hint').classList.remove('feedback'),2200);
}
function refresh() {
  if(currentFloor<0)return;
  const count = plan.filter(p=>p && !p.spot).length;
  $('count').textContent = count + ' of ' + seats.filter(s=>!s.standing).length + ' seats filled';
  $('undo').disabled = !undo.length;
  $('redo').disabled = !redo.length;
  document.body.classList.toggle('choosing', !!selected);
  cards.forEach((card,i) => {
    const m = monsterList[i], index = plan.findIndex(v => v?.id === m.id);
    card.classList.toggle('placed', index!==-1);
    card.setAttribute('aria-pressed',String(selected === m.id));
    card.title = index === -1 ? m.name : m.name + ' · ' + seats[visibleIndex(index)].name;
    card.setAttribute('aria-label',card.title);
  });
  targets.forEach((target,i) => {
    const seat = seats[i], item = plan[ownerIndex(i)];
    target.hidden=visits.has(i);
    target.classList.toggle('on-break',!!visitor(i));
    const activity = visitor(i) ? visitor(i).activity : item?.state;
    const label = item ? monsters[item.id].name + ' · ' + activity : seat.name;
    target.setAttribute('aria-label',item ? seat.name + ', ' + label : seat.name + ', empty');
    target.classList.toggle('empty', !item);
    target.classList.remove('over');
    const canChoose=selected && (!visitor(i) || plan.some(p=>p?.id===selected));
    const action = item && canChoose ? 'swap' : 'plus';
    target.innerHTML = (!item || canChoose ? '<span>' + icon(action) + '</span>' : '') +
      '<b>' + label + '</b>' + (item?'<em>'+activity+'</em>':'');
    if (illustrated) {
      const place = document.createElement('div');
      place.className = seat.desk ? 'desk' : 'sofa';
      place.setAttribute('aria-hidden','true');
      if (seat.desk) place.style.setProperty('--desk','#'+palette[items.find(o=>o.id===seat.owner).finish].toString(16).padStart(6,'0'));
      if (item) {
        const avatar = document.createElement('bot-avatar');
        avatar.setAttribute('type',item.id);
        avatar.setAttribute('state', ['thinking','working'].includes(item.state)?item.state:'default');
        avatar.setAttribute('inline','');
        avatar.toggleAttribute('paused',paused);
        place.append(avatar);
        if(item.state==='listening') place.insertAdjacentHTML('beforeend',icon('listening'));
      }
      target.prepend(place);
    }
  });
}
function choose(id, focusSeat=false) {
  closeEditor();
  inspect = destination = undefined;
  inspector.hidden = true;
  selected = id;
  message(id ? 'Choose a seat for ' + monsters[id].name : '');
  refresh();
  if (focusSeat && targets.length) targets[Math.max(0,plan.findIndex((v,i) => !v && !visitor(i)))].focus();
}
function commit(next,text,record=true) {
  if(record) { undo.push(room); if(undo.length>64)undo.shift(); redo.length=0; }
  const changed=items!==next.items || plan.some(p=>p?.spot) || next.people.some(p=>p?.spot);
  for(const [i,v] of visits) {
    if(changed || next.people[i]!==plan[i] || next.people[v.seat]) visits.delete(i);
  }
  room=next;
  items=room.items;
  plan=room.people;
  if(changed) {
    seats=seatsFor(items,plan);
    positions=[];
    rebuildTargets();
  }
  rooms[currentFloor]=room;
  persist();
  choose();
  if(illustrated) resizeFlat();
  else world?.populate(plan,items);
  message(text);
}
function save(people,text) {
  const capacity=seatsFor(items).length;
  const next=people.slice(0,capacity);
  for(let i=capacity;i<people.length;i++) if(people[i]) {
    const {x,z}=people[i].spot??seats[i];
    next.push({...people[i],spot:{x,z}});
  }
  commit({items,people:next},text);
}
function furnish(next,text) {
  // Owner + seat ordinal survives rotation, deletion and inserts.
  const occupants=new Map();
  seats.forEach((s,i)=>{
    if(!occupants.has(s.owner))occupants.set(s.owner,[]);
    occupants.get(s.owner).push(plan[i]);
  });
  const people=seatsFor(next).map(s=>occupants.get(s.owner)?.shift()??null);
  for(const p of plan.filter(v=>v?.spot)) {
    const free=people.indexOf(null);
    if(free>=0) people[free]={id:p.id,state:p.state};
    else people.push(p);
  }
  commit({items:next,people},text);
}
function occupant(id,i) {
  return {id,state:seats[i].desk ? 'working' : 'idle'};
}
function assign(id,to) {
  const from = plan.findIndex(v => v?.id === id);
  if (visits.has(to) || ownerIndex(to)===from) return choose();
  if (visitor(to) && from===-1) {
    choose();
    return message('Seat occupied · Swap with a seated monster');
  }
  const next=plan.slice();
  let source=from;
  for(const visit of visits.values()) {
    if(to!==visit.seat && from!==visit.home) continue;
    next[visit.seat]=next[visit.home];
    next[visit.home]=null;
    source=visibleIndex(from);
  }
  const previous=next[to];
  if (source !== -1) next[source] = previous && occupant(previous.id,source);
  next[to] = occupant(id,to);
  const name = monsters[id].name;
  save(next, previous && from !== -1 ? name+' swapped with '+monsters[previous.id].name :
    name+' · '+seats[to].name);
}
function remove(i) {
  const next=plan.slice();
  next[i]=null;
  save(next, monsters[plan[i].id].name+' returned to the roster');
}
function positionInspector() {
  if (inspect == null) return;
  const location=visibleIndex(inspect);
  if(!positions[location])return;
  $('where').textContent=seats[location].name;
  const {x,y,unit}=positions[location];
  const width=inspector.offsetWidth, height=inspector.offsetHeight;
  const outside = x+unit+width+8 > viewport.clientWidth;
  const left = outside ? x-unit-width : x+unit;
  inspector.style.left = Math.max(8,Math.min(left, viewport.clientWidth-width-8))+'px';
  inspector.style.top = Math.max(8,Math.min(viewport.offsetTop+y-height/2, $('space').clientHeight-height-8))+'px';
}
function showInspector(i) {
  choose();
  inspect = i;
  const {id,state}=plan[i];
  $('portrait').setAttribute('type',id);
  $('cheer').lastChild.textContent=monsters[id].trick?'Perform':'Cheer';
  $('cheer').title=monsters[id].description;
  $('ride').hidden=!!plan[i].spot || illustrated;
  $('ride').textContent='Take the elevator to '+levels[(currentFloor+1)%levels.length];
  $('who').textContent = monsters[id].name;
  $('where').textContent = seats[i].name;
  for (const el of inspector.querySelectorAll('[data-state]')) el.setAttribute('aria-pressed',String(el.dataset.state===state));
  inspector.hidden=false;
  positionInspector();
  $('close').focus({preventScroll:true});
}
inspector.addEventListener('click',event => {
  const state=event.target.closest('[data-state]')?.dataset.state;
  if (!state || inspect==null || state===plan[inspect].state) return;
  const next=plan.slice(), i=inspect;
  next[i]={...next[i],state};
  save(next);
  showInspector(i);
});
$('close').onclick=() => { targets[visibleIndex(inspect)]?.focus(); choose(); };
$('move').onclick=() => choose(plan[inspect].id,true);
$('remove').onclick=() => remove(inspect);
$('undo').onclick=() => { if(undo.length){redo.push(room);commit(undo.pop(),'Change undone',false);} };
$('redo').onclick=() => { if(redo.length){undo.push(room);commit(redo.pop(),'Change restored',false);} };
$('reset').onclick=()=>{commit(floorRoom(currentFloor),'Starter layout restored');fitRoom();};
$('team').onchange=e=>{
  const scene=e.target.value, title=e.target.selectedOptions[0].textContent;
  e.target.selectedIndex=0;
  syncTeam();
  if(!plan.some(Boolean))return message('Add monsters from the roster first');
  if(scene.startsWith('act')){
    if(plan.filter(Boolean).length<2)return message('Choose two or more teammates first');
    choose();fitRoom();pause(false);world?.perform(+scene.slice(-1));message(title);return;
  }
  save(scene==='empty'?plan.map(()=>null):stageTeam(seats,plan,scene),
    (scene==='empty'?'Seats cleared':title)+' · Undo to restore');
  if(editing)switchTab(false);
  fitRoom();
};
let weather=0,clock=0;
function climate(id,label,pressed){
  world?.climate(weather,clock);
  $(id).title=label;$(id).setAttribute('aria-label',label);$(id).setAttribute('aria-pressed',String(pressed));
  message(label);
}
$('weather').onclick=()=>{weather=(weather+1)%3;climate('weather',['Clear sky','Rain','Snow'][weather],!!weather)};
$('time').onclick=()=>{clock=(clock+1)%3;climate('time',['Day and night cycle','Daylight','Night'][clock],!!clock)};
$('sound').onclick=()=>{
  const on=$('sound').getAttribute('aria-pressed')!=='true';
  try{sound(on);climate('sound',on?'Sound on':'Sound off',on)}catch{message('Audio unavailable')}
};
$('photo').onclick=()=>world?.photograph(canvas=>{
  const image=document.createElement('canvas');
  image.width=canvas.width;image.height=canvas.height;
  const ctx=image.getContext('2d');
  ctx.fillStyle=Number($('space').style.getPropertyValue('--night'))>.5?'#2f4156':'#e6f1e7';ctx.fillRect(0,0,image.width,image.height);ctx.drawImage(canvas,0,0);
  const a=document.createElement('a');
  a.download='monster-office-'+(levels[currentFloor]??'HQ')+'.png';a.href=image.toDataURL();a.click();
});
$('ride').onclick=()=>{
  const home=currentFloor,to=(home+1)%levels.length;
  const trip=journey(rooms,home,inspect,to);
  if(!trip)return message('A clear aisle and a free seat are needed in '+levels[to]);
  const title=monsters[plan[inspect].id].name+' · '+levels[home]+' to '+levels[to];
  pause(false);
  switchFloor(-1,{trip,title,returnHome:()=>switchFloor(home)});
};
$('cheer').onclick=()=>{
  const id=plan[inspect].id;
  $('look').click();pause(false);world?.celebrate(id);
};
$('look').onclick=()=>{
  world?.follow(plan[inspect].id);
  const seat=seats[visibleIndex(inspect)];
  choose();
  world?.focus({...seat,y:seat.y+.8},5);
};
$('labels').onclick=() => $('labels').setAttribute('aria-pressed',String(document.body.classList.toggle('labels')));
$('save').onclick=()=>{
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify({version:6,rooms},null,2)],{type:'application/json'}));
  a.download='monster-office-layout.json';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
$('load').onclick=()=>$('import').click();
$('import').onchange=async e=>{
  const file=e.target.files[0];
  if (!file) return;
  try {
    const next=JSON.parse(await file.text());
    if(next?.version===6 && Array.isArray(next.rooms) && next.rooms.length===levels.length && next.rooms.every(r=>valid(r,monsters)))rooms=next.rooms;
    else if(valid(next,monsters))rooms[1]=next;
    else throw Error();
    switchFloor(1);persist();message('Layout loaded');
    fitRoom();
  } catch { message('Choose a valid Monster Office layout'); }
  e.target.value='';
};
function pause(value) {
  paused=value;
  $('pause').innerHTML=icon(paused?'play':'pause');
  $('pause').title=paused?'Play animation':'Pause animation';
  $('pause').setAttribute('aria-label',$('pause').title);
  if (illustrated) for (const avatar of $('targets').querySelectorAll('bot-avatar')) {
    avatar.toggleAttribute('paused',paused);
  }
  world?.pause(paused);
}
$('pause').onclick=() => pause(!paused);
preference.addEventListener('change',e=>pause(e.matches));
$('present').onclick=() => {
  const focus=document.body.classList.toggle('focus');
  $('present').innerHTML=icon(focus?'shrink':'expand');
  $('present').setAttribute('aria-pressed',String(focus));
  $('present').title=focus?'Show roster':'Hide roster';
  $('present').setAttribute('aria-label',$('present').title);
};
function fitRoom() {
  $('tour').value='';
  syncTour();
  world?.reset();
}
function landmark(type) {
  if (type==='sunroom') return items.filter(o=>o.type==='sofa')[1];
  return items.find(o=>o.type===type);
}
$('tour').onchange=e=>{
  choose();
  const obj=landmark(e.target.value);
  if(!obj)return fitRoom();
  world?.follow(null);
  const scale={patisserie:3.4,automaton:3.7,printer:4.6,lagoon:2.85,plumtree:3.55,scope:3.5,booth:4.8,meeting:4.15,grove:4.15};
  const elevation={patisserie:3.65,automaton:4,printer:2.3,lagoon:1.1,plumtree:4,scope:4,booth:1.5};
  world?.focus({...obj,y:elevation[obj.type]??catalog[obj.type][3]},scale[obj.type]??5.8);
};
$('scale').onclick=$('fit').onclick=fitRoom;
$('left').onclick=() => world?.turn(-.22,0);
$('right').onclick=() => world?.turn(.22,0);
$('in').onclick=() => world?.zoom(1.22);
$('out').onclick=() => world?.zoom(1/1.22);
viewport.addEventListener('wheel',e => {
  if (!world) return;
  e.preventDefault();
  const bounds=viewport.getBoundingClientRect();
  world.zoom(Math.exp(Math.max(-.26,Math.min(.26,-e.deltaY*(e.ctrlKey?.012:.002)))),e.clientX-bounds.left,e.clientY-bounds.top);
}, {passive:false});

function projectObjects() {
  if(!editing || !screen)return;
  objects.forEach((el,i)=>{
    const obj=items[i], rug=obj.type==='rug';
    const h=catalog[obj.type][3];
    const [x,y]=screen(obj.x,h,obj.z);
    // Follow both the rotation and the elevation of the assembly. Restrict
    // the rug target to the projected textile, under all other targets.
    const corners=footprint(obj).map(p=>screen(p.x,h,p.z));
    const w=Math.max(26,...corners.map(([px])=>Math.abs(x-px)*(rug?2:1.65)));
    const height=Math.max(29,...corners.map(([,py])=>Math.abs(y-py)*(rug?2:1.58)+unit*h*1.41));
    const layer=rug?1:Math.round(screen(obj.x,0,obj.z)[1]+7000);
    el.style.cssText='width:'+w+'px;height:'+height+'px;left:'+x+'px;top:'+y+'px;z-index:'+layer;
    if (rug) el.style.clipPath='polygon('+corners.map(([a,b])=>(a-x+w/2)+'px '+(b-y+height/2)+'px').join(',')+')';
  });
}
function project(points,scale,projectPoint,pixels) {
  screen=projectPoint;
  unit=pixels;
  $('scale').textContent=Math.round(scale*100)+'%';
  viewport.classList.toggle('distant',pixels<30);
  projectObjects();
  for(const option of $('tour').options)option.disabled=!!option.value&&!landmark(option.value);
  if(activeItem)outline(items.find(o=>o.id===activeItem),true);
  positions=points;
  if (zoom!==scale && !selected) {
    zoom=scale;
    message();
  }
  zoom=scale;
  targets.forEach((el,i) => {
    const {x,y,unit} = points[i];
    el.disabled=false;
    el.style.left = x+'px';
    el.style.top = y+'px';
    el.style.width = Math.max(19,unit*1.84)+'px';
    el.style.height = Math.max(19,unit*1.79)+'px';
    el.style.zIndex = Math.round(7000+y);
  });
  positionInspector();
  clearTimeout(startupTimer);
  $('loading').hidden=true;
  $('out').disabled=scale<=.65;
  $('in').disabled=scale>=8;
}

function dropSurface(x,y) {
  if(!world) return;
  const r=viewport.getBoundingClientRect();
  if(x<r.left || x>r.right || y<r.top || y>r.bottom) return;
  return supportAt(items,h=>world.ground(x-r.left,y-r.top,h));
}
function walkIn(id,point) {
  const trip=world.findSeat(point,id);
  if(!trip) {
    choose();
    return message('No open seat reachable from here');
  }
  const next=plan.slice(), from=plan.findIndex(p=>p?.id===id);
  if(from>=0) next[from]=null;
  if(trip.home.standing) {
    trip.index=from>=0 && seats[from].standing?from:next.length;
    next[trip.index]={id,state:'idle',spot:{x:trip.home.x,z:trip.home.z}};
  } else next[trip.index]=occupant(id,trip.index);
  save(next,monsters[id].name+' · '+(trip.home.standing?'Standing room':paused?'Resume to walk to a seat':'Finding a seat'));
  world.arrive(trip);
}

function nearest(x,y,id) {
  const rect = viewport.getBoundingClientRect();
  if (x<rect.left || x>rect.right || y<rect.top || y>rect.bottom) return;
  let index, best=1;
  positions.forEach((pt,i) => {
    if(visits.has(i)) return;
    // Direct hits on a seated character swap two teammates. The desktop
    // and the rest of the room remain physical drop surfaces.
    const occupied=!!plan[ownerIndex(i)];
    if(world && occupied && !plan.some(p=>p?.id===id)) return;
    if(world && targets[i].classList.contains('away')) return;
    const radius=world?Math.max(10,pt.unit*(occupied?.7:.89)):Math.max(24,pt.unit*1.35);
    const distance=Math.hypot(x-rect.left-pt.x,y-rect.top-pt.y)/radius;
    if (distance<best) { best=distance; index=i; }
  });
  return index;
}
// Furniture editing uses the same camera projection as the room. Draw only
// the footprints in SVG. The object itself moves in the WebGL scene.
function switchTab(value) {
  editing=value && !illustrated;
  document.body.classList.toggle('editing',editing);
  $('monsters').setAttribute('aria-pressed',String(!editing));
  $('items').setAttribute('aria-pressed',String(editing));
  $('tip').textContent=editing?'Drag onto the floor, or click to add nearby.':illustrated?'Drag a monster to a seat, or click to place.':'Drag monsters or furniture directly in the office.';
  $('find').placeholder=editing?'Find an item':'Find a monster';
  $('find').setAttribute('aria-label',editing?'Find an item':'Find a monster by name or habitat');
  $('find').value='';
  $('inventory').hidden=!editing;
  roster.hidden=editing;
  $('find').oninput();
  for(const obj of objects)obj.disabled=!editing;
  projectObjects();
  $('targets').hidden=false;
  choose();
}
$('items').onclick=()=>switchTab(true);
$('monsters').onclick=()=>switchTab(false);

function closeEditor() {
  activeItem=undefined;
  editor.hidden=true;
  syncDetails();
  $('guide').style.display='none';
}
function outline(obj,ok) {
  if (!obj || !screen) return;
  const guide=$('guide');
  guide.style.display='block';
  guide.classList.toggle('invalid',!ok);
  const points=footprint(obj).map(p=>screen(p.x,.05,p.z).join(','));
  guide.firstElementChild.setAttribute('points',points.join(' '));
}
function edit(id) {
  if(!editing)choose();
  const obj=items.find(o=>o.id===id);
  if(!obj)return;
  activeItem=id;
  editor.hidden=false;
  $('object-title').textContent=catalog[obj.type][0];
  const menu=$('details'), choices=options[obj.type];
  menu.hidden=!choices;
  if(choices) {
    menu.replaceChildren(...choices.map(label=>{
      const option=document.createElement('option');
      option.textContent=label;
      return option;
    }));
    menu.selectedIndex=detail(obj);
  }
  syncDetails();
  for(const swatch of $('finishes').children)swatch.setAttribute('aria-pressed',String(swatch.dataset.finish===obj.finish));
  outline(obj,true);
  message('Drag to move · R to rotate');
}
function insert(obj, openEditor=true) {
  const next={...obj,id:Math.max(0,...items.map(o=>o.id))+1};
  if(options[obj.type])next.style=obj.style??0;
  furnish([...items,next],catalog[obj.type][0]+' added');
  if(openEditor) edit(next.id);
}
function addItem(type,base) {
  if(!world || !screen)return;
  const point=base||world.ground(viewport.clientWidth/2,viewport.clientHeight/2);
  const added=placeNear(base?{...base,style:detail(base),id:0}:item(type,0,0),items,point);
  if(!added)return message('No space here. Move an item first.');
  insert(added);
  const [x,y]=screen(added.x,1,added.z);
  if(x<40||y<40||x>viewport.clientWidth-40||y>viewport.clientHeight-40)world.focus(added,Math.min(3,zoom));
}
function modify(obj, openEditor=true) {
  if(!fits(obj,items))return message('Leave space between items and walls');
  furnish(items.map(o=>o.id===obj.id?obj:o),'Updated');
  if(openEditor) edit(obj.id);
}
const current=()=>items.find(o=>o.id===activeItem);
for (const [finish,color] of Object.entries(palette)) {
  const swatch=document.createElement('button');
  swatch.dataset.finish=finish;
  swatch.title=finish[0].toUpperCase()+finish.slice(1);
  swatch.setAttribute('aria-label',swatch.title);
  swatch.style.backgroundColor='#'+color.toString(16).padStart(6,'0');
  swatch.onclick=()=>modify({...current(),finish});
  $('finishes').append(swatch);
}
$('details').onchange=e=>modify({...current(),style:e.target.selectedIndex});
$('close-item').onclick=()=>choose();
$('rotate').onclick=()=>{
  const obj=current();
  const rotated={...obj,turn:(obj.turn+1)%8};
  const next=fits(rotated,items)?rotated:placeNear(rotated,items);
  if(next)modify(next);
  else message('No room to rotate here');
};
$('copy').onclick=()=>addItem(current().type,current());
$('delete').onclick=()=>furnish(items.filter(o=>o.id!==activeItem),'Item removed · Undo to restore');

function floor(x,y) {
  const r=viewport.getBoundingClientRect();
  if(x<r.left || x>r.right || y<r.top || y>r.bottom)return;
  return world.ground(x-r.left,y-r.top);
}
function clearSnap() {
  clearTimeout(drag.snap?.timer);
  drag.snap=undefined;
}
function previewItem(x,y) {
  const rect=viewport.getBoundingClientRect();
  const p=world.ground(x-rect.left,y-rect.top,drag.obj.id?0:catalog[drag.obj.type][3]);
  const px=p.x+drag.ox,pz=p.z+drag.oz;
  world.moveTo(px,pz);
  if(x<rect.left||x>rect.right||y<rect.top||y>rect.bottom) {
    clearSnap();
    $('guide').style.display='none';
    return;
  }
  const snap=n=>Math.round(n*1000)/1000;
  const obj={...drag.obj,x:snap(px),z:snap(pz)};
  const ok=fits(obj,items);
  // Ignore small hand movements while waiting or holding a snapped preview.
  if(ok || (drag.snap && Math.hypot(x-drag.snap.x,y-drag.snap.y)>10)) clearSnap();
  if(!ok && !drag.snap) {
    const pending=drag.snap={x,y};
    pending.timer=setTimeout(()=>{
      if(drag?.snap!==pending)return;
      // Only search nearby, so a crowded corner can't send an item across the room.
      pending.target=placeNear(obj,items,obj,15);
      if(!pending.target)return message('Choose an open space');
      world.moveTo(pending.target.x,pending.target.z);
      outline(pending.target,true);
      message('Release to place '+catalog[obj.type][0]);
    },450);
  }
  const target=ok?obj:drag.snap.target;
  if(!ok && target)world.moveTo(target.x,target.z);
  outline(target||obj,!!target);
  message(target?'Release to place '+catalog[obj.type][0]:'Hold to snap nearby');
  return target;
}
const touches=new Map();
let pinch=0;
function distance() {
  const [a,b]=touches.values();
  return Math.hypot(a.x-b.x,a.y-b.y);
}
document.addEventListener('pointerdown',e=>{
  const tile=e.target.closest('.tile'), source=e.target.closest('.object');
  if (e.pointerType==='touch' && viewport.contains(e.target)) {
    touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(touches.size===2) {
      if(drag)end({pointerId:drag.pointer},true,true);
      pinch=distance();
      return;
    }
  }
  if (drag || e.button!==0 || !e.isPrimary) return;
  const card=e.target.closest('.pick'), seat=e.target.closest('.seat');
  if (!tile && !card && !viewport.contains(e.target))return;
  if (inspect!=null) choose();
  const r=viewport.getBoundingClientRect();
  const key=source?Number(source.dataset.key):
    world && !tile && !seat && !card && !e.shiftKey && world.pick(e.clientX-r.left,e.clientY-r.top);
  if(world && (tile || key)) {
    const obj=tile?item(tile.dataset.kind,0,0):items.find(o=>o.id===key);
    if(tile && options[obj.type])obj.style=0;
    const hit=!tile && floor(e.clientX,e.clientY);
    drag={obj,source:tile||source||viewport,x:e.clientX,y:e.clientY,pointer:e.pointerId,
      ox:hit?obj.x-hit.x:0,oz:hit?obj.z-hit.z:0};
    return;
  }
  const index=seat?Number(seat.dataset.index):undefined;
  const id=card?.dataset.id ?? plan[ownerIndex(index)]?.id;
  drag={x:e.clientX,y:e.clientY,pointer:e.pointerId,source:card||seat||viewport,id,index};
});
document.addEventListener('pointermove',e=>{
  if (touches.has(e.pointerId)) {
    touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(touches.size===2 && pinch) {
      const [a,b]=touches.values(), r=viewport.getBoundingClientRect();
      const next=distance();
      world?.zoom(next/pinch,(a.x+b.x)/2-r.left,(a.y+b.y)/2-r.top);
      pinch=next;
      return;
    }
  }
  if (!drag || drag.pointer!==e.pointerId) return;
  const {clientX:x,clientY:y} = e, dx=x-drag.x,dy=y-drag.y;
  if (!drag.started) {
    if (Math.hypot(dx,dy)<6) return;
    drag.started=true;
    drag.source.setPointerCapture(e.pointerId);
    if (drag.obj) {
      closeEditor();
      document.body.classList.add('dragging');
    } else if (drag.id) {
      choose(drag.id);
      document.body.classList.add('dragging');
      $('ghost').hidden=!!world;
      $('ghost').firstElementChild.setAttribute('type',drag.id);
    }
    if(world && (drag.obj||drag.id)){
      const r=viewport.getBoundingClientRect();
      world.grab(drag,drag.x-r.left,drag.y-r.top);
    }
  }
  if (drag.obj && world) {
    previewItem(x,y);
  } else if (drag.id) {
    if(world) {
      const r=viewport.getBoundingClientRect();
      world.moveTo(x-r.left,y-r.top);
    } else {
      $('ghost').style.left=x+'px';
      $('ghost').style.top=y+'px';
    }
    const index=nearest(x,y,drag.id);
    targets.forEach((el,i)=>el.classList.toggle('over',i===index));
    if (index!=null) {
      const target=plan[ownerIndex(index)];
      const action=target && target.id!==drag.id ? (plan.some(v=>v?.id===drag.id)?'Swap with ':'Replace ')+monsters[target.id].name : seats[visibleIndex(index)].name;
      message(visitor(index) && !plan.some(p=>p?.id===drag.id)
        ? 'Seat occupied · Swap with a seated monster' : action);
    } else if(world && floor(x,y)) message('Drop to find a seat');
    else message(drag.index!=null?'Drop on the roster to remove':'Drop on an open floor or seat');
  } else if (zoom>1 && !e.shiftKey) world?.pan(dx,dy);
  else world?.turn(-dx*.005,dy*.004);
  drag.x=x;
  drag.y=y;
});
function end(e, cancelled=false, keepTouches=false) {
  if(!keepTouches)touches.delete(e.pointerId);
  if (touches.size<2)pinch=0;
  if (!drag || e.pointerId!==drag.pointer) return;
  const {id,started,index,source,obj}=drag;
  const next=obj && world && started && !cancelled && previewItem(e.clientX,e.clientY);
  clearSnap();
  drag=undefined;
  if (!started) {
    if (!cancelled && source===viewport) {
      if(currentFloor<0){
        const rect=viewport.getBoundingClientRect();
        switchFloor(world.floorAt(e.clientX-rect.left,e.clientY-rect.top));
      }else if(obj) edit(obj.id);
      else choose();
    }
    return;
  }
  if (source.hasPointerCapture(e.pointerId)) source.releasePointerCapture(e.pointerId);
  $('ghost').hidden=true;
  world?.release();
  document.body.classList.remove('dragging');
  if (!cancelled) {
    const stop = click => { click.preventDefault(); click.stopImmediatePropagation(); };
    document.addEventListener('click',stop,{capture:true,once:true});
    setTimeout(()=>document.removeEventListener('click',stop,true),0);
    if(obj) {
      if(next)return obj.id?modify(next,false):insert(next,false);
      choose();
      return message('Choose an open spot on the floor');
    }
    if (id) {
      const dest=nearest(e.clientX,e.clientY,id);
      if (dest!=null) return assign(id,dest);
      const point=dropSurface(e.clientX,e.clientY);
      if(point) return walkIn(id,point);
      if (index!=null && document.elementFromPoint(e.clientX,e.clientY)?.closest('aside')) return remove(ownerIndex(index));
    }
  }
  choose();
}
document.addEventListener('pointerup',e=>end(e));
document.addEventListener('pointercancel',e=>end(e,true));
document.addEventListener('keydown',e => {
  if (e.key==='Escape') {
    if (drag) end({pointerId:drag.pointer},true);
    choose();
  }
  if (e.target.matches('input,select')) return;
  if(!e.ctrlKey&&!e.metaKey&&/^[0-5]$/.test(e.key))return switchFloor(+e.key-1);
  if(currentFloor<0)return;
  if(activeItem && !drag) {
    const delta={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key];
    if(delta) {
      e.preventDefault();
      const obj=current(), step=e.shiftKey?1:.25;
      modify({...obj,x:obj.x+delta[0]*step,z:obj.z+delta[1]*step});
    }
    if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();$('delete').click();}
    if(!e.ctrlKey&&!e.metaKey && e.key==='r')$('rotate').click();
  }
  if ((e.metaKey || e.ctrlKey) && e.key==='z') {
    e.preventDefault();
    $(e.shiftKey?'redo':'undo').click();
  }
  if (e.target.closest('.pick') && (e.key==='Enter' || e.key===' ')) {
    e.preventDefault();
    e.target.click();
    if (selected && targets.length) targets[Math.max(0,plan.findIndex(item=>!item))].focus();
  }
});

function resizeFlat() { project(illustratedPositions(viewport.clientWidth,viewport.clientHeight,seats),1); }
function showIllustrations(error) {
  if (illustrated) return;
  if(drag) end({pointerId:drag.pointer},true);
  illustrated = true;
  for(const opt of $('team').options)if(opt.value.startsWith('act'))opt.disabled=true;
  console.warn('Using the illustrated office.', error);
  clearTimeout(startupTimer);
  const previous = world;
  world = undefined;
  document.body.classList.add('illustrated');
  if(currentFloor<0)switchFloor(1);
  $('retry').hidden = false;
  $('retry').onclick = () => location.reload();
  switchTab(false);
  refresh();
  message();
  resizeFlat();
  new ResizeObserver(resizeFlat).observe(viewport);
  previous?.dispose();
}

// Loading Three separately leaves seating, activities and saved layouts usable
// if the renderer is unavailable or the first animation frame never arrives.
async function openRoom() {
  function timeout() {
    if($("loading").hidden)return;
    if(document.hidden)startupTimer=setTimeout(timeout,8000);
    else showIllustrations(new Error('3D startup timed out'));
  }
  startupTimer = setTimeout(timeout,8000);
  try {
    const { createWorld } = await import('./world.js');
    if (illustrated) return;
    world = createWorld($('scene'),project,showIllustrations,setVisit);
    world.pause(paused);
    const first=Number(query.get('floor'));
    if(query.has('floor') && Number.isInteger(first) && first>=0 && first<=levels.length)switchFloor(first-1);
    else world.populate(plan,items);
    if(query.has('focus'))$('present').click();
    world.resize();
  } catch (error) {
    showIllustrations(error);
  }
}
refresh();
message();
pause(paused);
openRoom();
