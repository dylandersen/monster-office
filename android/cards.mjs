// Convert the actual headless Blender views into in-game catalog art.
// Also tile the three views of every model for visual QA. cwebp and ffmpeg
// are build tools. Neither ships in the APK.
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const name=process.argv[2]||'harbor';
const {models}=JSON.parse(readFileSync('art/'+name+'.json'));
const dir='build/proofs/'+name;
const cards='art/'+name;
mkdirSync(cards,{recursive:true});
const list=[];
for(const [id,value] of Object.entries(models)){
  for(const angle of ['card','front','back']){
    const path=resolve(dir,id+'-'+angle+'.png');
    if(!existsSync(path))throw Error('Missing proof '+path);
    list.push(path);
  }
  if(value.spec || name==='hats'){
    execFileSync('cwebp',['-quiet','-metadata','none','-m','6','-q','91',list.at(-3),'-o',cards+'/'+id+'.webp']);
  }
}
for(let i=0;i<list.length;i+=18){
  const batch=list.slice(i,i+18);
  const number=Math.floor(i/18);
  const file=dir+'/proof-'+number+'.txt';
  writeFileSync(file,batch.map(path=>"file '"+path+"'").join('\n')+'\n');
  execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',file,
    '-vf','format=rgba,scale=264:264,tile=3x'+batch.length/3+':padding=4:color=0xDBE7D8@1','-frames:v','1',
    dir+'/sheet-'+number+'.png']);
}
console.log('Checked',list.length,'angles for',Object.keys(models).length,'models.');
