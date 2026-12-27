import { officeLife } from './life.js';
import { rounds } from './rounds.js';
import {
  Box3, Matrix4, Group, DepthTexture, DirectionalLight, HemisphereLight,
  Mesh, NearestFilter, OrthographicCamera, PCFShadowMap,
  PlaneGeometry, Raycaster, Scene, ShaderMaterial, Vector3, WebGLRenderer, WebGLRenderTarget,
} from '../3d/vendor/stage-runtime.js';
import { createActor } from '../3d/clay.js';
import { createHands } from './hands.js';
import { fitActor, seatActor } from './seating.js';
import { furnish } from './furniture.js';
import { seatsFor, floorScale } from './layout.js';

import {theater} from './theater.js';
import {journey,tripPose,delivery} from './transit.js';
import {levels,pitch as floorHeight} from './floors.js';
import {fixtures} from './fixtures.js';
import {formation} from './formation.js';
import {ensemble} from './ensemble.js';
import {effect} from './sound.js';
const clamp = (n, low, high) => Math.min(high, Math.max(low, n));

const home = { yaw: .44, pitch: .61, zoom: 1, x: 0, y: 0 };

// One WebGL context for the whole room. Remember color AND depth between
// camera changes so typing paws and faces can pass behind the desk and screen.
function backdrop(renderer, scene, camera, pickup) {
  const room = new Scene();
  let clear;
  const sun = new DirectionalLight(0xfff3e4, 1.67);
  sun.position.set(-11, 21, 9);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048,2048);
  Object.assign(sun.shadow.camera, { left: -39, right: 39, bottom: -39, top: 39, near: .1, far: 64 });
  sun.shadow.normalBias = .02;
  sun.shadow.bias = -.00024;
  sun.shadow.radius = 9;
  const fill = new DirectionalLight(0xd3ebff,.59);
  fill.position.set(6,4,-3);
  room.add(sun, fill, new HemisphereLight(0xfffcf8,0xe5d6df,1.53));
  // Moving props and drag previews render separately from the baked room.
  for(const layer of [scene,pickup]) {
    for(const lamp of room.children){
      const copy=lamp.clone();
      copy.castShadow=false;
      layer.add(copy);
    }
  }
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const target = new WebGLRenderTarget(1,1,{
    depthTexture: new DepthTexture(1,1), samples: 4,
    minFilter: NearestFilter, magFilter: NearestFilter,
  });
  const layer = new Mesh(new PlaneGeometry(2,2), new ShaderMaterial({
    uniforms: { inverseView:{value:new Matrix4()}, phase:{value:0}, roomIndex:{value:1}, dusk:{value:0},photo: {value: target.texture}, depthMap: {value: target.depthTexture} },
    vertexShader: `
      varying vec2 coord;
      void main() { coord = uv; gl_Position = vec4(position.xy, 0., 1.); }
    `,
    fragmentShader: `
      varying vec2 coord;
      uniform float dusk,roomIndex,phase;
      uniform mat4 inverseView;
      float lightPool(vec2 p,float spread){return exp(-dot(p,p)*spread);}
      float hash(vec2 p){ return fract(sin(dot(p,vec2(74.17,11.37)))*78361.53); }
      uniform sampler2D photo;
      uniform highp sampler2D depthMap;
      void main() {
        gl_FragDepth = texture2D(depthMap, coord).x;
        gl_FragColor = texture2D(photo, coord);
        gl_FragColor.rgb /= max(gl_FragColor.a, .001);
        vec3 rgb=gl_FragColor.rgb;
        float warm=smoothstep(.52,.93,rgb.r)*smoothstep(.04,.3,rgb.r-rgb.b);
        if(dusk>.001){
          vec3 point=(inverseView*vec4(coord*2.-1.,gl_FragDepth*2.-1.,1.)).xyz;
          float floorId=roomIndex<0.?floor((point.y+1.)/13.2):roomIndex;
          float y=point.y-(roomIndex<0.?floorId*13.2:0.);
          vec3 night=rgb*vec3(.33,.41,.68)+vec3(.012,.019,.043);
          night+=vec3(.66,.36,.12)*warm;
          // Soft pools around the hanging lamps, bench lights and dance deck.
          vec2 p=point.xz;
          float amber=lightPool(p-vec2(-4.,-6.),.017)+lightPool(p-vec2(20.,5.),.022);
          if(floorId>3.5){
            amber=lightPool(p-vec2(-10.,-5.),.028)+lightPool(p-vec2(10.,-8.),.029);
            float area=lightPool(p-vec2(6.,-1.),.006);
            vec2 drift=vec2(sin(phase*.71),cos(phase*.77))*3.;
            night+=area*(vec3(.08,.20,.24)*lightPool(p-vec2(8.,-1.)+drift,.027)+
                         vec3(.27,.06,.11)*lightPool(p-vec2(2.,.7)-drift,.028));
            if(y>4.8 && p.y< -11. && p.y> -13. && rgb.r>.41)
              night+=rgb*vec3(.96,.62,.28);
          }else if(floorId>2.5){
            night+=vec3(.02,.19,.16)*lightPool(p-vec2(-3.,-2.),.029);
          }
          night+=rgb*vec3(.51,.32,.17)*amber;
          if(gl_FragColor.a<.002){
            vec2 cell=coord*vec2(35.,23.);
            float rnd=hash(floor(cell));
            vec2 d=fract(cell)-.16-.68*vec2(rnd,hash(floor(cell)+9.));
            float star=step(.76,rnd)*(1.-smoothstep(.013,.048,length(d)))*(.66+.33*sin(phase*1.7+139.*rnd));
            gl_FragColor=vec4(1.,.92,.72,star*dusk);
          }else gl_FragColor.rgb=mix(rgb,night,dusk);
        }
        #include <colorspace_fragment>
        gl_FragColor.rgb *= gl_FragColor.a;
      }
    `,
  }));
  layer.frustumCulled = false;
  layer.renderOrder = -10;
  scene.add(layer);
  let first = true;
  function capture() {
    const { width, height } = renderer.domElement;
    target.setSize(width, height);
    renderer.shadowMap.needsUpdate = first;
    first = false;
    layer.material.uniforms.inverseView.value.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse);
    renderer.setRenderTarget(target);
    renderer.render(room,camera);
    renderer.setRenderTarget(null);
  }
  return {
    capture,
    light(night,time){layer.material.uniforms.dusk.value=night;layer.material.uniforms.phase.value=time},
    pick(ray) {
      // Instanced meshes keep the original furniture ID on each occurrence.
      // Ignore transparent contact shadows and the fixed architectural shell.
      const hits=ray.intersectObjects(room.children.filter(m=>m.isInstancedMesh && !m.material.transparent),false);
      for(const hit of hits) {
        const owner=hit.object.userData.owners[hit.instanceId];
        if(owner>0) return owner;
      }
    },
    setLayout(items,floor,building) {
      clear?.();
      layer.material.uniforms.roomIndex.value=floor;
      sun.castShadow=!building;
      if(building){
        const remove=building.map(({items},i)=>{
          const row=new Group();
          row.position.y=i*floorHeight;
          room.add(row);
          const dispose=furnish(row,items,true,i,i<building.length-1);
          return ()=>{dispose();row.removeFromParent()};
        });
        clear=()=>remove.forEach(f=>f());
      }else clear=furnish(room,items,true,floor);
      first=true;
    },
    dispose() {
      clear?.();
      target.dispose(); sun.shadow.dispose();
      layer.geometry.dispose(); layer.material.dispose();
    },
  };
}

export function createWorld(canvas, onProject, onError, onVisit) {
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.setClearColor(0,0);
  const scene = new Scene();
  const camera = new OrthographicCamera(-9,9,7,-7,.1,105);
  const ray=new Raycaster();
  const pickup=new Scene();
  pickup.name='Drag preview';
  const room = backdrop(renderer,scene,camera,pickup);
  const movingHands=createHands(pickup);
  let carried, rebuild=false;
  const crew = new Map();
  const view = {...home};
  const framingCenter=new Vector3();
  let width, height, paused, lastTime = 0, elapsed = 0, request = 0;
  let dirty = true, cameraChanged = true, disposed = false;
  let plan = [], seats = [], points = [], items, unit=1, halfSize=1;
  const loaded = new Map();
  const show=theater(scene);
  const cast=ensemble(show);
  let floor=1,building,trip,rideTime=0,cycle=0,follow,photo,lastPhase,itinerary;
  let weather=0,clock=0,props=[],lastNight=-1;
  let errands,retry=0;
  let troupe,danceTime=0,nextDance=0;
  const dancing=new Set();
  function endDance(){
    for(const el of dancing){el.style.translate='';el.classList.remove('away')}
    dancing.clear();troupe=null;cast.reset();
  }
  function perform(number){
    life.reset();endDance();
    if(floor===4 && number===0){
      troupe=formation(items,plan);
      danceTime=0;nextDance=elapsed+53;
    }
    if(!troupe)cast.perform(number);
    effect('cheer');invalidate();
  }
  const hands=createHands(scene);
  const life=officeLife(scene,canvas,screen,onVisit);

  function schedule() {
    if (!disposed && !document.hidden && !request) request = requestAnimationFrame(tick);
  }
  function invalidate() {
    dirty = true;
    schedule();
  }
  function aim() {
    cameraChanged = true;
    invalidate();
  }
  function updateCamera() {
    const { yaw, pitch, zoom, x, y } = view;
    const aspect = width / height;
    camera.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
    camera.position.multiplyScalar(52);
    camera.lookAt(0,0,0);
    camera.updateMatrixWorld();
    // Fit the actual cutaway silhouette instead of the bounding box of a closed room.
    const extents = new Box3();
    for (const x of [-15.45,15.45,21.84]) for (const z of [-10.4,10.4]) {
      const edge=x>18 && z<0?-6.2:z;
      extents.expandByPoint(new Vector3(x*floorScale,-.88,edge*floorScale).applyMatrix4(camera.matrixWorldInverse));
      if (z<0 || x<0) extents.expandByPoint(new Vector3(x*floorScale,x>18?4.2:6.76,(z<0?edge:7.1)*floorScale).applyMatrix4(camera.matrixWorldInverse));
    }
    for(const z of [-5,13])for(const y of [-.8,5.7])
      extents.expandByPoint(new Vector3(38,y,z).applyMatrix4(camera.matrixWorldInverse));
    if(building){
      const offset=(levels.length-1)*floorHeight;
      const top=extents.clone().translate(new Vector3(0,Math.cos(view.pitch)*offset,0));
      extents.union(top);
    }
    const center = extents.getCenter(framingCenter);
    const size = extents.getSize(new Vector3());
    halfSize = Math.max(size.x/aspect, size.y)*.522;
    const h = halfSize / zoom;
    unit = height/(h*2);
    camera.top = center.y+h+y;
    camera.bottom = center.y-h+y;
    camera.left = center.x-h*aspect+x;
    camera.right = center.x+h*aspect+x;
    camera.updateProjectionMatrix();
    if(rebuild) {
      room.setLayout(carried?.obj?.id?items.filter(o=>o.id!==carried.obj.id):items,floor,building);
      rebuild=false;
    }
    room.capture();
    points=seats.map(s=>{
      const [x,y]=screen(s.x,s.y+.8,s.z);
      const [dx,dy]=s.desk ? screen(s.x+Math.sin(s.yaw),1.23,s.z+Math.cos(s.yaw)) : [x,y];
      return {x,y,dx,dy,unit:s.meeting?unit*.72:unit};
    });
    for (const actor of crew.values()) level(actor);
    if(!building)onProject(points,zoom,screen,unit);
    else {document.getElementById("loading").hidden=true;document.getElementById("scale").textContent=Math.round(zoom*100)+"%";}
    cameraChanged = false;
  }
  function level(actor) {
    if(building){actor.model.visible=true;return}
    if(carried?.id===actor.id)return;
    const pt=points[actor.index];
    if(!pt)return;
    const visible=pt.x>-unit*1.6 && pt.x<width+unit*1.6 && pt.y>-unit*1.6 && pt.y<height+unit*1.6;
    actor.model.visible=visible;
    // Separate thresholds prevent switching back and forth during a pinch.
    if (visible && pt.unit>72 && actor.small) load(actor.id,false);
    if ((!visible || pt.unit<52) && !actor.small) load(actor.id,true);
  }
  function screen(x,y,z) {
    const p = new Vector3(x,y,z).project(camera);
    return [(p.x+1)*width/2,(1-p.y)*height/2];
  }
  function ground(x,y,altitude=0) {
    const p = new Vector3(x*2/width-1,1-y*2/height,0).unproject(camera);
    return p.addScaledVector(camera.position,(altitude-p.y)/camera.position.y);
  }
  function resize() {
    if (disposed) return;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    if (!width || !height) return;
    try {
      renderer.setPixelRatio(Math.min(2,devicePixelRatio,2160/width,Math.sqrt(3200000/(width*height))));
      renderer.setSize(width,height,false);
      aim();
    } catch (error) { onError(error); }
  }
  function visibilityChanged() {
    lastTime = 0;
    if (!width || !height) resize();
    schedule();
  }
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  document.addEventListener('visibilitychange', visibilityChanged);
  canvas.addEventListener('webglcontextrestored', aim);

  function place(actor,index,state) {
    actor.index=index;
    actor.state=state;
    actor.routineState=state;
    actor.motion.configure({state, inline:true, seated:true, animated:!paused, spin:false,bounce:false,blink:false});
  }
  const key=(p,i)=>building?i+':'+p.id:p.id;
  function load(id,small,token=id) {
    if (loaded.has(token)) return;
    const pending=createActor(id,small);
    loaded.set(token,pending);
    pending.then(actor => {
      loaded.delete(token);
      const index=plan.findIndex((p,i)=>p && key(p,i)===token);
      if (index<0 || disposed) return actor.dispose();
      fitActor(actor,id);
      actor.level=building?Math.floor(seats[index].y/floorHeight):floor;
      actor.small=small;
      place(actor,index,plan[index].state);
      actor.update(paused?0:.32+index*.63);
      cast.replace(crew.get(token),actor);
      crew.get(token)?.dispose();
      crew.set(token,actor);
      scene.add(actor.model);
      if(!cameraChanged)level(actor);
      invalidate();
    }).catch(error=>{
      if(loaded.get(token)===pending)loaded.delete(token);
      if (small && !crew.has(id) && plan.some(item=>item?.id===id)) onError(error);
    });
  }
  function populate(next,layout) {
    if(!building)life.populate(layout,next,plan);
    if (items!==layout || plan.some(p=>p?.spot) || next.some(p=>p?.spot)) {
      items=layout;
      cast.reset();
      props=building?building.flatMap((r,i)=>fixtures(r.items,i*floorHeight)):fixtures(items);
      seats=building?building.flatMap((r,i)=>seatsFor(r.items,r.people).map(s=>({...s,y:s.y+i*floorHeight}))):seatsFor(items,next);
      rebuild=true;
      cameraChanged=true;
    }
    if(plan!==next)endDance();
    plan=next;
    for (const [id,actor] of crew) {
      if (!plan.some((p,i)=>p && key(p,i)===id)) {
        actor.dispose();
        crew.delete(id);
      }
    }
    plan.forEach((p,i)=>{
      if(!p)return;
      const actor=crew.get(key(p,i));
      if(actor) {
        place(actor,i,p.state);
        if(!cameraChanged)level(actor);
      } else load(p.id,true,key(p,i));
    });
    invalidate();
  }

  // The lifted object uses the same camera, meshes and lights as the room.
  // Invalidate the cached room only on pickup/drop, never on pointer movement.
  function grab({obj,id,index},x,y) {
    if(troupe)endDance();
    if(obj) life.reset();
    release();
    const move=carried={obj,id,index,x:0,z:0};
    if(obj) {
      move.group=new Group();
      pickup.add(move.group);
      const previewId=obj.id||Math.max(0,...items.map(o=>o.id))+1;
      move.clear=furnish(move.group,[{...obj,id:previewId,x:0,z:0}],false);
      if(obj.id) { rebuild=true; aim(); }
    } else if(id) {
      const seat=life.location(index)??seats[index];
      move.seat=seat?{...seat,desk:false}:{x:0,z:0,y:.9,yaw:view.yaw};
      if(seat) {
        const start=ground(x,y);
        move.offset={x:seat.x-start.x,z:seat.z-start.z};
      }
      if(!crew.has(id)&&!loaded.has(id)){
        createActor(id,unit<=72).then(actor=>{
          if(disposed||carried!==move)return actor.dispose();
          fitActor(actor,id);
          place(actor,-1,'idle');
          move.temp=actor;
          pickup.add(actor.model);
          invalidate();
        }).catch(onError);
      }
    }
  }
  function moveTo(x,y) {
    if(!carried)return;
    if(carried.obj) {
      carried.group.position.set(x,0,y);
      carried.x=x-carried.obj.x;
      carried.z=y-carried.obj.z;
    } else {
      const {offset,seat}=carried;
      const point=ground(x,y,offset?0:seat.y+.8);
      seat.x=point.x+(offset?.x||0);
      seat.z=point.z+(offset?.z||0);
    }
    invalidate();
  }
  function release() {
    if(!carried)return;
    const move=carried;
    carried=undefined;
    move.clear?.();
    move.group?.removeFromParent();
    move.temp?.dispose();
    for (const actor of crew.values())if(actor.model.parent===pickup) {
      scene.add(actor.model);
      level(actor);
    }
    if(move.obj?.id) {rebuild=true;aim();}
    invalidate();
  }

  function tick(now) {
    request = 0;
    if (disposed || !width || !height || document.hidden) return;
    if (!dirty && paused) return;
    try { render(now); }
    catch (error) { onError(error); }
  }

  function setFloor(index,rooms,visit){
    itinerary=visit;
    life.reset();trip=null;rideTime=0;follow=null;endDance();nextDance=elapsed+22;
    errands?.dispose();retry=0;
    building=index<0?rooms:null;floor=index;items=null;
    errands=building?rounds(scene,building):null;
    Object.assign(view,home,building?{pitch:.225,yaw:.19}:null);
    const next=building?{items:[],people:rooms.flatMap(r=>r.people)}:rooms[index];
    populate(next.people,next.items);
    if(building){
      if(visit){trip=visit.trip;trip.actor=trip.index+rooms.slice(0,trip.from).reduce((n,r)=>n+r.people.length,0)}
      else startRide();
    }
    aim();
  }
  function startRide(){
    const start=cycle++%building.length;
    for(let j=0;j<building.length;j++){
      const from=(start+j)%building.length,to=(from+1)%building.length;
      if(errands.occupied(from) || errands.occupied(to))continue;
      const r=building[from];
      for(let k=1;k<=r.people.length;k++){
        const index=(r.people.length-k+cycle-1)%r.people.length;
        const absolute=index+building.slice(0,from).reduce((n,r)=>n+r.people.length,0);
        if(!r.people[index] || r.people[index].spot || cast.reserved(absolute,r.people[index]))continue;
        trip=journey(building,from,index,to,cycle%2===0);
        if(trip?.host && cast.reserved(trip.host.index,plan[trip.host.index]))trip=null;
        if(trip){
          trip.actor=index+building.slice(0,from).reduce((sum,r)=>sum+r.people.length,0);
          rideTime=0;
          return;
        }
      }
    }
  }

  function render(now) {
    const dt = !paused && lastTime ? Math.min((now-lastTime)/1000,.064) : 0;
    lastTime = now;
    elapsed += dt;
    if (cameraChanged) updateCamera();
    const gather=floor===4 && elapsed>nextDance && !carried && !troupe;
    if(gather && !plan.some((p,i)=>p && life.busy(i)))perform(0);
    if(troupe){
      const was=danceTime;
      danceTime+=dt;
      if(was<troupe.start && danceTime>=troupe.start)cast.perform(0);
      if(danceTime>=troupe.finish)endDance();
    }else if(!building)life.tick(dt,plan,carried,(i,p)=>gather || cast.reserved(i,p));
    if(trip && (rideTime+=dt)>trip.duration){
      trip=null;
      if(itinerary){itinerary.returnHome();return}
      startRide();
    }
    if(building && !trip && dt && (retry-=dt)<=0){retry=1.5;startRide()}
    errands?.tick(dt,trip,cast.reserved);
    const passenger=trip && tripPose(trip,rideTime);
    show.begin();
    show.lift(building?.length??1,passenger,elapsed);
    if(passenger?.kind==='ride' && lastPhase!=='ride')effect('lift');
    lastPhase=passenger?.kind;
    const night=clock===0?clamp(.5-.69*Math.cos(elapsed*.038),0,1):clock===2?1:0;
    room.light(night,elapsed);
    if(Math.abs(lastNight-night)>.015){
      canvas.closest('#space')?.style.setProperty('--night',night.toFixed(2));
      lastNight=night;
      canvas.closest("#space")?.toggleAttribute("data-dark",night>.52);
    }
    for(const draw of props)draw(show,elapsed,night,carried?.obj?.id);
    if(weather){
      const height=building?floorHeight*levels.length:11;
      for(let i=0;i<(building?118:60);i++){
        const rain=weather===1;
        const y=height-((i*17.2+elapsed*(rain?12:2))%height);
        const x=-25+(i*29.19)%64+.64*Math.sin(i+elapsed*1.7);
        const z=(!building && floor===4)?-14+(i*8.35)%28:i%3===0?17:-16;
        show.ball(rain?0x91bfce:0xfff9ed,x,y,z,rain?.048:.14,rain?.62:.14,rain?.048:.14);
      }
    }
    if(!carried && (!troupe || (danceTime>=troupe.start && danceTime<=troupe.start+5.6)))
      cast.tick(dt,crew,a=>a.index===trip?.actor || a.index===trip?.host?.index || errands?.busy(a.index) || life.busy(a.index) || (troupe && !troupe.cast.has(a.index)),floor);
    hands.begin();
    if(carried)movingHands.begin();
    for (const actor of crew.values()) {
      let seat=seats[actor.index];
      const rider=carried?.obj?.id===seat.owner;
      const lifted=carried?.id===actor.id;
      const visitor=trip?.actor===actor.index;
      const dancer=troupe?.pose(actor.index,danceTime);
      const errand=errands?.location(actor.index);
      const moving=visitor || !!dancer || !!errand || !!life.location(actor.index);
      if(moving) {
        actor.model.visible=true;
      } else if(actor.wasMoving) level(actor);
      actor.wasMoving=moving;
      if(!actor.model.visible && !lifted && !rider)continue;
      if(lifted || rider) {
        if(actor.model.parent!==pickup)pickup.add(actor.model);
        actor.model.visible=true;
        seat=lifted?carried.seat:{...seat,x:seat.x+carried.x,z:seat.z+carried.z};
      }
      actor.model.rotation.set(0,0,0);
      if(dancer){
        const [sx,sy]=screen(dancer.x,dancer.y+.8,dancer.z);
        const el=document.querySelector('.seat[data-index="'+actor.index+'"]'),home=points[actor.index];
        if(el && home){
          el.style.translate=(sx-home.x)+'px '+(sy-home.y)+'px';
          dancing.add(el);el.classList.add('away');
        }
        seat=dancer;
      }else if(visitor)seat=passenger;
      else if(errand)seat=errand;
      else if(!lifted && !building) seat=life.pose(actor,seat);
      seatActor(actor,seat,dt);
      errands?.animate(actor);
      if(!lifted && !building) life.animate(actor);
      if(!lifted && (seat.walking || (!building && !dancer && moving && !seat.atStop && !seat.falling && seat.y<.19))) show.walk(actor,seat,elapsed);
      const receiving=passenger?.kind==='visit' && (visitor || actor.index===trip.host?.index);
      if(receiving)delivery(show,actor,trip,passenger,visitor);
      const performing=(!moving || (dancer && danceTime>=troupe.start && danceTime<=troupe.start+5.6)) && !lifted && !rider && !life.busy(actor.index) && !errands?.busy(actor.index) && cast.act(actor);
      if(dancer && !dancer.walking && dancer.y===0){
        actor.model.position.y+=.095;
        show.ground(actor,seat,elapsed);
      }else if(seat.walking || (!building && moving && !seat.atStop && seat.y<.19))show.ground(actor,seat);
      if(follow===actor.id && moving && dt){
        const [px,py]=screen(seat.x,seat.y+.81,seat.z);
        if(Math.hypot(px-width/2,py-height/2)>3) {
          view.x+=(px-width/2)/unit*.32;view.y-=(py-height/2)/unit*.32;aim();
        }
      }
      if(!performing && (seat.desk || seat.grips)) (rider?movingHands:hands).add(actor,seat,elapsed+actor.index*.74);
    }
    hands.end();show.end();
    renderer.render(scene,camera);
    if(photo){photo(canvas);photo=null}
    if(carried) {
      if(carried.temp)seatActor(carried.temp,carried.seat,dt);
      movingHands.end();
      renderer.autoClear=false;
      if(carried.obj?.type!=='rug')renderer.clearDepth();
      renderer.render(pickup,camera);
      renderer.autoClear=true;
    }
    dirty = false;
    if (!paused && (crew.size||building||props.length||weather||!clock)) schedule();
  }

  return {
    populate, grab, moveTo, release,setFloor,
    photograph(fn){photo=fn;invalidate()},
    celebrate(id){life.reset();endDance();nextDance=elapsed+24;cast.cue(id);effect('cheer');invalidate()},
    perform,
    climate(sky,mode){weather=sky;clock=mode;invalidate()},
    follow(id){follow=id},
    floorAt(x,y){
      const centers=levels.map((_,i)=>screen(6,i*floorHeight+1,0)[1]);
      return centers.indexOf(centers.reduce((a,b)=>Math.abs(a-y)<Math.abs(b-y)?a:b));
    },
    resize,
    dispose() {
      disposed = true;
      release(); movingHands.dispose();
      plan = [];
      cancelAnimationFrame(request);
      observer.disconnect();
      document.removeEventListener('visibilitychange', visibilityChanged);
      canvas.removeEventListener('webglcontextrestored', aim);
      for (const actor of crew.values()) actor.dispose();
      crew.clear();
      errands?.dispose();show.dispose();life.dispose(); room.dispose(); hands.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
    pause(value) {
      paused = value;
      lastTime = 0;
      if (!paused) for (const actor of crew.values()) place(actor,actor.index,actor.state,false);
      // Keep a paused pose frozen even as the camera changes.
      invalidate();
    },
    reset() { follow=null;Object.assign(view,home,building?{pitch:.225,yaw:.19}:null); aim(); },
    turn(dx,dy) {
      view.yaw = clamp(view.yaw+dx, -.14, 1.17);
      view.pitch = clamp(view.pitch+dy, .25, 1.13);
      aim();
    },
    ground,screen,
    pick(x,y) {
      ray.setFromCamera({x:2*x/width-1,y:1-2*y/height},camera);
      return !building && room.pick(ray);
    },

    findSeat(point,id){return life.seek(point,id,plan);},
    arrive(trip){life.arrive(trip,plan);invalidate();},
    focus(point,magnification) {
      const center=new Vector3(point.x,point.y??1.2,point.z).applyMatrix4(camera.matrixWorldInverse);
      view.x=center.x-framingCenter.x;
      view.y=center.y-framingCenter.y;
      view.zoom=clamp(magnification,.65,8);
      aim();
    },
    zoom(factor,px=width/2,py=height/2) {
      const next=clamp(view.zoom*factor,.65,8);
      const delta=2*halfSize*(1/view.zoom-1/next)/height;
      view.x=clamp(view.x+(px-width/2)*delta,-40,40);
      view.y=clamp(view.y-(py-height/2)*delta,-40,40);
      view.zoom=next;
      if(next<=1) view.x=view.y=0;
      aim();
    },
    pan(dx,dy) {
      follow=null;
      view.x=clamp(view.x-dx/unit,-40,40);
      view.y=clamp(view.y+dy/unit,-40,40);
      aim();
    },
  };
}
