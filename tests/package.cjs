// NODE_PATH should point to the separate install of the preview tarball and React.
const assert = require('node:assert/strict');
const {join,dirname}=require('node:path');
const {pathToFileURL}=require('node:url');
const React=require('react');
const {renderToStaticMarkup}=require('react-dom/server');

(async()=>{
  const entry=require.resolve('monster-office');
  const {MonsterOffice}=await import(pathToFileURL(entry));
  const {monsterList}=await import(pathToFileURL(join(dirname(entry),'dist/avatar/monsters.js')));
  const source=await import('../avatar/monsters.js');
  assert.deepEqual(monsterList.map(m=>m.id),source.monsterList.map(m=>m.id));
  let checked=0;
  for(const {id} of monsterList){
    for(const state of ['default','idle','thinking','listening','reading','working','waiting','celebrating','turntable']){
      const html=renderToStaticMarkup(React.createElement(MonsterOffice,{type:id,state}));
      assert.ok(html.includes('type="'+id+'"'));
      assert.ok(html.includes('state="'+(state==='default'?'idle':state)+'"'));
      checked++;
    }
  }
  console.log('React',React.version,checked,'server-rendered combinations');
})().catch(e=>{console.error(e);process.exitCode=1});
