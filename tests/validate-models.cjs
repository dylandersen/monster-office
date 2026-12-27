// NODE_PATH must include gltf-validator. Check binary accessors as well as metadata.
const {validateBytes}=require('gltf-validator');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
  const root=path.resolve(__dirname,'../3d/models');
  const files=fs.readdirSync(root,{recursive:true}).filter(f=>f.endsWith('.glb'));
  const ids=new Set();
  let errors=0,warnings=0;
  for(const f of files){
    const {issues}=await validateBytes(new Uint8Array(fs.readFileSync(path.join(root,f))),{uri:f});
    errors+=issues.numErrors;
    warnings+=issues.numWarnings;
    if(issues.numErrors || issues.numWarnings)console.log(f,issues.messages.slice(0,2));
    ids.add(path.basename(f));
  }
  console.log(ids.size,'characters,',files.length,'GLBs,',errors,'errors,',warnings,'warnings');
  assert.equal(ids.size,60);
  for(const id of ids)assert.equal(files.filter(f=>path.basename(f)===id).length,2);
  assert.equal(errors+warnings,0);
})().catch(e=>{console.error(e);process.exitCode=1});
