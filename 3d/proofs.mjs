// Render every GLB from the front, three-quarter back and side. No GPU required.
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {GLTFLoader,OrthographicCamera} from './vendor/stage-runtime.js';
import {SoftwareRenderer} from './software.js';
import {createActor} from './clay.js';
import {monsterList} from '../avatar/monsters.js';
GLTFLoader.prototype.loadAsync=function(url){
 const b=readFileSync(new URL(url));
 return this.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');
};
const size=168;
for(const small of [false,true])for(const first of [0,30]){
  const width=9*size,height=10*size;
  const sheet=Buffer.alloc(width*height*4);
  for(let i=0;i<30;i++){
    const actor=await createActor(monsterList[first+i].id,small);
    const m=actor.model;
    const camera=new OrthographicCamera(-1.025,1.025,1.025,-1.025,.1,10);
    camera.position.set(0,.83,4);
    let x,y;
    const render=new SoftwareRenderer({getContext:()=>({canvas:{},createImageData:(width,height)=>({width,height,data:new Uint8ClampedArray(width*height*4)}),putImageData:({data})=>{
      for(let j=0;j<size;j++)sheet.set(data.subarray(j*size*4,(j+1)*size*4),4*((y+j)*width+x));
    }})});
    render.setPixelRatio(1);render.setSize(size,size);
    for(const [j,angle] of [0,1.2,3.6].entries()){
      m.rotation.y=angle;x=(i%3*3+j)*size;y=Math.floor(i/3)*size;render.render(m,camera);
    }
    actor.dispose();
  }
  const result=spawnSync('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size',width+'x'+height,'-i','-','-frames:v','1',(process.argv[2]||'/tmp')+'/cast-'+first+(small?'-compact':'')+'.png'],{input:sheet});
  if(result.status!==0)throw Error(result.stderr);
}
