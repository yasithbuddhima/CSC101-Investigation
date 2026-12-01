'use strict';
const $=id=>document.getElementById(id), page=document.body.dataset.page;
let state,selected='brief',busy=false,board=[],adminState,clockDeadline=null,clockStatus='waiting';
const drafts={}, positions={brief:[135,150],witness:[350,100],snacks:[330,330],route:[570,100],helper:[560,330],final:[790,225],clocks:[855,470],revisions:[595,490],alibi:[825,670],supplies:[505,690],paths:[650,835],reunion:[335,850]};
const abbreviations={brief:'The empty stage',witness:'Pawprints',snacks:'The snack trail',route:'Theatre detective',helper:'An accomplice?',final:'The empty bench',clocks:'Camera clocks',revisions:'Nine lives',alibi:'The alibis',supplies:'Emergency kit',paths:'No stairs, machan',reunion:'Bring Malli home'};
async function api(path,data={}){
 const response=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 const result=await response.json();
 if(!response.ok){const error=Error(result.error||'Request failed');error.status=response.status;error.code=result.code;throw error;}return result;
}
function node(tag,text,cls){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;}
function notice(text){if($('notice'))$('notice').textContent=text;}
function updateClock(clock){clockStatus=clock.status||'running';clockDeadline=clock.remaining===null?null:Date.now()+clock.remaining*1000;drawClock();}
function drawClock(){
 if(!$('timer'))return;
 const remaining=Math.max(0,Math.ceil((clockDeadline-Date.now())/1000));
 $('timer').textContent=clockStatus==='waiting'||clockDeadline===null?'Awaiting start':clockStatus==='stopped'?'Event stopped':remaining===0?'Time is up':`${Math.floor(remaining/60)}:${String(remaining%60).padStart(2,'0')}${clockStatus==='paused'?' · paused':''}`;
}
function drawPausedClock(clock){
 updateClock(clock);
 if(clock.status==='paused'){
  const left=Math.max(0,Math.ceil(clock.remaining));
  $('timer').textContent=`${Math.floor(left/60)}:${String(left%60).padStart(2,'0')} · paused`;
 }
}
let pausedRemaining=null;
function syncClock(clock){pausedRemaining=clock.status==='paused'?clock.remaining:null;drawPausedClock(clock);}
function tick(){if(pausedRemaining!==null)drawPausedClock({status:'paused',remaining:pausedRemaining});else drawClock();}
function renderMap(){
 $('map-nodes').replaceChildren();$('map-routes').replaceChildren();
 state.levels.forEach((level,index)=>{
  const [x,y]=positions[level.id];
  level.parents.forEach(parent=>{
   const [px,py]=positions[parent];const path=document.createElementNS('http://www.w3.org/2000/svg','path');
   const mid=(x+px)/2;path.setAttribute('d',`M ${px} ${py} C ${mid} ${py}, ${mid} ${y}, ${x} ${y}`);
   path.setAttribute('class',level.solved?'trail solved':level.unlocked?'trail open':'trail');$('map-routes').append(path);
  });
  const button=node('button',undefined,'map-node '+(level.solved?'solved':level.unlocked?'open':'locked')+(selected===level.id?' selected':''));
  button.type='button';button.disabled=!level.unlocked||busy;button.style.left=`${x/10}%`;button.style.top=`${y/9.5}%`;
  button.setAttribute('aria-label',`${level.title}. ${level.solved?'Solved':level.unlocked?'Available':'Locked'}. ${level.points} points.`);
  button.setAttribute('aria-pressed',String(selected===level.id));
  button.title=level.parents.length?'Requires '+level.parents.map(id=>abbreviations[id]).join(' + '):'Start here';
  button.append(node('span',level.solved?'✓':String(index+1).padStart(2,'0'),'node-pin'),node('span',abbreviations[level.id],'node-name'),node('span',`${level.points} pts · ${level.solved?'solved':level.unlocked?'open':'locked'}`,'node-meta'));
  button.onclick=()=>selectCase(level.id);$('map-nodes').append(button);
 });
}
function renderSchema(level){
 $('schema').replaceChildren();$('schema-count').textContent=`(${level.schemas.length})`;
 level.schemas.forEach(table=>{
  const card=node('div',undefined,'schema-card');card.append(node('h4',table.name));
  const list=node('ul');table.columns.forEach(column=>{const li=node('li');li.append(node('code',column.name),node('span',column.type));list.append(li);});card.append(list);$('schema').append(card);
 });
}
function renderInvestigation(){
 $('signin-required').hidden=true;$('game').hidden=false;syncClock(state);
 $('identity').textContent=state.display;$('progress').textContent=`${state.levels.filter(l=>l.solved).length} / ${state.total_levels}`;
 const level=state.levels.find(l=>l.id===selected);renderMap();
 $('leveltitle').textContent=level.title;$('story').textContent=level.story;$('prompt').textContent=level.prompt;
 $('case-label').textContent=level.solved?'EVIDENCE ACCEPTED':'CASE FILE';$('case-points').textContent=level.points+' points';
 renderSchema(level);$('hints').replaceChildren(...level.hints.map(h=>node('p',h)));
 const active=state.status==='running'&&state.remaining>0;
 $('run').disabled=busy||!active;$('submit').disabled=busy||!active;$('hint').disabled=busy||!active||level.solved||level.hints.length>=2;
}
function selectCase(id){
 if(busy)return;
 if(!state.levels.find(l=>l.id===id)?.unlocked)return;
 drafts[selected]=$('sql').value;selected=id;$('sql').value=drafts[id]||'';
 $('results').replaceChildren();$('resultmsg').textContent='';renderInvestigation();
}
function renderBoard(){
 const query=$('search').value.trim().toLowerCase();$('board').replaceChildren();
 board.filter(p=>p.display.toLowerCase().includes(query)).forEach(p=>{
  const tr=node('tr',undefined,p.rank<=3?'top-rank':'');tr.append(node('td',String(p.rank).padStart(2,'0'),'rank-cell'));
  const person=node('td');person.append(node('span',p.display.slice(0,1).toUpperCase(),'avatar'),node('strong',p.display));tr.append(person,node('td',`${p.solved} / 12`));
  const progress=node('td');const bar=node('div',undefined,'progress-bar');const fill=node('span');fill.style.width=`${p.solved/12*100}%`;bar.append(fill);progress.append(bar);
  tr.append(progress,node('td',p.score.toLocaleString(),'numeric score-cell'));$('board').append(tr);
 });
 $('empty-board').hidden=$('board').children.length>0;$('empty-board').textContent=board.length?'No display names match your search.':'No investigators yet. The first case is waiting.';
 $('board-meta').textContent=`${board.length} registered investigators · 12 case files · 3,150 available points · updated ${new Date().toLocaleTimeString()}`;
 $('podium').replaceChildren();board.slice(0,3).forEach(p=>{
  const card=node('article',undefined,'podium-card place-'+p.rank);
  card.append(node('span',`RANK ${String(p.rank).padStart(2,'0')}`,'eyebrow'),node('div',p.display.slice(0,1).toUpperCase(),'podium-avatar'),node('h2',p.display),node('strong',p.score.toLocaleString(),'podium-score'),node('p',`${p.solved} of 12 cases solved`));$('podium').append(card);
 });
}
async function refresh(){
 try{
  if(page==='admin'){await refreshAdmin();return;}
  if(page==='leaderboard'){const result=await api('leaderboard');board=result.leaderboard;syncClock(result);renderBoard();return;}
  syncClock(await api('clock'));
  try{
   state=await api('state');
   if(page==='home'){$('join').hidden=true;$('returning').hidden=false;$('welcome').textContent=`Welcome back, ${state.display}.`;}
   if(page==='investigation')renderInvestigation();
  }catch(error){if(error.status!==401)throw error;if(page==='investigation'){$('signin-required').hidden=false;$('game').hidden=true;}}
 }catch(error){notice(error.message);}
}
async function execute(submit){
 if(busy)return;busy=true;renderInvestigation();
 try{
  const result=await api(submit?'submit':'query',{level:selected,sql:$('sql').value});$('resultmsg').textContent=result.message||`${result.rows.length} rows returned`;
  const table=node('table'),thead=node('thead'),head=node('tr');result.columns.forEach(column=>head.append(node('th',column)));thead.append(head);table.append(thead);
  const tbody=node('tbody');result.rows.forEach(row=>{const tr=node('tr');row.forEach(value=>tr.append(node('td',value===null?'NULL':String(value))));tbody.append(tr);});table.append(tbody);$('results').replaceChildren(table);await refresh();
 }catch(error){$('resultmsg').textContent=error.message;await refresh();}
 finally{busy=false;if(state)renderInvestigation();}
}
function renderAdminUsers(){
 const filter=$('admin-search').value.toLowerCase();$('admin-users').replaceChildren();
 adminState.users.filter(p=>[p.id,p.name,p.display].some(v=>v.toLowerCase().includes(filter))).forEach(p=>{
  const tr=node('tr');[p.rank,p.id,p.name,p.display,`${p.solved}/12`,p.hints,p.violations,p.penalty,p.adjustment,p.score].forEach(v=>tr.append(node('td',String(v))));$('admin-users').append(tr);
 });
}
async function refreshAdmin(){
 try{
  adminState=await api('admin/state');$('admin-login').hidden=true;$('admin-workspace').hidden=false;syncClock(adminState);
  $('admin-clock-status').textContent=`Event status: ${adminState.status}. Changes apply to every participant.`;
  document.querySelectorAll('[data-action]').forEach(b=>{const action=b.dataset.action;b.disabled=(action==='start'&&adminState.status!=='waiting')||(action==='pause'&&adminState.status!=='running')||(action==='resume'&&adminState.status!=='paused');});
  $('admin-stats').replaceChildren();const stats=[['Investigators',adminState.users.length],['Full completions',adminState.users.filter(p=>p.solved===12).length],['Highest score',adminState.users[0]?.score??0],['Event state',adminState.status]];
  stats.forEach(([label,value])=>{const card=node('div',undefined,'panel');card.append(node('span',label),node('strong',String(value)));$('admin-stats').append(card);});
  renderAdminUsers();const chosen=$('adjust-player').value;$('adjust-player').replaceChildren(...adminState.users.map(p=>{const option=node('option',`${p.id} · ${p.display}`);option.value=p.id;return option;}));if(chosen)$('adjust-player').value=chosen;
  $('admin-audit').replaceChildren(...adminState.audit.map(event=>{const row=node('tr');[new Date(event.at*1000).toLocaleString(),event.player,event.kind,event.detail].forEach(v=>row.append(node('td',v)));return row;}));
 }catch(error){if(error.status===401){$('admin-login').hidden=false;$('admin-workspace').hidden=true;}else throw error;}
}
if(page==='home')$('join').onsubmit=async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{await api('register',Object.fromEntries(new FormData(event.target)));location.assign('/investigation');}catch(error){notice(error.message);}finally{button.disabled=false;}};
if(page==='investigation'){
 $('run').onclick=()=>execute(false);$('submit').onclick=()=>execute(true);
 $('sql').onkeydown=event=>{if((event.ctrlKey||event.metaKey)&&event.key==='Enter'){event.preventDefault();execute(false);}};
 $('hint').onclick=async()=>{if(busy||!confirm('Reveal the next hint for 25 points?'))return;busy=true;renderInvestigation();try{await api('hint',{level:selected});await refresh();}catch(error){notice(error.message);}finally{busy=false;renderInvestigation();}};
 $('next-case').onclick=()=>{const next=state.levels.find(l=>l.unlocked&&!l.solved);if(next)selectCase(next.id);else notice('Every case is solved. Gamage Malli is safe!');};
}
if(page==='leaderboard')$('search').oninput=renderBoard;
if(page==='admin'){
 $('admin-form').onsubmit=async event=>{event.preventDefault();try{await api('admin/login',{admin:$('admin-token').value});$('admin-token').value='';notice('');await refreshAdmin();}catch(error){notice(error.message);}};
 $('admin-logout').onclick=async()=>{try{await api('admin/logout');await refreshAdmin();}catch(error){notice(error.message);}};
 document.querySelectorAll('[data-action]').forEach(button=>button.onclick=async()=>{
  const action=button.dataset.action;const data={action};
  if(['stop','restart'].includes(action)){const typed=prompt(`Type ${action.toUpperCase()} to ${action==='stop'?'close submissions':'start a new 90-minute clock'}. Accounts, scores, hints and progress will be kept.`);if(typed!==action.toUpperCase())return;data.confirm=typed;}
  button.disabled=true;try{const result=await api('admin/action',data);notice(result.message);await refreshAdmin();}catch(error){notice(error.message);}finally{await refreshAdmin().catch(error=>notice(error.message));}
 });
 $('admin-search').oninput=()=>adminState&&renderAdminUsers();
 $('adjust-form').onsubmit=async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{const result=await api('admin/action',{action:'adjust_score',player:$('adjust-player').value,delta:Number($('adjust-delta').value),reason:$('adjust-reason').value});notice(result.message);$('adjust-delta').value='';$('adjust-reason').value='';await refreshAdmin();}catch(error){notice(error.message);}finally{button.disabled=false;}};
}
document.querySelector(`[data-nav="${page}"]`)?.setAttribute('aria-current','page');
refresh();setInterval(refresh,10000);setInterval(tick,1000);
