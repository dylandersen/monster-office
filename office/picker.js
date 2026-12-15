// Keep the select as the source of values, disabled options and change events.
export function picker(select,icon) {
  const button=document.createElement('button');
  const list=document.createElement('div');
  const name=select.getAttribute('aria-label');
  select.tabIndex=-1;
  select.setAttribute('aria-hidden','true');
  select.classList.add('picker-source');
  button.id=select.id+'-trigger';
  button.className='picker';
  button.setAttribute('role','combobox');
  button.setAttribute('aria-expanded','false');
  button.setAttribute('aria-controls',list.id=select.id+'-list');
  button.innerHTML='<span></span>'+icon('chevron');
  list.className='choices';
  list.setAttribute('role','listbox');
  list.setAttribute('aria-label',name);
  list.hidden=true;
  select.after(button);
  document.body.append(list);
  let current,options;
  function close(){
    list.hidden=true;
    button.setAttribute('aria-expanded','false');
    button.removeAttribute('aria-activedescendant');
  }
  function sync(){
    button.hidden=select.hidden;
    const label=select.selectedOptions[0]?.textContent??name;
    button.firstChild.textContent=label;
    button.setAttribute('aria-label',label===name?name:name+', '+label);
    close();
  }
  function highlight(i) {
    current=i;
    for(const node of list.children) node.classList.toggle('active',node===list.children[i]);
    const row=list.children[i];
    if(!row)return;
    button.setAttribute('aria-activedescendant',row.id);
    row.scrollIntoView?.({block:'nearest'});
  }
  function commit(){
    const option=options[current];
    close();
    if(!option) return;
    select.selectedIndex=option.index;
    select.dispatchEvent(new Event('change',{bubbles:true}));
    sync();
  }
  function open() {
    options=Array.from(select.options).filter(o=>!o.disabled);
    if(!options.length)return;
    list.replaceChildren(...options.map((option,i)=>{
      const row=document.createElement('div');
      row.id=list.id+'-'+i;
      row.setAttribute('role','option');
      row.setAttribute('aria-selected',String(option.selected));
      row.textContent=option.textContent;
      if(option.selected) row.insertAdjacentHTML('beforeend',icon('check'));
      if(option.value==='empty') row.className='danger';
      row.onpointermove=()=>{if(i!==current)highlight(i);};
      row.onclick=()=>{current=i;commit();button.focus({preventScroll:true});};
      return row;
    }));
    button.setAttribute('aria-expanded','true');
    list.hidden=false;
    const r=button.getBoundingClientRect(), gap=7;
    const below=window.innerHeight-r.bottom-gap-8, above=r.top-gap-8;
    const up=below<Math.min(310,options.length*38+12) && above>below;
    list.style.width=Math.min(window.innerWidth-20,Math.max(184,r.width))+'px';
    list.style.left=Math.max(10,r.right-list.offsetWidth)+'px';
    list.style.maxHeight=Math.min(360,up?above:below)+'px';
    list.style.top=(up?r.top-list.offsetHeight-gap:r.bottom+gap)+'px';
    highlight(Math.max(0,options.findIndex(o=>o.selected)));
  }
  button.onclick=()=>list.hidden?open():close();
  button.onkeydown=e=>{
    if(e.key==='Tab'){close();return;}
    e.stopPropagation();
    if(e.key==='Escape'){close();return;}
    if(!['ArrowDown','ArrowUp','Enter',' ','Home','End'].includes(e.key))return;
    e.preventDefault();
    if(list.hidden){open();return;}
    if(e.key==='Enter'||e.key===' ')return commit();
    const n=options.length;
    highlight(e.key==='Home'?0:e.key==='End'?n-1:(current+(e.key==='ArrowDown'?1:-1)+n)%n);
  };
  document.addEventListener('pointerdown',e=>{
    if(!button.contains(e.target)&&!list.contains(e.target)) close();
  });
  window.addEventListener('resize',close);
  document.addEventListener('scroll',e=>{if(!list.contains(e.target))close();},true);
  select.addEventListener('change',sync);
  sync();
  return sync;
}
