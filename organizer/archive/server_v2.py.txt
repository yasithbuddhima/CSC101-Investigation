"""Local CSC101 web app: public pages, read-only investigations and private control room."""
import os, json, sqlite3, secrets, time, re, hmac, hashlib, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from contextlib import contextmanager, closing
from game import ROOT, DATA, EDITION, LEVELS, build

build()
STATE = DATA / 'competition-v2.db'
MYSTERY = DATA / 'mystery-v2.db'
with closing(sqlite3.connect(MYSTERY)) as source:
    TABLE_SCHEMAS = {}
    for (name,) in source.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
        columns = source.execute('PRAGMA table_info("'+name.replace('"','""')+'")').fetchall()
        TABLE_SCHEMAS[name] = {'name': name, 'columns': [{'name': c[1], 'type': c[2]} for c in columns]}

DISTRACTORS = {
    'brief': ['statements', 'sightings'], 'witness': ['people', 'sightings'],
    'snacks': ['bookings', 'statements'], 'route': ['cameras', 'bookings'],
    'helper': ['messages', 'sightings'], 'final': ['people', 'statements'],
    'clocks': ['protocols', 'sightings', 'bookings'],
    'revisions': ['protocols', 'statements', 'people'],
    'alibi': ['protocols', 'bookings', 'people'],
    'supplies': ['protocols', 'purchases', 'people'],
    'paths': ['protocols', 'cameras', 'sightings'],
    'reunion': ['protocols', 'camera_events', 'statements'],
}
SECRET = os.environ.get('CSC_SECRET', '') or secrets.token_hex(32)
ADMIN = os.environ.get('CSC_ADMIN_TOKEN', '') or secrets.token_urlsafe(24)
LOCK = threading.Lock()
ADMIN_SESSIONS = {}  # hashed session -> expiry; invalidated on server restart
LOGIN_FAILURES = {}

@contextmanager
def db():
    c = sqlite3.connect(STATE, timeout=15)
    c.row_factory = sqlite3.Row
    try:
        with c:
            yield c
    finally:
        c.close()

with db() as c:
    c.executescript('''PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS players(id TEXT PRIMARY KEY,name TEXT,display TEXT UNIQUE,session TEXT,violations INTEGER DEFAULT 0,penalty INTEGER DEFAULT 0,adjustment INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS solves(player TEXT,level TEXT,at REAL,token TEXT,PRIMARY KEY(player,level));
    CREATE TABLE IF NOT EXISTS hints(player TEXT,level TEXT,n INTEGER,PRIMARY KEY(player,level));
    CREATE TABLE IF NOT EXISTS audit(at REAL,player TEXT,kind TEXT,detail TEXT);
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);''')
    if 'adjustment' not in {row[1] for row in c.execute('PRAGMA table_info(players)')}:
        c.execute('ALTER TABLE players ADD COLUMN adjustment INTEGER DEFAULT 0')

def query(sql):
    if not isinstance(sql, str) or len(sql) > 12000:
        raise ValueError('Query must contain at most 12,000 characters.')
    c = sqlite3.connect(f'file:{MYSTERY}?mode=ro', uri=True)
    reads, blocked = set(), []
    deadline = time.monotonic() + 1.5
    def auth(action, a, b, d, t):
        if action == sqlite3.SQLITE_READ:
            reads.add(a)
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_FUNCTION and (b or '').lower() not in ('load_extension', 'readfile', 'writefile'):
            return sqlite3.SQLITE_OK
        if action == getattr(sqlite3, 'SQLITE_RECURSIVE', 33):
            return sqlite3.SQLITE_OK
        blocked.append(action)
        return sqlite3.SQLITE_DENY
    c.set_authorizer(auth)
    c.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
    c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 200000)
    try:
        cur = c.execute(sql)
        rows = cur.fetchmany(501)
        if len(rows) > 500:
            raise ValueError('More than 500 rows. Narrow your query.')
        return [x[0] for x in cur.description or []], [list(x) for x in rows], reads
    except sqlite3.DatabaseError as e:
        if blocked:
            raise PermissionError('Only read-only SELECT queries and supported SQL functions are allowed.') from e
        raise ValueError(str(e)) from e
    finally:
        c.close()

def setting(c, key, default=None):
    row = c.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
    return row[0] if row else default

def put(c, key, value):
    c.execute('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', (key, str(value)))

def clock_state(c):
    raw = setting(c, 'start')
    start = float(raw) if raw is not None else None
    status = setting(c, 'clock_status', 'running' if start is not None else 'waiting')
    if status == 'paused':
        remaining = float(setting(c, 'paused_remaining', '0'))
    elif status == 'stopped':
        remaining = 0
    else:
        remaining = max(0, 5400 - (time.time() - start)) if start is not None else None
        if remaining == 0:
            status = 'ended'
    return {'start': start, 'remaining': remaining, 'status': status}

def leaderboard(c, private=False):
    result = []
    points = {l['id']: l['points'] for l in LEVELS}
    for p in c.execute('SELECT * FROM players'):
        solves = list(c.execute('SELECT level,at FROM solves WHERE player=?', (p['id'],)))
        hints = c.execute('SELECT COALESCE(SUM(n),0) FROM hints WHERE player=?', (p['id'],)).fetchone()[0]
        score = sum(points.get(s['level'], 0) for s in solves) - 25*hints - p['penalty'] + p['adjustment']
        finished = max((s['at'] for s in solves), default=None) if len(solves) == len(LEVELS) else None
        item = {'display': p['display'], 'score': score, 'solved': len(solves), 'finished_at': finished}
        if private:
            item.update(id=p['id'], name=p['name'], hints=hints, penalty=p['penalty'], violations=p['violations'], adjustment=p['adjustment'])
        result.append(item)
    result.sort(key=lambda x: (-x['score'], x['finished_at'] if x['finished_at'] is not None else float('inf'), x['display']))
    for i, item in enumerate(result):
        item['rank'] = i+1
    return result

def snapshot(c, p):
    solved = {r['level']: dict(r) for r in c.execute('SELECT level,at,token FROM solves WHERE player=?', (p['id'],))}
    hints = {r['level']: r['n'] for r in c.execute('SELECT * FROM hints WHERE player=?', (p['id'],))}
    levels = []
    for l in LEVELS:
        unlocked = all(parent in solved for parent in l['parents'])
        names = sorted(set(l['tables']) | set(DISTRACTORS.get(l['id'], [])))
        levels.append({k: l[k] for k in ('id', 'title', 'parents', 'points')} | {
            'unlocked': unlocked, 'prompt': l['prompt'] if unlocked else '',
            'story': l.get('story', '') if unlocked else '', 'solved': l['id'] in solved,
            'token': solved.get(l['id'], {}).get('token'), 'hints': l['hints'][:hints.get(l['id'], 0)],
            'schemas': [TABLE_SCHEMAS[name] for name in names] if unlocked else [],
        })
    return {'edition': EDITION, 'total_levels': len(LEVELS), 'max_points': sum(l['points'] for l in LEVELS),
            'display': p['display'], 'levels': levels, 'leaderboard': leaderboard(c),
            'violations': p['violations'], 'penalty': p['penalty'], **clock_state(c)}

class Handler(BaseHTTPRequestHandler):
    def send(self, obj, status=200, cookie=None):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def cookie_header(self, name, token, clear=False):
        value = f'{name}={token}; HttpOnly; SameSite=Strict; Path=/'
        if clear:
            value += '; Max-Age=0'
        if os.environ.get('CSC_HTTPS') == '1':
            value += '; Secure'
        return value

    def cookie_token(self, name):
        cookies = SimpleCookie()
        cookies.load(self.headers.get('Cookie', ''))
        return cookies[name].value if name in cookies else ''

    def admin_authorized(self):
        digest = hashlib.sha256(self.cookie_token('csc_admin').encode()).hexdigest()
        expiry = ADMIN_SESSIONS.get(digest, 0)
        if expiry <= time.time():
            ADMIN_SESSIONS.pop(digest, None)
            return False
        return True

    def do_GET(self):
        files = {'/': 'index.html', '/investigation': 'investigation.html', '/leaderboard': 'leaderboard.html',
                 '/control-room': 'admin.html', '/style.css': 'style.css', '/app.js': 'app.js',
                 '/reference': 'reference.html'}
        if self.path not in files:
            return self.send({'error': 'Not found'}, 404)
        name = files[self.path]
        self.send_response(200)
        self.send_header('Content-Type', {'html': 'text/html; charset=utf-8', 'css': 'text/css', 'js': 'text/javascript'}[name.split('.')[-1]])
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write((ROOT/'static'/name).read_bytes())

    def admin_request(self, c, data):
        if self.path == '/api/admin/login':
            address = getattr(self, 'client_address', ('local',))[0]
            failures = [at for at in LOGIN_FAILURES.get(address, []) if at > time.time()-60]
            if len(failures) >= 5:
                return self.send({'error': 'Too many failed logins. Try again in one minute.'}, 429)
            if not hmac.compare_digest(str(data.get('admin', '')).strip().encode(), ADMIN.encode()):
                LOGIN_FAILURES[address] = failures + [time.time()]
                return self.send({'error': 'Invalid administrator token'}, 403)
            LOGIN_FAILURES.pop(address, None)
            for digest, expiry in list(ADMIN_SESSIONS.items()):
                if expiry <= time.time():
                    ADMIN_SESSIONS.pop(digest, None)
            token = secrets.token_urlsafe(32)
            ADMIN_SESSIONS[hashlib.sha256(token.encode()).hexdigest()] = time.time()+8*3600
            return self.send({'ok': True}, cookie=self.cookie_header('csc_admin', token))
        if not self.admin_authorized():
            return self.send({'error': 'Administrator sign-in required.'}, 401)
        if self.path == '/api/admin/logout':
            ADMIN_SESSIONS.pop(hashlib.sha256(self.cookie_token('csc_admin').encode()).hexdigest(), None)
            return self.send({'ok': True}, cookie=self.cookie_header('csc_admin', '', clear=True))
        if self.path == '/api/admin/state':
            logs = [dict(r) for r in c.execute('SELECT at,player,kind,detail FROM audit ORDER BY rowid DESC LIMIT 100')]
            return self.send({'users': leaderboard(c, private=True), 'audit': logs, 'total_levels': len(LEVELS), **clock_state(c)})
        if self.path != '/api/admin/action':
            return self.send({'error': 'Not found'}, 404)
        action, clock = data.get('action'), clock_state(c)
        if action == 'start':
            if clock['status'] == 'running':
                return self.send({'ok': True, 'message': 'Clock is already running.', **clock})
            if clock['status'] != 'waiting':
                return self.send({'error': 'Use Resume for a paused clock or Restart for an ended event.'}, 409)
            put(c, 'start', time.time()); put(c, 'clock_status', 'running')
        elif action == 'pause':
            if clock['status'] != 'running':
                return self.send({'error': 'Only a running clock can be paused.'}, 409)
            put(c, 'paused_remaining', clock['remaining']); put(c, 'clock_status', 'paused')
        elif action == 'resume':
            if clock['status'] != 'paused':
                return self.send({'error': 'The clock is not paused.'}, 409)
            put(c, 'start', time.time()-(5400-clock['remaining'])); put(c, 'clock_status', 'running')
        elif action in ('stop', 'restart'):
            if data.get('confirm') != action.upper():
                return self.send({'error': f'Type {action.upper()} to confirm. Scores and progress are kept.'}, 400)
            put(c, 'clock_status', 'stopped' if action == 'stop' else 'running')
            if action == 'restart':
                put(c, 'start', time.time())
        elif action == 'adjust_score':
            delta, reason, player = data.get('delta'), str(data.get('reason', '')).strip(), data.get('player')
            if type(delta) is not int or abs(delta)>10000 or not 3<=len(reason)<=300:
                return self.send({'error': 'Use a whole-number adjustment between -10000 and 10000 and a reason (3–300 characters).'}, 400)
            if not c.execute('SELECT 1 FROM players WHERE id=?', (player,)).fetchone():
                return self.send({'error': 'Participant not found.'}, 404)
            c.execute('UPDATE players SET adjustment=adjustment+? WHERE id=?', (delta, player))
        else:
            return self.send({'error': 'Unknown administrator action.'}, 400)
        c.execute('INSERT INTO audit VALUES(?,?,?,?)', (time.time(), 'organizer', 'admin:'+action,
                    json.dumps({k:v for k,v in data.items() if k in ('player','delta','reason')})))
        c.commit()
        return self.send({'ok': True, 'message': {'start':'Competition started.', 'pause':'Clock paused. Submissions are paused.',
            'resume':'Competition resumed.', 'stop':'Competition stopped. Scores kept.',
            'restart':'New 90-minute clock started. Scores and progress kept.', 'adjust_score':'Score adjusted and audit entry recorded.'}[action], **clock_state(c)})

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 <= length <= 16000:
                return self.send({'error': 'Request too large'}, 413)
            origin = self.headers.get('Origin')
            if origin and origin.split('://')[-1] != self.headers.get('Host'):
                return self.send({'error': 'Cross-origin request rejected'}, 403)
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                return self.send({'error': 'Expected a JSON object.'}, 400)
            with LOCK, db() as c:
                if self.path.startswith('/api/admin/'):
                    return self.admin_request(c, data)
                if self.path == '/api/clock':
                    return self.send(clock_state(c))
                if self.path == '/api/leaderboard':
                    return self.send({'leaderboard': leaderboard(c), 'total_levels': len(LEVELS), 'max_points': sum(l['points'] for l in LEVELS), **clock_state(c)})
                if self.path == '/api/start':
                    return self.send({'error': 'Event controls have moved to the administrator control room.'}, 404)
                if self.path == '/api/register':
                    sid = str(data.get('id', '')).strip().upper()
                    name, display = str(data.get('name', '')).strip(), str(data.get('display', '')).strip()
                    if not re.fullmatch(r'SC/(?:CS/)?20\d{2}/\d{5}', sid) or not 2<=len(name)<=80 or not 2<=len(display)<=40:
                        return self.send({'error': 'Use a valid SC student ID, name (2–80 characters), and display name (2–40 characters).'}, 400)
                    if c.execute('SELECT 1 FROM players WHERE id=?', (sid,)).fetchone():
                        return self.send({'error': 'Already registered. Use your original browser session; ask the organizer if access was lost.'}, 409)
                    token = secrets.token_urlsafe(32)
                    try:
                        c.execute('INSERT INTO players(id,name,display,session) VALUES(?,?,?,?)', (sid, name, display, hashlib.sha256(token.encode()).hexdigest()))
                    except sqlite3.IntegrityError:
                        return self.send({'error': 'Display name is already taken.'}, 409)
                    c.commit()
                    return self.send({'ok': True}, cookie=self.cookie_header('csc_session', token))
                digest = hashlib.sha256(self.cookie_token('csc_session').encode()).hexdigest()
                p = c.execute('SELECT * FROM players WHERE session=?', (digest,)).fetchone()
                if not p:
                    return self.send({'error': 'Please register on the home page first.'}, 401)
                if self.path == '/api/state':
                    return self.send(snapshot(c, p))
                clock = clock_state(c)
                if clock['status'] != 'running' or not clock['remaining'] or clock['remaining'] <= 0:
                    return self.send({'error': 'The competition is not running. Check the event clock.'}, 403)
                level = next((l for l in LEVELS if l['id'] == data.get('level')), None)
                solved = {r[0] for r in c.execute('SELECT level FROM solves WHERE player=?', (p['id'],))}
                if not level or not all(parent in solved for parent in level['parents']):
                    return self.send({'error': 'Level is locked.'}, 403)
                if self.path == '/api/hint':
                    if level['id'] in solved:
                        return self.send({'error': 'This level is already solved.'}, 400)
                    row = c.execute('SELECT n FROM hints WHERE player=? AND level=?', (p['id'], level['id'])).fetchone()
                    n = row[0] if row else 0
                    if n>=len(level['hints']):
                        return self.send({'error': 'All hints already revealed.'}, 400)
                    c.execute('INSERT INTO hints VALUES(?,?,?) ON CONFLICT(player,level) DO UPDATE SET n=excluded.n', (p['id'],level['id'],n+1))
                    return self.send({'hint': level['hints'][n]})
                if self.path not in ('/api/query', '/api/submit'):
                    return self.send({'error': 'Not found'}, 404)
                sql = data.get('sql', '')
                try:
                    columns, rows, reads = query(sql)
                except PermissionError as e:
                    n = p['violations']+1
                    deduction = 10 if n>2 else 0
                    c.execute('UPDATE players SET violations=?,penalty=penalty+? WHERE id=?', (n,deduction,p['id']))
                    c.execute('INSERT INTO audit VALUES(?,?,?,?)', (time.time(),p['id'],'blocked',str(sql)))
                    return self.send({'error': str(e)+f' Warning {n}; {deduction} points deducted.'}, 400)
                except ValueError as e:
                    return self.send({'error': str(e)}, 400)
                c.execute('INSERT INTO audit VALUES(?,?,?,?)', (time.time(),p['id'],'submit' if self.path.endswith('submit') else 'query',sql))
                result = {'columns': columns, 'rows': rows}
                if self.path == '/api/submit':
                    if clock_state(c)['status'] != 'running':
                        return self.send({'error': 'Time is up. This submission was not scored.'}, 403)
                    correct = rows == query(level['solution'])[1] and set(level['tables']).issubset(reads)
                    if correct:
                        flag = 'CSC101{'+hmac.new(SECRET.encode(),(p['id']+':'+level['id']).encode(),hashlib.sha256).hexdigest()[:24]+'}'
                        c.execute('INSERT OR IGNORE INTO solves VALUES(?,?,?,?)', (p['id'],level['id'],time.time(),flag))
                    result.update(correct=correct, message='Evidence accepted. Your map has advanced.' if correct else 'Evidence does not match. Check requested columns, filters and ordering.')
                return self.send(result)
        except (ValueError, KeyError, TypeError):
            return self.send({'error': 'Invalid request'}, 400)
        except Exception:
            self.log_error('Request failed')
            return self.send({'error': 'Server error. Ask the organizer.'}, 500)

if __name__ == '__main__':
    config_path = ROOT/'server-config.json'
    config = json.loads(config_path.read_text()) if config_path.exists() else {}
    host = os.environ.get('CSC_HOST', config.get('host', '127.0.0.1'))
    port = int(os.environ.get('PORT', config.get('port', 8000)))
    print('CSC101 admin token:', ADMIN, flush=True)
    print(f'Listening on {host}:{port}. Local browser: http://127.0.0.1:{port}', flush=True)
    print(f'Private organizer sign-in: http://127.0.0.1:{port}/control-room', flush=True)
    print('WSL LAN access: run configure-wsl-lan.ps1 in Administrator Windows PowerShell, then use the Windows LAN IP.', flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
