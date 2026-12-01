"""Exercise real request handlers without opening a network socket."""
import io,json,sqlite3,tempfile,unittest
from http.cookies import SimpleCookie
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import test_support
import server
class FlowTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.original=server.STATE
  with server.db() as source,sqlite3.connect(Path(self.temp.name)/'state.db') as target:
   source.backup(target)
   for table in ('players','solves','hints','audit','settings'):target.execute('DELETE FROM '+table)
  target.close()
  server.STATE=Path(self.temp.name)/'state.db'
  self.cookie=''
  server.ADMIN_SESSIONS.clear();server.LOGIN_FAILURES.clear()
 def tearDown(self):server.STATE=self.original;self.temp.cleanup()
 def post(self,path,data=None):
  h=object.__new__(server.Handler);body=json.dumps(data or {}).encode();h.path='/api/'+path
  h.headers={'Content-Length':str(len(body)),'Cookie':self.cookie};h.rfile=io.BytesIO(body);h.wfile=io.BytesIO()
  result={'status':200,'headers':{}}
  h.send_response=lambda status:result.update(status=status)
  h.send_header=lambda key,value:result['headers'].update({key:value})
  h.end_headers=lambda:None
  h.log_error=lambda *args:None
  h.do_POST()
  if 'Set-Cookie' in result['headers']:
   c=SimpleCookie();c.load(self.cookie);c.load(result['headers']['Set-Cookie']);self.cookie='; '.join(k+'='+v.value for k,v in c.items() if v.value)
  return result['status'],json.loads(h.wfile.getvalue())
 def register(self,suffix='14250'):
  self.assertEqual(self.post('register',{'id':'SC/2024/'+suffix,'name':'Test Student','display':'Investigator '+suffix})[0],200)
 def admin_login(self,token=None):self.assertEqual(self.post('admin/login',{'admin':token or server.ADMIN})[0],200)
 def start(self):
  self.admin_login()
  self.assertEqual(self.post('admin/action',{'action':'start'})[0],200)
 def test_complete_branching_event_and_hint_charge(self):
  self.register();self.start()
  self.assertEqual(self.post('submit',{'level':'reunion','sql':'SELECT 1'})[0],403)
  self.assertEqual(self.post('hint',{'level':'brief'})[0],200)
  for l in server.LEVELS:
   status,result=self.post('submit',{'level':l['id'],'sql':l['solution']})
   self.assertEqual(status,200);self.assertTrue(result['correct'],l['id'])
  _,state=self.post('state');self.assertEqual(state['total_levels'],12)
  self.assertEqual(state['leaderboard'][0]['score'],3125)
  self.assertEqual(len({l['token'] for l in state['levels']}),12)
  self.assertTrue(all(l['solved'] for l in state['levels']))
  self.assertEqual(self.post('hint',{'level':'brief'})[0],400)
  self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})
  self.assertEqual(self.post('state')[1]['leaderboard'][0]['score'],3125)
 def test_receipts_are_account_bound(self):
  self.start();tokens=[]
  for sid in ['14250','14251']:
   self.cookie='';self.register(sid);self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})
   tokens.append(self.post('state')[1]['levels'][0]['token'])
  self.assertNotEqual(*tokens)
 def test_warnings_then_penalty_but_not_syntax_errors(self):
  self.register();self.start()
  self.post('query',{'level':'brief','sql':'SELEC broken'})
  self.assertEqual(self.post('state')[1]['violations'],0)
  for i in range(3):self.assertEqual(self.post('query',{'level':'brief','sql':'DELETE FROM people'})[0],400)
  state=self.post('state')[1];self.assertEqual(state['violations'],3);self.assertEqual(state['penalty'],10)
 def test_deadline_and_hidden_prompts(self):
  self.register()
  state=self.post('state')[1];self.assertIsNone(state['remaining'])
  self.assertEqual(next(l for l in state['levels'] if l['id']=='reunion')['prompt'],'')
  self.assertEqual(self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})[0],403)
  with server.db() as c:c.execute("INSERT INTO settings VALUES('start',?)",(str(__import__('time').time()-5401),))
  self.assertEqual(self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})[0],403)

 def test_start_and_public_clock_without_registration(self):
  self.assertIsNone(self.post('clock')[1]['remaining'])
  self.admin_login('  '+server.ADMIN+'  ')
  status,result=self.post('admin/action',{'action':'start'})
  self.assertEqual(status,200);self.assertEqual(result['status'],'running')
  self.assertGreater(self.post('clock')[1]['remaining'],5390)
  started=result['start']
  result=self.post('admin/action',{'action':'start'})[1]
  self.assertEqual(result['status'],'running');self.assertEqual(result['start'],started)
 def test_expired_clock_requires_explicit_restart_and_preserves_progress(self):
  self.register();self.start()
  self.post('hint',{'level':'brief'})
  self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})
  before=self.post('state')[1]
  with server.db() as c:c.execute("UPDATE settings SET value=? WHERE key='start'",(str(__import__('time').time()-6000),))
  status,result=self.post('admin/action',{'action':'start'})
  self.assertEqual(status,409)
  self.assertEqual(self.post('clock')[1]['remaining'],0)
  status,result=self.post('admin/action',{'action':'restart','confirm':'RESTART'})
  self.assertEqual(status,200);self.assertEqual(result['status'],'running');self.assertGreater(result['remaining'],5390)
  after=self.post('state')[1]
  self.assertEqual(before['leaderboard'],after['leaderboard'])
  self.assertEqual(before['levels'],after['levels'])
 def test_bad_token_cannot_start_or_restart(self):
  self.assertEqual(self.post('admin/login',{'admin':'incorrect'})[0],403)
  self.assertIsNone(self.post('clock')[1]['start'])

 def test_participant_cannot_access_admin_and_legacy_start_is_disabled(self):
  self.register()
  for path in ('admin/state','admin/action'):
   self.assertEqual(self.post(path,{'action':'restart','confirm':'RESTART','admin':server.ADMIN})[0],401)
  self.assertEqual(self.post('start',{'admin':server.ADMIN})[0],404)
  self.assertIsNone(self.post('clock')[1]['start'])
  self.admin_login()
  result=self.post('admin/state')[1]
  self.assertEqual(result['users'][0]['id'],'SC/2024/14250')
  self.assertEqual(result['users'][0]['name'],'Test Student')
  self.assertNotIn('session',result['users'][0])
  self.assertNotIn('token',result['users'][0])

 def test_pause_freezes_time_and_blocks_queries_until_resume(self):
  from unittest.mock import patch
  self.register()
  with patch('server.time.time',return_value=1000):self.start()
  with patch('server.time.time',return_value=1010):
   status,result=self.post('admin/action',{'action':'pause'})
   self.assertEqual(status,200);self.assertEqual(result['remaining'],5390)
  with patch('server.time.time',return_value=2010):
   self.assertEqual(self.post('clock')[1]['remaining'],5390)
   self.assertEqual(self.post('query',{'level':'brief','sql':'SELECT * FROM reports'})[0],403)
   self.assertEqual(self.post('hint',{'level':'brief'})[0],403)
   self.assertEqual(self.post('admin/action',{'action':'resume'})[0],200)
  with patch('server.time.time',return_value=2015):self.assertEqual(self.post('clock')[1]['remaining'],5385)

 def test_stop_and_restart_keep_scores_and_require_confirmation(self):
  self.register();self.start()
  self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})
  before=self.post('state')[1]['leaderboard']
  self.assertEqual(self.post('admin/action',{'action':'stop'})[0],400)
  self.assertEqual(self.post('admin/action',{'action':'stop','confirm':'STOP'})[1]['status'],'stopped')
  self.assertEqual(self.post('submit',{'level':'brief','sql':server.LEVELS[0]['solution']})[0],403)
  self.assertEqual(self.post('admin/action',{'action':'resume'})[0],409)
  self.assertEqual(self.post('admin/action',{'action':'restart'})[0],400)
  self.assertEqual(self.post('admin/action',{'action':'restart','confirm':'RESTART'})[1]['status'],'running')
  self.assertEqual(self.post('state')[1]['leaderboard'],before)

 def test_adjustment_audited_and_public_board_hides_identity(self):
  self.register();self.admin_login()
  status,result=self.post('admin/action',{'action':'adjust_score','player':'SC/2024/14250','delta':15,'reason':'Restore unfair deduction'})
  self.assertEqual(status,200)
  private=self.post('admin/state')[1]
  self.assertEqual(private['users'][0]['score'],15)
  self.assertEqual(private['audit'][0]['kind'],'admin:adjust_score')
  self.assertIn('Restore unfair deduction',private['audit'][0]['detail'])
  self.cookie=''
  public=self.post('leaderboard')[1]['leaderboard'][0]
  self.assertEqual(public['score'],15)
  self.assertTrue({'id','name','session','penalty','adjustment','violations'}.isdisjoint(public))

 def test_schema_is_scoped_and_all_required_tables_are_present(self):
  self.register();self.start()
  state=self.post('state')[1]
  self.assertNotIn('schema',state)
  first=state['levels'][0]
  self.assertEqual({t['name'] for t in first['schemas']},{'reports','statements','sightings'})
  self.assertEqual(state['levels'][-1]['schemas'],[])
  for l in server.LEVELS:
   state=self.post('state')[1]
   current=next(row for row in state['levels'] if row['id']==l['id'])
   self.assertTrue(set(l['tables'])<={t['name'] for t in current['schemas']})
   self.assertTrue(self.post('submit',{'level':l['id'],'sql':l['solution']})[1]['correct'])

 def test_admin_logout_does_not_end_participant_session(self):
  self.register();self.admin_login()
  self.assertEqual(self.post('admin/logout')[0],200)
  self.assertEqual(self.post('admin/state')[0],401)
  self.assertEqual(self.post('state')[0],200)

 def test_public_pages_do_not_include_admin_controls(self):
  for path in ('/','/investigation','/leaderboard','/control-room'):
   handler=object.__new__(server.Handler);handler.path=path;handler.wfile=io.BytesIO()
   response={}
   handler.send_response=lambda status:response.update(status=status)
   handler.send_header=lambda *args:None
   handler.end_headers=lambda:None
   handler.do_GET()
   self.assertEqual(response['status'],200)
   html=handler.wfile.getvalue().decode()
   if path!='/control-room':
    self.assertNotIn('data-action=',html)
    self.assertNotIn('/control-room',html)
   else:self.assertIn('id="admin-login"',html)
