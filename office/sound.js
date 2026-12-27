// Short original sound effects only. Allocate no audio resources until a
// gesture, and let the context sleep whenever the room is hidden.
let ctx,enabled=false;
export function sound(value){
  if(value){
    ctx??=new AudioContext();
    ctx.resume();
  }else ctx?.suspend();
  enabled=value;
  effect('click');
}
export function effect(kind){
  if(!enabled || document.hidden)return;
  const node=ctx.createOscillator(),env=ctx.createGain(),t=ctx.currentTime;
  const bell=kind==='lift';
  node.type=bell?'sine':'triangle';
  node.frequency.setValueAtTime(bell?968:kind==='cheer'?325:520,t);
  node.frequency.exponentialRampToValueAtTime(bell?964:kind==='cheer'?1120:186,t+.12);
  env.gain.setValueAtTime(.0001,t);env.gain.exponentialRampToValueAtTime(.042,t+.009);
  env.gain.exponentialRampToValueAtTime(.0001,t+(bell?.75:.17));
  node.connect(env).connect(ctx.destination);node.start(t);node.stop(t+1);
}
