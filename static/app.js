'use strict';
const $=id=>document.getElementById(id),page=document.body.dataset.page;
let mode=null,state,selected=location.hash.slice(1)||null,busy=false,board=[],catalog={},adminState,adminGame='competition',clock,clockUpdated=0,joinedCompetition=false,initialCaseHandled=false;
const drafts={},inputs={},consoles={};let cutBuffer='',nanoDirty=false,editingId=null,exitAfterWrite=false,nanoMessage='';
const mapView={zoom:1,x:0,y:0,width:0,height:0};
function node(tag,text,cls){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;}
function notice(text){if($('notice'))$('notice').textContent=text;}
function duration(seconds){const n=Math.max(0,Math.floor(seconds||0));return `${Math.floor(n/60)}:${String(n%60).padStart(2,'0')}`;}
function store(key,value){try{sessionStorage.setItem(key,value);}catch{}}
function stored(key){try{return sessionStorage.getItem(key);}catch{return null;}}
function draftKey(id){return `${mode}:${id}:draft`;}
function currentCase(){return state?.levels.find(level=>level.id===selected);}
async function api(path,data={}){
 const response=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...(mode?{game:mode}:{}),...data})});
 const result=await response.json();if(!response.ok){const error=Error(result.error||'Request failed');error.status=response.status;error.code=result.code;error.activeGame=result.active_game;throw error;}return result;
}
function syncClock(value){clock=value;clockUpdated=Date.now();drawClock();}
function drawClock(){
 if(!clock||!$('timer'))return;const delta=(Date.now()-clockUpdated)/1000;
 $('timer').textContent=clock.count_up?(clock.start===null?'Ready when you are':duration(clock.elapsed+(clock.status==='running'?delta:0))+(clock.status==='completed'?' · complete':' elapsed')):
 clock.status==='waiting'?'Getting ready':clock.status==='stopped'?'Event finished':clock.status==='paused'?duration(clock.remaining)+' · paused':Math.max(0,clock.remaining-delta)===0?'Time is up':duration(Math.ceil(clock.remaining-delta))+' remaining';
}
function active(){return state&&(mode==='tryout'||state.status==='running');}
function rememberDraft(){if(!selected||editingId!==selected||!$('sql'))return;drafts[selected]=$('sql').value;inputs[selected]=$('stdin').value;store(draftKey(selected),drafts[selected]);}
function applyLobby(lobby){
 const changed=mode!==null&&mode!==lobby.active_game;
 if(changed){rememberDraft();if($('success-dialog')?.open)$('success-dialog').close();if($('case-dialog')?.open)$('case-dialog').close();state=null;selected=null;editingId=null;catalog={};joinedCompetition=false;initialCaseHandled=false;mapView.zoom=1;mapView.x=mapView.y=0;history.replaceState(null,'',location.pathname);notice('A new set of case files is ready.');}
 mode=lobby.active_game;catalog[mode]=lobby;if(location.search.includes('game='))history.replaceState(null,'',location.pathname+location.hash);const brand=document.querySelector('.brand small');if(brand)brand.textContent=mode==='tryout'?'THE REHEARSAL':'INVESTIGATION';syncClock(lobby);document.body.dataset.game=mode;
 document.title=(mode==='tryout'?'Tryout':'CSC101:Investigation')+' · '+(page==='home'?'Home':page==='leaderboard'?'Standings':'Campus');
 document.querySelectorAll('nav a[data-nav]').forEach(link=>{if(link.dataset.nav!=='home')link.href='/'+link.dataset.nav;if(link.dataset.nav==='investigation')link.textContent=mode==='tryout'?'Tryout':'Investigation';});
 if(page==='home')configureHome(lobby);
 if(page==='leaderboard'){
  document.querySelector('.page-heading .eyebrow').textContent=mode==='tryout'?'THE REHEARSAL / STANDINGS':'CSC101 / LIVE STANDINGS';
  document.querySelector('.page-heading p:not(.eyebrow)').textContent=mode==='tryout'?'Follow your progress as you get to know the campus case files.':'Choose your strongest subjects. Every accepted case contributes points.';
 }
}
function configureHome(lobby){
 const practice=mode==='tryout',registered=!!lobby.account?.registered;
 $('tryout-card').hidden=!practice;$('competition-card').hidden=practice;$('registration').hidden=practice;
 $('home-cases').textContent=lobby.total_levels;$('home-points').textContent=lobby.max_points.toLocaleString();$('home-time').textContent=practice?'Your pace':'90';$('home-time-label').textContent=practice?'explore and practise':'minutes to investigate';
 $('home-start').href=practice?'#tryout-card':'#registration';$('home-start').textContent=practice?'Start a case':'Join the investigation';
 $('join').hidden=registered;$('returning').hidden=!registered;
 if(registered)$('welcome').textContent=`Welcome back, ${lobby.account.display}.`;
}
async function refresh(retry=true){
 try{
  if(page==='admin'){await refreshAdmin();return;}
  applyLobby(await api('lobby'));
  if(page==='home')return;
  if(page==='leaderboard'){const result=await api('leaderboard');board=result.leaderboard;syncClock(result);renderBoard();return;}
  try{
   if(mode==='competition'&&!joinedCompetition){await api('begin');joinedCompetition=true;}
   state=await api('state');renderInvestigation();
  }catch(error){if(error.status!==401)throw error;renderEntry(mode==='tryout'?'Choose a detective alias and open your first case.':'Register on Home to open your investigation.');}
 }catch(error){if(error.code==='game_changed'&&retry){await refresh(false);return;}notice(error.message);}
}
function renderEntry(message){$('signin-required').hidden=false;$('game').hidden=true;$('entry-message').textContent=message;$('tryout-entry').hidden=mode!=='tryout';$('registration-link').hidden=mode==='tryout';}
function renderInvestigation(){
 if(mode==='tryout'&&state.start===null){renderEntry('Your rehearsal case files are ready. Your timer starts when you begin.');return;}
 $('signin-required').hidden=true;$('game').hidden=false;syncClock(state);$('game-title').textContent=mode==='tryout'?'TRYOUT / THE REHEARSAL':'CSC101:INVESTIGATION';
 $('restart-practice').hidden=mode!=='tryout';$('identity').textContent=state.display;$('progress').textContent=`${state.levels.filter(level=>level.solved).length} / ${state.total_levels}`;$('game-description').textContent='Choose a marker. Follow a lead. Find Malli.';
 if(selected&&!state.levels.some(level=>level.id===selected))selected=null;
 renderMap();if($('case-dialog').open&&selected)renderCase();
 if(!initialCaseHandled){initialCaseHandled=true;const id=location.hash.slice(1);if(state.levels.some(level=>level.id===id&&level.unlocked))openCase(id,false);}
}
function fitMap(){
 if(!state||!$('map-viewport'))return;const box=$('map-viewport').getBoundingClientRect();if(!box.width||!box.height)return;
 // Scale uniformly so buildings, labels and paths never become flattened.
 const scale=Math.min(box.width/(state.map_width||1600),box.height/(state.map_height||800));
 mapView.width=(state.map_width||1600)*scale;mapView.height=(state.map_height||800)*scale;const world=$('map-world');world.style.width=mapView.width+'px';world.style.height=mapView.height+'px';world.style.left=(box.width-mapView.width)/2+'px';world.style.top=(box.height-mapView.height)/2+'px';transformMap();
}
function transformMap(){const box=$('map-viewport').getBoundingClientRect();const maxX=Math.max(0,(mapView.width*mapView.zoom-box.width)/2),maxY=Math.max(0,(mapView.height*mapView.zoom-box.height)/2);mapView.x=Math.max(-maxX,Math.min(maxX,mapView.x));mapView.y=Math.max(-maxY,Math.min(maxY,mapView.y));$('map-world').style.transform=`translate(${mapView.x}px,${mapView.y}px) scale(${mapView.zoom})`;}
function zoomMap(delta){mapView.zoom=Math.max(1,Math.min(3.5,mapView.zoom+delta));transformMap();}
function renderMap(){
 const subject=$('subject-filter').value,width=state.map_width||1800,height=state.map_height||1273;
 $('map-nodes').replaceChildren();$('map-routes').replaceChildren();$('map-routes').setAttribute('viewBox',`0 0 ${width} ${height}`);
 state.levels.forEach((level,index)=>{
  if(subject!=='all'&&level.subject!==subject)return;const {x,y}=level.map;
  level.leads.forEach(parent=>{const earlier=state.levels.find(item=>item.id===parent);if(!earlier||(subject!=='all'&&earlier.subject!==subject))return;const route=document.createElementNS('http://www.w3.org/2000/svg','path');route.setAttribute('d',`M ${earlier.map.x} ${earlier.map.y} Q ${(x+earlier.map.x)/2+28} ${(y+earlier.map.y)/2-35} ${x} ${y}`);route.dataset.subject=level.subject;route.setAttribute('class','trail '+(level.solved?'solved':level.unlocked?'open':''));$('map-routes').append(route);});
  const button=node('button',undefined,'map-node '+(level.solved?'solved':level.unlocked?'open':'locked')+(selected===level.id?' selected':''));button.type='button';button.disabled=!level.unlocked;button.style.left=x/width*100+'%';button.style.top=y/height*100+'%';button.dataset.subject=level.subject;button.dataset.level=level.id;button.dataset.title=level.title;
  button.setAttribute('aria-label',`${index+1}. ${level.title}. ${level.subject}. ${level.solved?'Solved':level.points+' points'}`);button.title=`${level.title} · ${level.subject} · ${level.points} points`;
  button.append(node('span',level.solved?'✓':String(index+1).padStart(2,'0'),'node-pin'));button.onclick=()=>openCase(level.id);$('map-nodes').append(button);
 });requestAnimationFrame(fitMap);
}
function renderSchema(level){$('schema').replaceChildren();$('schema-count').textContent=`(${level.schemas.length})`;level.schemas.forEach(table=>{const card=node('div',undefined,'schema-card');card.append(node('h4',table.name));const list=node('ul');table.columns.forEach(column=>{const item=node('li');item.append(node('code',column.name),node('span',column.type));list.append(item);});card.append(list);$('schema').append(card);});}
function consoleFor(id=selected){if(!consoles[id])consoles[id]={cwd:state?.levels.find(level=>level.id===id)?.cwd||'/campus',entries:[],history:[],cursor:0,last:null,readName:null};return consoles[id];}
function renderCase(){
 const level=currentCase();if(!level)return;const sql=level.kind==='sql',linux=level.kind==='linux',shell=level.kind==='shell';
 $('leveltitle').textContent=level.title;$('story').textContent=level.story;$('prompt').textContent=level.prompt;$('case-label').textContent='CSC101 CASE FILE / '+level.id.toUpperCase();$('case-points').textContent=level.solved?'✓ Completed':level.points+' points';
 $('schema-panel').hidden=!sql;$('terminal-files-panel').hidden=sql;$('terminal-input').hidden=!shell;$('text-editor').hidden=linux;$('terminal-app').hidden=!linux;$('editor-label').hidden=linux;
 ['nano-title','line-numbers','nano-status','nano-shortcuts'].forEach(id=>$(id).hidden=!shell);$('text-editor').classList.toggle('nano-editor',shell);
 $('editor-label').textContent=sql?'Your evidence query':'Your investigation script';$('run').hidden=linux;$('run').textContent=sql?'Run query':'Run script';$('submit').textContent=linux?'Submit last command':shell?'Submit script':'Submit evidence';
 $('query-help').textContent=sql?'Ctrl / ⌘ + Enter runs your query. Return the requested columns and ordering.':linux?'Enter runs a command. ↑ / ↓ recall history. Tab completes paths. Submit checks your last successful command in the directory where you ran it.':'Edit your script here. ^O writes the file; ^T runs it; ^X returns to campus. Submit checks the complete script from /campus.';
 $('sql').placeholder=sql?'SELECT ...':'#!/bin/bash\n# Write your investigation script';$('nano-file-title').textContent=level.script_file||level.id+'.sh';
 renderSchema(level);$('terminal-files').replaceChildren(...state.files.map(file=>node('li','/campus/'+file)));$('hints').replaceChildren(...level.hints.map(hint=>node('p',hint)));
 const canRun=active()&&level.unlocked&&!busy;$('run').disabled=!canRun;$('submit').disabled=!canRun;$('terminal-command').disabled=!canRun;
 $('hint').textContent=mode==='tryout'?'Hint':'Hint · −25';$('hint').disabled=!canRun||level.solved||level.hints.length>=2;$('reset-terminal').hidden=sql;$('reset-terminal').disabled=!canRun;$('explain').hidden=mode!=='tryout';$('explain').disabled=busy||!level.attempted;
 if(!(level.id in inputs)&&level.unlocked)inputs[level.id]=level.input_default;if(document.activeElement!==$('stdin'))$('stdin').value=inputs[level.id]??level.input_default;
 if(linux)renderConsole();if(shell)updateNano(false);
}
function openCase(id,push=true){
 if(busy||!state?.levels.some(level=>level.id===id&&level.unlocked))return;rememberDraft();selected=id;
 $('sql').value=drafts[id]??stored(draftKey(id))??currentCase().saved_script??'';editingId=id;$('stdin').value=inputs[id]??currentCase().input_default;$('results').replaceChildren();$('resultmsg').textContent='';$('explanation').hidden=true;$('nano-write-form').hidden=true;nanoDirty=$('sql').value!==(currentCase().saved_script||'');exitAfterWrite=false;nanoMessage='';renderCase();
 if(push)history.pushState(null,'','#'+id);if(!$('case-dialog').open)$('case-dialog').showModal();requestAnimationFrame(()=>currentCase().kind==='linux'?$('terminal-command').focus():$('sql').focus());renderMap();
}
function closeCase(){rememberDraft();if($('case-dialog').open)$('case-dialog').close();}
function celebrate(level,points){$('success-case').textContent=level.title;$('success-points').textContent='+'+points+' points';$('confetti').replaceChildren();for(let i=0;i<28;i++){const piece=node('span');piece.style.setProperty('--x',(i*37%100)+'%');piece.style.setProperty('--delay',(i%7*.08)+'s');piece.style.setProperty('--turn',(i*47)+'deg');piece.style.background=['#a5d58c','#edbd69','#7eb8c9','#f3dfaf'][i%4];$('confetti').append(piece);}$('success-dialog').showModal();}
function showResult(result){
 if(result.kind==='sql'){const table=node('table'),head=node('tr');result.columns.forEach(column=>head.append(node('th',column)));table.append(head);result.rows.forEach(row=>{const line=node('tr');row.forEach(value=>line.append(node('td',value===null?'NULL':String(value))));table.append(line);});$('results').replaceChildren(table);}
 else{$('results').replaceChildren(node('pre',result.stdout||'(no terminal output)','terminal-output'));const files=Object.entries(result.workspace||{});if(files.length){const details=node('details');details.append(node('summary','Working files'));files.forEach(([path,text])=>details.append(node('h4',path),node('pre',text)));$('results').append(details);}}
}
async function execute(submit){
 if(currentCase()?.kind==='linux'){if(submit)await submitCommand();return;}if(busy||!currentCase())return;
 const level=currentCase(),requestMode=mode;rememberDraft();busy=true;renderCase();
 try{const result=await api(submit?'submit':'query',{level:level.id,code:$('sql').value,stdin:$('stdin').value});if(mode!==requestMode)return;$('resultmsg').textContent=result.message||(result.kind==='sql'?`${result.rows.length} rows returned`:`Exit ${result.exit_status}`);showResult(result);await refresh();if(result.new_solve&&mode===requestMode)celebrate(level,result.points_awarded);}
 catch(error){if($('case-dialog').open)$('resultmsg').textContent=error.message;await refresh();}
 finally{busy=false;if(state&&$('case-dialog').open)renderCase();}
}
function renderConsole(){
 const terminal=consoleFor();$('terminal-history').replaceChildren(...terminal.entries.map(entry=>node('pre',entry.text,entry.cls||'')));$('terminal-prompt').textContent=terminal.readName?`${terminal.readName}: `:`malli@csc101:${terminal.cwd}$`;
 $('terminal-history').scrollTop=$('terminal-history').scrollHeight;
}
function consoleLog(text,cls=''){const terminal=consoleFor();terminal.entries.push({text,cls});if(terminal.entries.length>150)terminal.entries.shift();renderConsole();}
async function runCommand(){
 if(busy||currentCase()?.kind!=='linux')return;const terminal=consoleFor(),line=$('terminal-command').value;if(!line.trim()&&!terminal.readName)return;
 const level=currentCase(),requestMode=mode;let code=line,stdin='',before=terminal.cwd;
 $('terminal-command').value='';
 if(terminal.readName){code=terminal.readCode;stdin=line+'\n';terminal.readName=null;consoleLog(line,'terminal-command-line');}
 else{
  terminal.history.push(line);terminal.cursor=terminal.history.length;consoleLog(`malli@csc101:${before}$ ${line}`,'terminal-command-line');
  if(line.trim()==='clear'){terminal.entries=[];renderConsole();return;}
  const read=/^\s*read\s+([A-Za-z_][A-Za-z0-9_]*)\s*$/.exec(line);
  if(read){terminal.readName=read[1];terminal.readCode=line;terminal.last=null;renderConsole();return;}
 }
 busy=true;terminal.last=null;renderCase();
 try{const result=await api('query',{level:level.id,code,stdin});if(mode!==requestMode)return;terminal.cwd=result.cwd;if(result.stdout)consoleLog(result.stdout);if(result.exit_status===0)terminal.last={code,stdin,cwd:before};else consoleLog(`exit ${result.exit_status}`,'terminal-error');await refresh();}
 catch(error){if(mode===requestMode)consoleLog(error.message,'terminal-error');await refresh();}
 finally{busy=false;if(state&&$('case-dialog').open){renderCase();$('terminal-command').focus();}}
}
function quoteShell(text){return "'"+text.replaceAll("'","'\\''")+"'";}
async function submitCommand(){
 if(busy||!currentCase())return;const terminal=consoleFor(),last=terminal.last;if(!last){consoleLog('Run a successful command before submitting.','terminal-error');return;}
 const level=currentCase(),requestMode=mode,code=(last.cwd==='/campus'?'':`cd ${quoteShell(last.cwd)}\n`)+last.code;busy=true;renderCase();
 try{const result=await api('submit',{level:level.id,code,stdin:last.stdin});if(mode!==requestMode)return;consoleLog(result.message,result.correct?'terminal-success':'terminal-error');$('resultmsg').textContent=result.message;await refresh();if(result.new_solve&&mode===requestMode)celebrate(level,result.points_awarded);}
 catch(error){if(mode===requestMode)consoleLog(error.message,'terminal-error');await refresh();}
 finally{busy=false;if(state&&$('case-dialog').open)renderCase();}
}
function completeCommand(){
 const input=$('terminal-command'),value=input.value,parts=value.split(/\s+/),word=parts.at(-1)||'',terminal=consoleFor();let choices=[];
 if(parts.length===1)choices=['pwd','ls','cd','cat','head','tail','grep','find','sort','uniq','wc','echo','printf','read','mkdir','touch','cp','mv','rm','help','clear'];
 else{
  const files=state.files.map(file=>'/campus/'+file),paths=new Set(['/campus/','/campus/work/']);
  files.forEach(file=>{paths.add(file);let slash=file.lastIndexOf('/');while(slash>0){paths.add(file.slice(0,slash+1));slash=file.lastIndexOf('/',slash-1);}});
  choices=[...paths].map(path=>word.startsWith('/')?path:path.startsWith(terminal.cwd+'/')?path.slice(terminal.cwd.length+1):path);
 }
 const matches=choices.filter(choice=>choice.startsWith(word));if(!matches.length)return;let prefix=matches[0];matches.slice(1).forEach(match=>{while(!match.startsWith(prefix))prefix=prefix.slice(0,-1);});
 if(prefix!==word)input.value=value.slice(0,value.length-word.length)+prefix+(matches.length===1&&!prefix.endsWith('/')?' ':'');else if(matches.length>1)consoleLog(matches.join('  '));
}
function updateNano(changed=true){
 if(changed){nanoDirty=true;nanoMessage='';rememberDraft();}
 const area=$('sql'),lines=area.value.split('\n').length,current=area.value.slice(0,area.selectionStart).split('\n').length;
 $('line-numbers').textContent=Array.from({length:lines},(_,i)=>i+1).join('\n');$('line-numbers').scrollTop=area.scrollTop;$('nano-modified').textContent=nanoDirty?'Modified':'Saved';$('nano-status').textContent=nanoMessage||`[ Line ${current} of ${lines} ]`;
}
function openWriteOut(){if(!active())return;$('nano-write-form').hidden=false;$('nano-filename').value=currentCase().script_file||currentCase().id+'.sh';$('nano-filename').focus();$('nano-filename').select();}
async function saveNano(){
 if(!currentCase()||busy)return;try{const result=await api('save-script',{level:selected,code:$('sql').value,filename:$('nano-filename').value});nanoDirty=false;rememberDraft();$('nano-write-form').hidden=true;await refresh();nanoMessage=`[ Wrote ${result.characters} characters to ${result.path} ]`;$('nano-status').textContent=nanoMessage;if(exitAfterWrite){exitAfterWrite=false;closeCase();}else $('sql').focus();}
 catch(error){await refresh();if($('case-dialog').open)$('nano-status').textContent=error.message;else notice(error.message);}
}
function nanoAction(action){
 const area=$('sql');
 if(action==='write'){exitAfterWrite=false;openWriteOut();return;}
 if(action==='run'){execute(false);return;}
 if(action==='exit'){
  if(nanoDirty&&confirm('Write the script before returning to campus?')){exitAfterWrite=true;openWriteOut();return;}closeCase();return;
 }
 if(action==='help'){$('nano-status').textContent='^O writes your file. ^T runs it. ^X returns to campus. Alt+W searches. Your draft is kept while browsing cases.';return;}
 if(action==='search'){
  const term=prompt('Search in this script:');if(!term)return;let found=area.value.indexOf(term,area.selectionEnd);if(found<0)found=area.value.indexOf(term);if(found<0){$('nano-status').textContent='[ Text not found ]';return;}area.focus();area.setSelectionRange(found,found+term.length);return;
 }
 if(action==='cut'){const start=area.value.lastIndexOf('\n',area.selectionStart-1)+1;let end=area.value.indexOf('\n',area.selectionStart);end=end<0?area.value.length:end+1;cutBuffer=area.value.slice(start,end);area.setSelectionRange(start,end);area.setRangeText('',start,end,'start');}
 if(action==='paste'&&cutBuffer)area.setRangeText(cutBuffer,area.selectionStart,area.selectionEnd,'end');
 area.focus();updateNano(true);
}
function renderBoard(){
 const cfg=catalog[mode],query=$('search').value.trim().toLowerCase();$('time-heading').textContent=mode==='tryout'?'Personal elapsed':'Time at score';$('board').replaceChildren();
 board.filter(p=>p.display.toLowerCase().includes(query)).forEach(p=>{const row=node('tr',undefined,p.rank<=3?'top-rank':'');row.append(node('td',String(p.rank).padStart(2,'0'),'rank-cell'));const person=node('td');person.append(node('span',p.display.slice(0,1).toUpperCase(),'avatar'),node('strong',p.display));row.append(person,node('td',`${p.solved} / ${cfg.total_levels}`));const progress=node('td'),bar=node('div',undefined,'progress-bar'),fill=node('span');fill.style.width=p.solved/cfg.total_levels*100+'%';bar.append(fill);progress.append(bar);row.append(progress,node('td',duration(mode==='tryout'?p.elapsed:p.score_elapsed)),node('td',p.score.toLocaleString(),'numeric score-cell'));$('board').append(row);});
 $('empty-board').hidden=$('board').children.length>0;$('empty-board').textContent=board.length?'No names match your search.':'The first investigator has yet to make a mark.';$('board-meta').textContent=`${cfg.name} · ${board.length} investigators · ${cfg.total_levels} cases · updated ${new Date().toLocaleTimeString()}`;
 $('podium').replaceChildren();board.slice(0,3).forEach(p=>{const card=node('article',undefined,'podium-card place-'+p.rank);card.append(node('span',`RANK ${String(p.rank).padStart(2,'0')}`,'eyebrow'),node('div',p.display.slice(0,1).toUpperCase(),'podium-avatar'),node('h2',p.display),node('strong',p.score.toLocaleString(),'podium-score'),node('p',`${p.solved} of ${cfg.total_levels} cases · ${duration(p.score_elapsed)}`));$('podium').append(card);});
}
function renderAdminUsers(){const filter=$('admin-search').value.toLowerCase();$('admin-users').replaceChildren();adminState.users.filter(p=>[p.id,p.name,p.display].some(value=>value.toLowerCase().includes(filter))).forEach(p=>{const row=node('tr');[p.rank,p.id,p.name||'(guest)',p.display,`${p.solved}/${adminState.total_levels}`,p.hints,p.violations,p.penalty,p.adjustment,p.score].forEach(value=>row.append(node('td',String(value))));$('admin-users').append(row);});}
async function refreshAdmin(){
 try{adminState=await api('admin/state',{game:adminGame});$('admin-login').hidden=true;$('admin-workspace').hidden=false;syncClock(adminState);$('admin-clock-status').textContent=`Competition: ${adminState.status}. Participants currently see ${adminState.active_game==='tryout'?'the tryout':'the investigation'}.`;
 document.querySelectorAll('[data-action]').forEach(button=>{const action=button.dataset.action;button.disabled=adminGame!=='competition'&&action!=='show_tryout'||action==='start'&&adminState.status!=='waiting'&&adminState.active_game==='competition'||action==='pause'&&adminState.status!=='running'||action==='resume'&&adminState.status!=='paused';});
 $('admin-stats').replaceChildren();[['Investigators',adminState.users.length],['Full completions',adminState.users.filter(p=>p.solved===adminState.total_levels).length],['Highest score',adminState.users[0]?.score??0],['Game',adminGame]].forEach(([label,value])=>{const card=node('div',undefined,'panel');card.append(node('span',label),node('strong',String(value)));$('admin-stats').append(card);});renderAdminUsers();const chosen=$('adjust-player').value;$('adjust-player').replaceChildren(...adminState.users.map(p=>{const option=node('option',`${p.id} · ${p.display}`);option.value=p.id;return option;}));if(chosen)$('adjust-player').value=chosen;
 $('admin-audit').replaceChildren(...adminState.audit.map(event=>{const row=node('tr');[new Date(event.at*1000).toLocaleString(),event.player,`${event.game} / ${event.kind}`,event.detail].forEach(value=>row.append(node('td',value)));return row;}));
 }catch(error){if(error.status===401){$('admin-login').hidden=false;$('admin-workspace').hidden=true;}else throw error;}
}
if(page==='home'){
 $('join').onsubmit=async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{await api('register',Object.fromEntries(new FormData(event.target)));location.assign('/investigation');}catch(error){notice(error.message);await refresh();}finally{button.disabled=false;}};
 $('tryout-form').onsubmit=async event=>{event.preventDefault();try{await api('begin',{game:'tryout',display:$('tryout-display').value});location.assign('/investigation');}catch(error){notice(error.message);await refresh();}};
}
if(page==='investigation'){
 new ResizeObserver(fitMap).observe($('map-viewport'));
 let drag=null;const viewport=$('map-viewport');
 viewport.onpointerdown=event=>{if(event.target.closest('button'))return;drag={x:event.clientX,y:event.clientY,px:mapView.x,py:mapView.y};viewport.setPointerCapture(event.pointerId);};
 viewport.onpointermove=event=>{if(!drag)return;mapView.x=drag.px+event.clientX-drag.x;mapView.y=drag.py+event.clientY-drag.y;transformMap();};viewport.onpointerup=viewport.onpointercancel=()=>{drag=null;};
 viewport.addEventListener('wheel',event=>{if(event.ctrlKey){event.preventDefault();zoomMap(event.deltaY<0?.15:-.15);}},{passive:false});
 viewport.onkeydown=event=>{if(event.target.closest('button'))return;if(['+','=','-'].includes(event.key)){event.preventDefault();zoomMap(event.key==='-'?-.25:.25);}else if(event.key.startsWith('Arrow')){event.preventDefault();if(event.key==='ArrowLeft')mapView.x+=40;if(event.key==='ArrowRight')mapView.x-=40;if(event.key==='ArrowUp')mapView.y+=40;if(event.key==='ArrowDown')mapView.y-=40;transformMap();}};
 $('zoom-in').onclick=()=>zoomMap(.25);$('zoom-out').onclick=()=>zoomMap(-.25);$('map-reset').onclick=()=>{mapView.zoom=1;mapView.x=mapView.y=0;fitMap();};
 $('case-back').onclick=closeCase;$('case-dialog').addEventListener('close',()=>{rememberDraft();history.replaceState(null,'',location.pathname);document.querySelector(`[data-level="${selected}"]`)?.focus();});
 $('case-dialog').addEventListener('cancel',event=>{if(!$('nano-write-form').hidden){event.preventDefault();$('nano-write-form').hidden=true;$('sql').focus();}else rememberDraft();});
 $('success-map').onclick=()=>{$('success-dialog').close();closeCase();};$('success-stay').onclick=()=>$('success-dialog').close();
 $('run').onclick=()=>execute(false);$('submit').onclick=()=>execute(true);
 $('stdin').oninput=()=>{if(selected)inputs[selected]=$('stdin').value;};
 $('sql').oninput=()=>currentCase()?.kind==='shell'?updateNano(true):rememberDraft();$('sql').onscroll=()=>{$('line-numbers').scrollTop=$('sql').scrollTop;};$('sql').onclick=()=>{if(currentCase()?.kind==='shell')updateNano(false);};
 $('sql').onkeydown=event=>{if((event.ctrlKey||event.metaKey)&&event.key==='Enter'){event.preventDefault();execute(false);return;}if(currentCase()?.kind!=='shell')return;if(event.key==='Tab'){event.preventDefault();$('sql').setRangeText('  ',$('sql').selectionStart,$('sql').selectionEnd,'end');updateNano(true);return;}const actions={o:'write',s:'write',x:'exit',g:'help',w:'search',k:'cut',u:'paste',t:'run'};if(event.ctrlKey&&actions[event.key.toLowerCase()]){event.preventDefault();nanoAction(actions[event.key.toLowerCase()]);}else if(event.altKey&&event.key.toLowerCase()==='w'){event.preventDefault();nanoAction('search');}};
 document.querySelectorAll('[data-nano]').forEach(button=>button.onclick=()=>nanoAction(button.dataset.nano));$('nano-write-form').onsubmit=event=>{event.preventDefault();saveNano();};$('nano-write-cancel').onclick=()=>{$('nano-write-form').hidden=true;$('sql').focus();};
 $('terminal-form').onsubmit=event=>{event.preventDefault();runCommand();};
 $('terminal-command').onkeydown=event=>{const terminal=consoleFor();if(event.key==='ArrowUp'||event.key==='ArrowDown'){event.preventDefault();terminal.cursor=Math.max(0,Math.min(terminal.history.length,terminal.cursor+(event.key==='ArrowUp'?-1:1)));$('terminal-command').value=terminal.history[terminal.cursor]||'';}else if(event.key==='Tab'){event.preventDefault();completeCommand();}else if(event.ctrlKey&&event.key.toLowerCase()==='l'){event.preventDefault();terminal.entries=[];renderConsole();}else if(event.ctrlKey&&event.key.toLowerCase()==='c'&&$('terminal-command').selectionStart===$('terminal-command').selectionEnd){event.preventDefault();$('terminal-command').value='';terminal.readName=null;consoleLog('^C');}};
 $('tryout-entry').onsubmit=async event=>{event.preventDefault();try{await api('begin',{game:'tryout',display:$('tryout-entry-name').value});await refresh();}catch(error){notice(error.message);await refresh();}};
 $('hint').onclick=async()=>{if(busy||mode==='competition'&&!confirm('Reveal a hint for 25 points?'))return;busy=true;try{await api('hint',{level:selected});await refresh();}catch(error){notice(error.message);await refresh();}finally{busy=false;if(state&&$('case-dialog').open)renderCase();}};
 $('explain').onclick=async()=>{try{const result=await api('explain',{level:selected});$('explanation').hidden=false;$('explanation-text').textContent=result.explanation;$('explanation-code').textContent=result.solution;}catch(error){notice(error.message);await refresh();}};
 $('reset-terminal').onclick=async()=>{if(!confirm('Reset this case’s working files, directory and variables? Your points are kept.'))return;try{await api('reset-terminal',{level:selected});delete consoles[selected];await refresh();if(currentCase()?.kind==='linux')renderConsole();$('resultmsg').textContent='Workspace reset to /campus.';}catch(error){notice(error.message);await refresh();}};
 $('restart-practice').onclick=async()=>{if(!confirm('Restart your tryout? Its points, hints, workspaces and progress will be cleared.'))return;try{await api('restart-tryout',{level:state.levels[0].id,confirm:'RESTART TRYOUT'});try{for(const key of Object.keys(sessionStorage))if(key.startsWith('tryout:'))sessionStorage.removeItem(key);}catch{}location.assign('/investigation');}catch(error){notice(error.message);await refresh();}};
 $('subject-filter').onchange=()=>renderMap();$('next-case').onclick=()=>{const subject=$('subject-filter').value;const next=state?.levels.find(level=>level.unlocked&&!level.solved&&(subject==='all'||level.subject===subject));if(next)openCase(next.id);else notice('No unsolved cases in this selection.');};
 window.addEventListener('popstate',()=>{const id=location.hash.slice(1);if(id&&state?.levels.some(level=>level.id===id))openCase(id,false);else closeCase();});
}
if(page==='leaderboard')$('search').oninput=renderBoard;
if(page==='admin'){
 $('admin-form').onsubmit=async event=>{event.preventDefault();try{await api('admin/login',{admin:$('admin-token').value});$('admin-token').value='';notice('');await refreshAdmin();}catch(error){notice(error.message);}};
 $('admin-logout').onclick=async()=>{try{await api('admin/logout');await refreshAdmin();}catch(error){notice(error.message);}};
 $('admin-game').onchange=async()=>{adminGame=$('admin-game').value;await refreshAdmin().catch(error=>notice(error.message));};
 document.querySelectorAll('[data-action]').forEach(button=>button.onclick=async()=>{const action=button.dataset.action,data={game:'competition',action};if(['stop','restart','show_tryout'].includes(action)){const required=action==='show_tryout'?'SHOW TRYOUT':action.toUpperCase();const text=action==='show_tryout'?'show the tryout and stop competition scoring':action==='stop'?'stop competition submissions':'start a new 90-minute competition clock';if(prompt(`Type ${required} to ${text}. Scores and progress are kept.`)!==required)return;data.confirm=required;}button.disabled=true;try{notice((await api('admin/action',data)).message);}catch(error){notice(error.message);}finally{await refreshAdmin().catch(error=>notice(error.message));}});
 $('admin-search').oninput=()=>adminState&&renderAdminUsers();$('adjust-form').onsubmit=async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{const result=await api('admin/action',{game:adminGame,action:'adjust_score',player:$('adjust-player').value,delta:Number($('adjust-delta').value),reason:$('adjust-reason').value});notice(result.message);$('adjust-delta').value='';$('adjust-reason').value='';await refreshAdmin();}catch(error){notice(error.message);}finally{button.disabled=false;}};
}
document.querySelector(`[data-nav="${page}"]`)?.setAttribute('aria-current','page');refresh();setInterval(refresh,5000);setInterval(drawClock,1000);
