"""CSC101:Investigation. Separate practice/competition state; no host shell access."""
import os,json,sqlite3,secrets,time,re,hmac,hashlib,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from contextlib import contextmanager,closing
from urllib.parse import urlsplit
from game import ROOT,DATA,EDITION,TITLE,GAMES,LEVELS,build,evidence_files
from terminal import ClassroomShell,ShellError
build()
# Keep registrations and historical v2 records; new tables namespace all edition-3 scores.
STATE=DATA/'competition-v2.db'
MYSTERIES={key:DATA/f'evidence-{key}-v3.db' for key in GAMES}
MYSTERY=MYSTERIES['competition']
TABLE_SCHEMAS={}
for key,path in MYSTERIES.items():
    with closing(sqlite3.connect(path)) as source:
        TABLE_SCHEMAS[key]={}
        for (name,) in source.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
            columns=source.execute('PRAGMA table_info("'+name.replace('"','""')+'")').fetchall()
            TABLE_SCHEMAS[key][name]={'name':name,'columns':[{'name':c[1],'type':c[2]} for c in columns]}
SECRET=os.environ.get('CSC_SECRET','') or secrets.token_hex(32)
ADMIN=os.environ.get('CSC_ADMIN_TOKEN','') or secrets.token_urlsafe(24)
LOCK=threading.Lock();ADMIN_SESSIONS={};LOGIN_FAILURES={}

@contextmanager
def db():
    c=sqlite3.connect(STATE,timeout=15);c.row_factory=sqlite3.Row
    try:
        with c:yield c
    finally:c.close()
with db() as c:
    c.executescript('''PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS players(id TEXT PRIMARY KEY,name TEXT,display TEXT UNIQUE,session TEXT,violations INTEGER DEFAULT 0,penalty INTEGER DEFAULT 0,adjustment INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS runs(player TEXT,game TEXT,started REAL,completed REAL,violations INTEGER DEFAULT 0,penalty INTEGER DEFAULT 0,adjustment INTEGER DEFAULT 0,score_elapsed REAL DEFAULT 0,terminal TEXT DEFAULT '{}',attempted TEXT DEFAULT '[]',PRIMARY KEY(player,game));
    CREATE TABLE IF NOT EXISTS game_solves(player TEXT,game TEXT,level TEXT,at REAL,elapsed REAL,token TEXT,PRIMARY KEY(player,game,level));
    CREATE TABLE IF NOT EXISTS game_hints(player TEXT,game TEXT,level TEXT,n INTEGER,PRIMARY KEY(player,game,level));
    CREATE TABLE IF NOT EXISTS game_audit(at REAL,player TEXT,game TEXT,kind TEXT,detail TEXT);''')
    if 'adjustment' not in {r[1] for r in c.execute('PRAGMA table_info(players)')}:c.execute('ALTER TABLE players ADD COLUMN adjustment INTEGER DEFAULT 0')

# The competition clock is edition-namespaced; the old pilot timer is never reused.
def setting(c,key,default=None):
    row=c.execute('SELECT value FROM settings WHERE key=?',('v3:'+key,)).fetchone();return row[0] if row else default
def put(c,key,value):c.execute('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',('v3:'+key,str(value)))
def run_record(c,player,game):return c.execute('SELECT * FROM runs WHERE player=? AND game=?',(player,game)).fetchone()
def clock_state(c,game='competition',player=None):
    if game=='tryout':
        run=run_record(c,player,game) if player else None
        elapsed=max(0,(run['completed'] or time.time())-run['started']) if run and run['started'] is not None else 0
        return {'start':run['started'] if run else None,'remaining':None,'elapsed':elapsed,'status':'completed' if run and run['completed'] else 'running' if run else 'ready','count_up':True}
    raw=setting(c,'start');start=float(raw) if raw is not None else None
    status=setting(c,'clock_status','running' if start is not None else 'waiting')
    if status=='paused':remaining=float(setting(c,'paused_remaining','0'))
    elif status=='stopped':remaining=0
    else:
        remaining=max(0,5400-(time.time()-start)) if start is not None else None
        if remaining==0:status='ended'
    elapsed=0 if remaining is None else 5400-remaining
    return {'start':start,'remaining':remaining,'elapsed':elapsed,'status':status,'count_up':False}

def visible_game(c):
    explicit=setting(c,'public_game')
    return explicit if explicit in GAMES else 'competition' if setting(c,'start') is not None else 'tryout'

def query(sql,game='competition'):
    if not isinstance(sql,str) or len(sql)>12000:raise ValueError('Query must contain at most 12,000 characters.')
    c=sqlite3.connect(f'file:{MYSTERIES[game]}?mode=ro',uri=True);reads=set();blocked=[];deadline=time.monotonic()+1.5
    def auth(action,a,b,d,t):
        if action==sqlite3.SQLITE_READ:reads.add(a);return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_SELECT:return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_FUNCTION and (b or '').lower() not in ('load_extension','readfile','writefile'):return sqlite3.SQLITE_OK
        if action==getattr(sqlite3,'SQLITE_RECURSIVE',33):return sqlite3.SQLITE_OK
        blocked.append(action);return sqlite3.SQLITE_DENY
    c.set_authorizer(auth);c.set_progress_handler(lambda:time.monotonic()>deadline,1000);c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,200000)
    try:
        cur=c.execute(sql);rows=cur.fetchmany(501)
        if len(rows)>500:raise ValueError('More than 500 rows. Narrow your query.')
        return [x[0] for x in cur.description or []],[list(r) for r in rows],reads
    except sqlite3.DatabaseError as exc:
        if blocked:raise PermissionError('Only read-only SQL queries are allowed.') from exc
        raise ValueError(str(exc)) from exc
    finally:c.close()

def terminal_check(level,game,code,stdin):
    # Replay from fresh evidence. read tasks are also checked with a second input,
    # so hard-coding the example input does not demonstrate reading a variable.
    def evaluate(value):
        actual=ClassroomShell(evidence_files(game),stdin=value);result=actual.run(code)
        expected=ClassroomShell(evidence_files(game),stdin=value);reference=expected.run(level['solution'])
        correct=result.status==0 and result.stdout==reference.stdout
        correct=correct and set(level['commands'])<=set(actual.commands) and set(level['constructs'])<=actual.constructs
        correct=correct and {actual.resolve('/campus',p) for p in level['files']}<=actual.reads
        correct=correct and all(actual.files.get(path)==expected.files.get(path) for path in level['check_files'])
        if level['check_cwd']:correct=correct and actual.cwd==expected.cwd
        return actual,result,correct
    actual,result,correct=evaluate(stdin)
    if correct and 'read' in level['commands']:
        correct=evaluate('CS LAB\n')[2] and evaluate('Main Library\n')[2]
    return actual,result,correct

def leaderboard(c,game='competition',private=False):
    # Batch aggregate instead of issuing several queries per competitor on every poll.
    points={l['id']:l['points'] for l in GAMES[game]['levels']};totals={}
    for row in c.execute('SELECT player,level FROM game_solves WHERE game=?',(game,)):
        if row['level'] not in points:continue
        score,count=totals.get(row['player'],(0,0));totals[row['player']]=(score+points[row['level']],count+1)
    hint_totals={r['player']:r['n'] for r in c.execute('SELECT player,SUM(n) AS n FROM game_hints WHERE game=? GROUP BY player',(game,))}
    event_clock=clock_state(c) if game=='competition' else None;now=time.time();result=[]
    for p in c.execute('SELECT p.*,r.started,r.completed,r.violations AS rv,r.penalty AS rp,r.adjustment AS ra,r.score_elapsed FROM players p JOIN runs r ON r.player=p.id WHERE r.game=?',(game,)):
        earned,count=totals.get(p['id'],(0,0));hints=hint_totals.get(p['id'],0)
        score=earned-(25*hints if game=='competition' else 0)-p['rp']+p['ra']
        elapsed=event_clock['elapsed'] if event_clock else max(0,(p['completed'] or now)-p['started']) if p['started'] is not None else 0
        item={'display':p['display'],'score':score,'solved':count,'finished_at':p['completed'],'score_elapsed':p['score_elapsed'],'elapsed':elapsed}
        if private:item.update(id=p['id'],name=p['name'],guest=p['id'].startswith('GUEST-'),hints=hints,penalty=p['rp'],violations=p['rv'],adjustment=p['ra'])
        result.append(item)
    result.sort(key=lambda p:(-p['score'],p['score_elapsed'],p['display']))
    for i,p in enumerate(result):p['rank']=i+1
    return result

def snapshot(c,p,game='competition'):
    config=GAMES[game];run=run_record(c,p['id'],game);clock=clock_state(c,game,p['id'])
    solved={r['level']:dict(r) for r in c.execute('SELECT level,at,token FROM game_solves WHERE player=? AND game=?',(p['id'],game))}
    hints={r['level']:r['n'] for r in c.execute('SELECT level,n FROM game_hints WHERE player=? AND game=?',(p['id'],game))}
    attempted=set(json.loads(run['attempted'])) if run else set()
    terminal_states=json.loads(run['terminal']) if run else {}
    available=bool(run) if game=='tryout' else bool(run) and clock['start'] is not None and clock['status']!='waiting'
    levels=[]
    for level in config['levels']:
        tables=sorted(level['tables']);extra=[name for name in TABLE_SCHEMAS[game] if name not in tables][:2]
        levels.append({key:level[key] for key in ('id','title','kind','subject','points','map','leads','short_title')}|{
            'parents':[],'unlocked':available,'solved':level['id'] in solved,'prompt':level['prompt'] if available else '',
            'story':level['story'] if available else '','token':solved.get(level['id'],{}).get('token'),
            'hints':level['hints'][:hints.get(level['id'],0)],'attempted':level['id'] in attempted,
            'schemas':[TABLE_SCHEMAS[game][name] for name in tables+extra] if available and level['kind']=='sql' else [],
            'input_default':level.get('stdin','') if available else '',
            'cwd':terminal_states.get(level['id'],{}).get('cwd','/campus'),
            'script_file':terminal_states.get(level['id'],{}).get('editor_file',level['id']+'.sh'),
            'saved_script':terminal_states.get(level['id'],{}).get('files',{}).get('/campus/work/'+terminal_states.get(level['id'],{}).get('editor_file',level['id']+'.sh'),'') if level['kind']=='shell' else '',
        })
    return {'edition':EDITION,'game':game,'name':config['name'],'description':config['description'],'map_height':config['map_height'],'map_width':config.get('map_width',1800),
            'total_levels':len(levels),'max_points':config['max_points'],'display':p['display'],'guest':p['id'].startswith('GUEST-'),
            'levels':levels,'leaderboard':leaderboard(c,game),'violations':run['violations'] if run else 0,'penalty':run['penalty'] if run else 0,
            'files':sorted(evidence_files(game)) if available else [],'hint_cost':25 if game=='competition' else 0,**clock}

class Handler(BaseHTTPRequestHandler):
    def send(self,obj,status=200,cookie=None):
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store')
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers();self.wfile.write(json.dumps(obj).encode())
    def cookie_header(self,name,token,clear=False):return f'{name}={token}; HttpOnly; SameSite=Strict; Path=/'+('; Max-Age=0' if clear else '')+('; Secure' if os.environ.get('CSC_HTTPS')=='1' else '')
    def cookie_token(self,name):
        cookies=SimpleCookie();cookies.load(self.headers.get('Cookie',''));return cookies[name].value if name in cookies else ''
    def player(self,c):return c.execute('SELECT * FROM players WHERE session=?',(hashlib.sha256(self.cookie_token('csc_session').encode()).hexdigest(),)).fetchone()
    def admin_authorized(self):
        digest=hashlib.sha256(self.cookie_token('csc_admin').encode()).hexdigest()
        if ADMIN_SESSIONS.get(digest,0)<=time.time():ADMIN_SESSIONS.pop(digest,None);return False
        return True
    def do_GET(self):
        path=urlsplit(self.path).path
        files={'/':'index.html','/investigation':'investigation.html','/leaderboard':'leaderboard.html','/control-room':'admin.html','/style.css':'style.css','/app.js':'app.js','/reference':'reference.html','/campus-map.png':'campus-map.png','/campus-map.svg':'campus-map.svg'}
        if path not in files:return self.send({'error':'Not found'},404)
        name=files[path];self.send_response(200);self.send_header('Content-Type',{'html':'text/html; charset=utf-8','css':'text/css','js':'text/javascript','png':'image/png','svg':'image/svg+xml'}[name.split('.')[-1]])
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write((ROOT/'static'/name).read_bytes())
    def audit(self,c,player,game,kind,detail):c.execute('INSERT INTO game_audit VALUES(?,?,?,?,?)',(time.time(),player,game,kind,detail))
    def admin_request(self,c,data):
        if self.path=='/api/admin/login':
            address=getattr(self,'client_address',('local',))[0];failures=[at for at in LOGIN_FAILURES.get(address,[]) if at>time.time()-60]
            if len(failures)>=5:return self.send({'error':'Too many failed logins. Try again in one minute.'},429)
            if not hmac.compare_digest(str(data.get('admin','')).strip().encode(),ADMIN.encode()):LOGIN_FAILURES[address]=failures+[time.time()];return self.send({'error':'Invalid administrator token'},403)
            LOGIN_FAILURES.pop(address,None)
            for key,expiry in list(ADMIN_SESSIONS.items()):
                if expiry<=time.time():ADMIN_SESSIONS.pop(key,None)
            token=secrets.token_urlsafe(32);ADMIN_SESSIONS[hashlib.sha256(token.encode()).hexdigest()]=time.time()+8*3600
            return self.send({'ok':True},cookie=self.cookie_header('csc_admin',token))
        if not self.admin_authorized():return self.send({'error':'Administrator sign-in required.'},401)
        if self.path=='/api/admin/logout':
            ADMIN_SESSIONS.pop(hashlib.sha256(self.cookie_token('csc_admin').encode()).hexdigest(),None)
            return self.send({'ok':True},cookie=self.cookie_header('csc_admin','',True))
        game=data.get('game','competition')
        if game not in GAMES:return self.send({'error':'Unknown game.'},400)
        if self.path=='/api/admin/state':
            logs=[dict(r) for r in c.execute('SELECT at,player,game,kind,detail FROM game_audit ORDER BY rowid DESC LIMIT 100')]
            return self.send({'game':game,'users':leaderboard(c,game,True),'audit':logs,'total_levels':len(GAMES[game]['levels']),'active_game':visible_game(c),**clock_state(c,game)})
        if self.path!='/api/admin/action':return self.send({'error':'Not found'},404)
        action=data.get('action');clock=clock_state(c)
        if action=='adjust_score':
            delta,reason,player=data.get('delta'),str(data.get('reason','')).strip(),data.get('player')
            if type(delta) is not int or delta==0 or abs(delta)>10000 or not 3<=len(reason)<=300:return self.send({'error':'Use an integer adjustment ±10000 with a reason (3–300 characters).'},400)
            if not run_record(c,player,game):return self.send({'error':'Player has not joined this game.'},404)
            c.execute('UPDATE runs SET adjustment=adjustment+?,score_elapsed=? WHERE player=? AND game=?',(delta,clock_state(c,game,player)['elapsed'],player,game))
        elif action=='show_tryout':
            if data.get('confirm')!='SHOW TRYOUT':return self.send({'error':'Confirm SHOW TRYOUT. Competition scoring will stop; results are kept.'},400)
            put(c,'clock_status','stopped');put(c,'public_game','tryout')
        elif game!='competition':return self.send({'error':'Tryout is always open and has no administrator clock.'},400)
        elif action=='start':
            if clock['status']=='running' and visible_game(c)=='competition':return self.send({'ok':True,'message':'Competition is already running.',**clock})
            if clock['status']!='waiting' and visible_game(c)=='competition':return self.send({'error':'Use Resume or Restart for an existing event.'},409)
            put(c,'start',time.time());put(c,'clock_status','running');put(c,'public_game','competition')
        elif action=='pause':
            if clock['status']!='running':return self.send({'error':'Only a running clock can be paused.'},409)
            put(c,'paused_remaining',clock['remaining']);put(c,'clock_status','paused')
        elif action=='resume':
            if clock['status']!='paused':return self.send({'error':'Clock is not paused.'},409)
            put(c,'start',time.time()-(5400-clock['remaining']));put(c,'clock_status','running')
        elif action in ('stop','restart'):
            if data.get('confirm')!=action.upper():return self.send({'error':'Type '+action.upper()+' to confirm. Scores are kept.'},400)
            put(c,'clock_status','stopped' if action=='stop' else 'running')
            if action=='restart':put(c,'start',time.time());put(c,'public_game','competition')
        else:return self.send({'error':'Unknown administrator action.'},400)
        self.audit(c,'organizer',game,'admin:'+action,json.dumps({k:v for k,v in data.items() if k in ('player','delta','reason')}));c.commit()
        return self.send({'ok':True,'message':{'start':'Competition started.','pause':'Competition paused.','resume':'Competition resumed.','stop':'Competition stopped; scores kept.','restart':'New 90-minute competition clock; scores kept.','adjust_score':'Adjustment recorded.','show_tryout':'Tryout is now visible. Competition results are kept.'}[action],**clock_state(c,game)})
    def do_POST(self):
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<=length<=20000:return self.send({'error':'Request too large.'},413)
            origin=self.headers.get('Origin')
            if origin and origin.split('://')[-1]!=self.headers.get('Host'):return self.send({'error':'Cross-origin request rejected.'},403)
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):return self.send({'error':'Expected a JSON object.'},400)
            with LOCK,db() as c:
                if self.path.startswith('/api/admin/'):return self.admin_request(c,data)
                game=data.get('game',visible_game(c))
                if game not in GAMES:return self.send({'error':'Unknown game.'},400)
                p=self.player(c);cookie=None
                current=visible_game(c)
                if self.path=='/api/lobby':
                    cfg=GAMES[current]
                    return self.send({'active_game':current,'name':cfg['name'],'description':cfg['description'],'total_levels':len(cfg['levels']),'max_points':cfg['max_points'],
                        'account':{'display':p['display'],'registered':not p['id'].startswith('GUEST-')} if p else None,**clock_state(c,current,p['id'] if p else None)})
                if self.path=='/api/catalog':return self.send({current:{'name':GAMES[current]['name'],'description':GAMES[current]['description'],'total_levels':len(GAMES[current]['levels']),'max_points':GAMES[current]['max_points'],'timed':GAMES[current]['timed']}})
                if self.path not in ('/api/register','/api/start') and game!=current:
                    return self.send({'error':'New case files are ready. Return to the current event.','code':'game_changed','active_game':current},409)

                if self.path=='/api/register':
                    sid=str(data.get('id','')).strip().upper();name=str(data.get('name','')).strip();display=str(data.get('display','')).strip()
                    if not re.fullmatch(r'SC/(?:CS/)?20\d{2}/\d{5}',sid) or not 2<=len(name)<=80 or not 2<=len(display)<=40:return self.send({'error':'Enter a valid student ID, real name (2–80 chars) and display name (2–40 chars).'},400)
                    if c.execute('SELECT 1 FROM players WHERE id=?',(sid,)).fetchone():return self.send({'error':'Already registered. Use your original browser session or ask the organizer.'},409)
                    try:
                        if p and p['id'].startswith('GUEST-'):
                            old=p['id'];c.execute('UPDATE players SET id=?,name=?,display=? WHERE id=?',(sid,name,display,old))
                            for table in ('runs','game_solves','game_hints'):c.execute(f'UPDATE {table} SET player=? WHERE player=?',(sid,old))
                        else:
                            token=secrets.token_urlsafe(32);c.execute('INSERT INTO players(id,name,display,session) VALUES(?,?,?,?)',(sid,name,display,hashlib.sha256(token.encode()).hexdigest()));cookie=self.cookie_header('csc_session',token)
                        c.execute('INSERT OR IGNORE INTO runs(player,game,started) VALUES(?,?,?)',(sid,'competition',None))
                    except sqlite3.IntegrityError:return self.send({'error':'Display name is already taken.'},409)
                    c.commit();return self.send({'ok':True},cookie=cookie)
                if self.path=='/api/begin':
                    if game=='competition':
                        if not p or p['id'].startswith('GUEST-'):return self.send({'error':'Register your student ID on Home to join the competition.'},401)
                        c.execute('INSERT OR IGNORE INTO runs(player,game,started) VALUES(?,?,?)',(p['id'],game,None));c.commit();return self.send({'ok':True})
                    if not p:
                        display=str(data.get('display','')).strip() or 'Rookie-'+secrets.token_hex(3)
                        if not 2<=len(display)<=40:return self.send({'error':'Display name must be 2–40 characters.'},400)
                        token=secrets.token_urlsafe(32);sid='GUEST-'+secrets.token_hex(12)
                        try:c.execute('INSERT INTO players(id,name,display,session) VALUES(?,?,?,?)',(sid,'',display,hashlib.sha256(token.encode()).hexdigest()))
                        except sqlite3.IntegrityError:return self.send({'error':'Display name is already taken.'},409)
                        p=c.execute('SELECT * FROM players WHERE id=?',(sid,)).fetchone();cookie=self.cookie_header('csc_session',token)
                    c.execute('INSERT OR IGNORE INTO runs(player,game,started) VALUES(?,?,?)',(p['id'],'tryout',time.time()));c.commit();return self.send({'ok':True},cookie=cookie)
                if self.path=='/api/clock':return self.send(clock_state(c,game,p['id'] if p else None))
                if self.path=='/api/leaderboard':return self.send({'game':game,'name':GAMES[game]['name'],'leaderboard':leaderboard(c,game),'total_levels':len(GAMES[game]['levels']),'max_points':GAMES[game]['max_points'],**clock_state(c,game,p['id'] if p else None)})
                if self.path=='/api/start':return self.send({'error':'Use the administrator control room.'},404)
                if not p:return self.send({'error':'Start the tryout or register on Home.'},401)
                if game=='competition' and p['id'].startswith('GUEST-'):return self.send({'error':'Register a student ID to enter the competition.'},401)
                if self.path=='/api/state':return self.send(snapshot(c,p,game))
                run=run_record(c,p['id'],game)
                if not run:return self.send({'error':'Start this game first.'},403)
                clock=clock_state(c,game,p['id'])
                if game=='competition' and clock['status']!='running':return self.send({'error':'The competition is not running.'},403)
                level=next((l for l in GAMES[game]['levels'] if l['id']==data.get('level')),None)
                if not level:return self.send({'error':'Unknown case for this game.'},404)
                if self.path=='/api/restart-tryout':
                    if game!='tryout' or data.get('confirm')!='RESTART TRYOUT':return self.send({'error':'Confirm RESTART TRYOUT. Competition cannot be reset here.'},400)
                    c.execute('DELETE FROM game_solves WHERE player=? AND game=?',(p['id'],game))
                    c.execute('DELETE FROM game_hints WHERE player=? AND game=?',(p['id'],game))
                    c.execute("UPDATE runs SET started=?,completed=NULL,violations=0,penalty=0,adjustment=0,score_elapsed=0,terminal='{}',attempted='[]' WHERE player=? AND game=?",(time.time(),p['id'],game))
                    self.audit(c,p['id'],game,'restart_tryout','Player restarted own practice run; competition unaffected.')
                    return self.send({'ok':True,'message':'Tryout restarted. Its old score and practice progress were cleared; competition is unchanged.'})
                if self.path=='/api/explain':
                    if game!='tryout':return self.send({'error':'Worked solutions are only available in the tryout.'},403)
                    if level['id'] not in json.loads(run['attempted']):return self.send({'error':'Run or submit an attempt first.'},403)
                    return self.send({'explanation':level['explanation'],'solution':level['solution']})
                if self.path=='/api/save-script':
                    code=data.get('code','');filename=data.get('filename',level['id']+'.sh')
                    if level['kind']!='shell' or not isinstance(code,str) or len(code)>12000 or not isinstance(filename,str) or not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]{0,63}',filename):
                        return self.send({'error':'Use a shell case, a script up to 12,000 characters and a simple filename.'},400)
                    terminals=json.loads(run['terminal']);shell=ClassroomShell(evidence_files(game),terminals.get(level['id']))
                    shell.write('/campus/work/'+filename,code);terminals[level['id']]=shell.snapshot();terminals[level['id']]['editor_file']=filename
                    c.execute('UPDATE runs SET terminal=? WHERE player=? AND game=?',(json.dumps(terminals),p['id'],game))
                    return self.send({'ok':True,'path':'/campus/work/'+filename,'characters':len(code)})
                if self.path=='/api/reset-terminal':
                    terminals=json.loads(run['terminal']);terminals.pop(level['id'],None)
                    c.execute('UPDATE runs SET terminal=? WHERE player=? AND game=?',(json.dumps(terminals),p['id'],game));return self.send({'ok':True})
                if self.path=='/api/hint':
                    if c.execute('SELECT 1 FROM game_solves WHERE player=? AND game=? AND level=?',(p['id'],game,level['id'])).fetchone():return self.send({'error':'Case already solved.'},400)
                    row=c.execute('SELECT n FROM game_hints WHERE player=? AND game=? AND level=?',(p['id'],game,level['id'])).fetchone();n=row[0] if row else 0
                    if n>=len(level['hints']):return self.send({'error':'All hints are revealed.'},400)
                    c.execute('INSERT INTO game_hints VALUES(?,?,?,?) ON CONFLICT(player,game,level) DO UPDATE SET n=excluded.n',(p['id'],game,level['id'],n+1))
                    if game=='competition':c.execute('UPDATE runs SET score_elapsed=? WHERE player=? AND game=?',(clock['elapsed'],p['id'],game))
                    return self.send({'hint':level['hints'][n]})
                if self.path not in ('/api/query','/api/submit'):return self.send({'error':'Not found.'},404)
                attempted=set(json.loads(run['attempted']));attempted.add(level['id']);c.execute('UPDATE runs SET attempted=? WHERE player=? AND game=?',(json.dumps(sorted(attempted)),p['id'],game))
                code=data.get('code',data.get('sql',''));stdin=data.get('stdin','')
                if not isinstance(stdin,str) or len(stdin)>4000:return self.send({'error':'Input must be at most 4,000 characters.'},400)
                try:
                    if level['kind']=='sql':
                        columns,rows,reads=query(code,game);result={'kind':'sql','columns':columns,'rows':rows}
                        correct=rows==query(level['solution'],game)[1] and set(level['tables'])<=reads
                    else:
                        terminals=json.loads(run['terminal'])
                        if self.path=='/api/submit':shell,out,correct=terminal_check(level,game,code,stdin)
                        else:
                            shell=ClassroomShell(evidence_files(game),terminals.get(level['id']),stdin);out=shell.run(code);correct=False
                            record=shell.snapshot();record['editor_file']=terminals.get(level['id'],{}).get('editor_file',level['id']+'.sh');terminals[level['id']]=record;c.execute('UPDATE runs SET terminal=? WHERE player=? AND game=?',(json.dumps(terminals),p['id'],game))
                        result={'kind':'terminal','stdout':out.stdout,'exit_status':out.status,'cwd':shell.cwd,'workspace':shell.snapshot()['files']}
                except PermissionError as exc:
                    n=run['violations']+1;deduction=10 if game=='competition' and n>2 else 0
                    c.execute('UPDATE runs SET violations=?,penalty=penalty+? WHERE player=? AND game=?',(n,deduction,p['id'],game))
                    if deduction:c.execute('UPDATE runs SET score_elapsed=? WHERE player=? AND game=?',(clock['elapsed'],p['id'],game))
                    self.audit(c,p['id'],game,'blocked',str(code));return self.send({'error':str(exc)+f' Warning {n}; {deduction} points deducted.'},400)
                except (ValueError,ShellError) as exc:return self.send({'error':str(exc)},400)
                self.audit(c,p['id'],game,'submit' if self.path.endswith('submit') else 'query',str(code))
                if self.path=='/api/submit':
                    inserted=0
                    accepted_clock=clock_state(c,game,p['id'])
                    if game=='competition' and accepted_clock['status']!='running':return self.send({'error':'Time is up. No points were awarded.'},403)
                    if correct:
                        flag='CSC101{'+hmac.new(SECRET.encode(),(p['id']+':'+game+':'+level['id']).encode(),hashlib.sha256).hexdigest()[:24]+'}'
                        inserted=c.execute('INSERT OR IGNORE INTO game_solves VALUES(?,?,?,?,?,?)',(p['id'],game,level['id'],time.time(),accepted_clock['elapsed'],flag)).rowcount
                        if inserted:c.execute('UPDATE runs SET score_elapsed=? WHERE player=? AND game=?',(accepted_clock['elapsed'],p['id'],game))
                        count=c.execute('SELECT COUNT(*) FROM game_solves WHERE player=? AND game=?',(p['id'],game)).fetchone()[0]
                        if count==len(GAMES[game]['levels']):c.execute('UPDATE runs SET completed=COALESCE(completed,?) WHERE player=? AND game=?',(time.time(),p['id'],game))
                    result.update(correct=correct,new_solve=bool(inserted),points_awarded=level['points'] if inserted else 0,message=('Case closed. +'+str(level['points'])+' points.' if inserted else 'This case is already complete.') if correct else 'Not quite. Check the required output, files and techniques; then try again.')
                return self.send(result)
        except (ValueError,KeyError,TypeError):return self.send({'error':'Invalid request.'},400)
        except Exception:
            self.log_error('Request failed');return self.send({'error':'Server error. Ask the organizer.'},500)

if __name__=='__main__':
    config_path=ROOT/'server-config.json';config=json.loads(config_path.read_text()) if config_path.exists() else {}
    host=os.environ.get('CSC_HOST',config.get('host','127.0.0.1'));port=int(os.environ.get('PORT',config.get('port',8000)))
    print(TITLE,flush=True);print('CSC101 admin token:',ADMIN,flush=True)
    print(f'Listening on {host}:{port}. Local browser: http://127.0.0.1:{port}',flush=True)
    print(f'Public pages follow the active event. Competition control room: http://127.0.0.1:{port}/control-room',flush=True)
    print('WSL LAN access: run configure-wsl-lan.ps1 in Administrator Windows PowerShell.',flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
