"""End-to-end handler checks without requiring a listening socket."""
import io,json,sqlite3,tempfile,unittest,sys
from http.cookies import SimpleCookie
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import test_support
import server

class FlowTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.original=server.STATE
  with server.db() as source,sqlite3.connect(Path(self.temp.name)/'state.db') as target:
   source.backup(target)
   for table in ('players','runs','game_solves','game_hints','game_audit','settings'):target.execute('DELETE FROM '+table)
  target.close();server.STATE=Path(self.temp.name)/'state.db';self.cookie=''
  server.ADMIN_SESSIONS.clear();server.LOGIN_FAILURES.clear()
 def tearDown(self):server.STATE=self.original;self.temp.cleanup()
 def post(self,path,data=None):
  h=object.__new__(server.Handler);body=json.dumps(data or {}).encode();h.path='/api/'+path
  h.headers={'Content-Length':str(len(body)),'Cookie':self.cookie};h.rfile=io.BytesIO(body);h.wfile=io.BytesIO()
  result={'status':200,'headers':{}};h.send_response=lambda status:result.update(status=status)
  h.send_header=lambda key,value:result['headers'].update({key:value});h.end_headers=lambda:None;h.log_error=lambda *args:None
  h.do_POST()
  if 'Set-Cookie' in result['headers']:
   cookies=SimpleCookie();cookies.load(self.cookie);cookies.load(result['headers']['Set-Cookie']);self.cookie='; '.join(k+'='+v.value for k,v in cookies.items() if v.value)
  return result['status'],json.loads(h.wfile.getvalue())
 def register(self,id='14250',display=None):
  self.assertEqual(self.post('register',{'id':'SC/2024/'+id,'name':'Test Student','display':display or 'Investigator '+id})[0],200)
 def admin(self):self.assertEqual(self.post('admin/login',{'admin':server.ADMIN})[0],200)
 def start(self):self.admin();self.assertEqual(self.post('admin/action',{'action':'start'})[0],200)
 def practice(self,name='Practice Detective'):
  self.assertEqual(self.post('begin',{'game':'tryout','display':name})[0],200)
 def submit(self,level,game='competition',code=None):
  return self.post('submit',{'game':game,'level':level['id'],'code':level['solution'] if code is None else code,'stdin':level.get('stdin','')})

 def test_tryout_needs_no_admin_or_registration_and_timer_starts_on_begin(self):
  self.assertEqual(self.post('clock',{'game':'tryout'})[1]['status'],'ready')
  with patch('server.time.time',return_value=1000):self.practice()
  with patch('server.time.time',return_value=1010):
   state=self.post('state',{'game':'tryout'})[1]
   self.assertEqual(state['elapsed'],10);self.assertTrue(state['count_up']);self.assertTrue(state['guest'])
   self.assertEqual(len(state['levels']),12);self.assertTrue(all(l['unlocked'] for l in state['levels']))
  self.assertEqual(self.post('lobby')[1]['active_game'],'tryout')
  self.assertEqual(self.post('clock',{'game':'competition'})[0],409)

 def test_complete_tryout_free_hints_explanations_and_frozen_elapsed(self):
  with patch('server.time.time',return_value=1000):self.practice()
  first=server.GAMES['tryout']['levels'][0]
  self.assertEqual(self.post('explain',{'game':'tryout','level':first['id']})[0],403)
  self.post('query',{'game':'tryout','level':first['id'],'code':'SELEC broken'})
  self.assertEqual(self.post('explain',{'game':'tryout','level':first['id']})[1]['solution'],first['solution'])
  self.post('hint',{'game':'tryout','level':first['id']})
  with patch('server.time.time',return_value=1090):
   for level in server.GAMES['tryout']['levels']:
    status,result=self.submit(level,'tryout');self.assertEqual(status,200,result);self.assertTrue(result['correct'],level['id'])
  with patch('server.time.time',return_value=5000):
   state=self.post('state',{'game':'tryout'})[1]
   self.assertEqual(state['elapsed'],90);self.assertEqual(state['status'],'completed')
   self.assertEqual(state['leaderboard'][0]['score'],675)
   self.assertEqual(len({l['token'] for l in state['levels']}),12)

 def test_competition_is_admin_started_and_every_subject_opens_together(self):
  self.register()
  self.assertEqual(self.post('lobby')[1]['active_game'],'tryout')
  self.assertEqual(set(self.post('catalog')[1]),{'tryout'})
  self.assertEqual(self.post('state',{'game':'competition'})[0],409)
  self.assertEqual(self.submit(server.LEVELS[0],game='competition')[0],409)
  self.start();state=self.post('state')[1]
  self.assertEqual(self.post('lobby')[1]['active_game'],'competition')
  self.assertEqual(set(self.post('catalog')[1]),{'competition'})
  self.assertEqual(state['total_levels'],36);self.assertTrue(all(level['unlocked'] for level in state['levels']))
  self.assertTrue(self.submit(server.LEVELS[-1])[1]['correct'])

 def test_every_competition_solution_scores_once_with_paid_hints(self):
  self.register();self.start();self.post('hint',{'level':server.LEVELS[0]['id']})
  for level in server.LEVELS:
   status,result=self.submit(level);self.assertEqual(status,200,result);self.assertTrue(result['correct'],level['id'])
  self.submit(server.LEVELS[0]);state=self.post('state')[1]
  self.assertEqual(state['leaderboard'][0]['score'],3875);self.assertEqual(state['leaderboard'][0]['solved'],36)
  self.assertEqual(self.post('hint',{'level':server.LEVELS[0]['id']})[0],400)

 def test_partial_finisher_with_more_points_wins(self):
  self.register();self.register('14251');self.start()
  with server.db() as c:
   for i,level in enumerate(server.LEVELS):c.execute('INSERT INTO game_solves VALUES(?,?,?,?,?,?)',('SC/2024/14250','competition',level['id'],100+i,10+i,'x'))
   c.execute("UPDATE runs SET completed=100,penalty=1500 WHERE player='SC/2024/14250'")
   for i,level in enumerate(server.LEVELS[:24]):c.execute('INSERT INTO game_solves VALUES(?,?,?,?,?,?)',('SC/2024/14251','competition',level['id'],200+i,20+i,'y'))
  board=self.post('leaderboard')[1]['leaderboard']
  self.assertEqual(board[0]['display'],'Investigator 14251');self.assertEqual(board[0]['solved'],24)
  self.assertGreater(board[0]['score'],board[1]['score'])

 def test_game_scores_hints_and_penalties_are_independent(self):
  self.practice();self.post('hint',{'game':'tryout','level':'t-sql-01'});self.submit(server.GAMES['tryout']['levels'][0],'tryout')
  self.register(display='Practice Detective');self.start()
  self.assertEqual(self.post('leaderboard')[1]['leaderboard'][0]['score'],0)
  practice=self.post('admin/state',{'game':'tryout'})[1]['users'][0]
  self.assertEqual(practice['score'],50)
  self.assertEqual(self.post('leaderboard',{'game':'tryout'})[0],409)
  for i in range(3):self.post('query',{'game':'competition','level':'c-sql-01','code':'DELETE FROM people'})
  self.assertEqual(self.post('state')[1]['penalty'],10)
  self.assertEqual(self.post('admin/state',{'game':'tryout'})[1]['users'][0]['penalty'],0)

 def test_guest_promotion_keeps_tryout_clock_and_solves(self):
  self.practice();before=self.post('state',{'game':'tryout'})[1];self.submit(server.GAMES['tryout']['levels'][0],'tryout')
  self.register(display='Practice Detective');after=self.post('state',{'game':'tryout'})[1]
  self.assertEqual(before['start'],after['start']);self.assertFalse(after['guest']);self.assertTrue(after['levels'][0]['solved'])
  self.assertEqual(len(after['leaderboard']),1)

 def test_competition_solutions_cannot_be_requested(self):
  self.register();self.start();self.submit(server.LEVELS[0])
  self.assertEqual(self.post('explain',{'level':server.LEVELS[0]['id']})[0],403)
  self.assertEqual(self.post('explain',{'game':'tryout','level':server.LEVELS[0]['id']})[0],409)
  self.assertNotIn('solution',self.post('state')[1]['levels'][0])
  self.assertEqual(self.post('query',{'game':'competition','level':'t-sql-01','code':'SELECT 1'})[0],404)

 def test_guest_cannot_enter_competition(self):
  self.practice();self.assertEqual(self.post('begin',{'game':'competition'})[0],409)
  self.start();self.assertEqual(self.post('begin',{'game':'competition'})[0],401)
  self.assertEqual(self.post('state',{'game':'competition'})[0],401)

 def test_admin_controls_switch_visibility_without_erasing_tryout(self):
  self.register();self.practice();self.submit(server.GAMES['tryout']['levels'][0],'tryout');self.start()
  self.assertEqual(self.post('admin/action',{'action':'pause'})[1]['status'],'paused')
  self.assertEqual(self.submit(server.LEVELS[0])[0],403)
  self.assertEqual(self.post('query',{'game':'tryout','level':'t-sql-01','code':'SELECT 1'})[0],409)
  self.assertEqual(self.post('admin/action',{'action':'resume'})[1]['status'],'running')
  self.assertEqual(self.post('admin/action',{'action':'stop','confirm':'STOP'})[1]['status'],'stopped')
  self.assertEqual(self.post('lobby')[1]['active_game'],'competition')
  self.assertEqual(self.post('admin/state',{'game':'tryout'})[1]['users'][0]['score'],50)
  self.assertEqual(self.post('admin/action',{'action':'show_tryout','confirm':'SHOW TRYOUT'})[0],200)
  self.assertEqual(self.post('lobby')[1]['active_game'],'tryout')
  self.assertEqual(self.post('state',{'game':'tryout'})[1]['leaderboard'][0]['score'],50)
  self.assertEqual(self.post('admin/action',{'action':'start'})[1]['status'],'running')
  self.assertEqual(self.post('lobby')[1]['active_game'],'competition')

 def test_terminal_run_persists_but_submit_replays_fresh(self):
  self.register();self.start();level=next(l for l in server.LEVELS if l['id']=='c-linux-04')
  self.assertEqual(self.post('query',{'level':level['id'],'code':'cd evidence'})[1]['cwd'],'/campus/evidence')
  self.assertIn('Rain',self.post('query',{'level':level['id'],'code':'cat weather.txt'})[1]['stdout'])
  self.assertEqual(self.submit(level,code='cat weather.txt')[0],400)
  self.assertTrue(self.submit(level)[1]['correct'])
  self.post('reset-terminal',{'level':level['id']})
  self.assertEqual(self.post('query',{'level':level['id'],'code':'pwd'})[1]['cwd'],'/campus')

 def test_rejected_commands_and_wrong_sql_do_not_cost_points(self):
  self.register();self.start()
  self.assertEqual(self.post('query',{'level':'c-linux-01','code':'cat /etc/passwd'})[0],400)
  self.assertEqual(self.post('query',{'level':'c-sql-01','code':'SELEC broken'})[0],400)
  self.assertFalse(self.post('submit',{'level':'c-sql-01','code':'SELECT 1'})[1]['correct'])
  self.assertEqual(self.post('state')[1]['penalty'],0);self.assertEqual(self.post('state')[1]['violations'],0)

 def test_private_records_and_admin_actions_require_admin_cookie(self):
  self.register()
  for path in ('admin/state','admin/action'):self.assertEqual(self.post(path,{'action':'restart','confirm':'RESTART','admin':server.ADMIN})[0],401)
  self.assertEqual(self.post('start',{'admin':server.ADMIN})[0],404)
  self.admin();private=self.post('admin/state')[1];self.assertEqual(private['users'][0]['id'],'SC/2024/14250')
  self.assertNotIn('session',private['users'][0]);self.post('admin/logout');self.assertEqual(self.post('admin/state')[0],401)
  self.assertEqual(self.post('state')[0],200)

 def test_public_leaderboards_hide_real_identity(self):
  self.register();self.practice()
  practice=self.post('leaderboard',{'game':'tryout'})[1]['leaderboard'][0]
  self.start();self.cookie='';competition=self.post('leaderboard',{'game':'competition'})[1]['leaderboard'][0]
  for public in (practice,competition):self.assertTrue({'id','name','session','violations','penalty','adjustment'}.isdisjoint(public))

 def test_schema_scope_and_mode_validation(self):
  self.register();self.start();levels=self.post('state')[1]['levels']
  self.assertEqual(len(levels[0]['schemas']),3);self.assertNotIn('schema',self.post('state')[1])
  self.assertEqual(next(l for l in levels if l['kind']=='linux')['schemas'],[])
  self.assertEqual(self.post('state',{'game':'unknown'})[0],400)

 def test_pause_freezes_competition_time(self):
  self.register()
  with patch('server.time.time',return_value=1000):self.start()
  with patch('server.time.time',return_value=1010):self.assertEqual(self.post('admin/action',{'action':'pause'})[1]['remaining'],5390)
  with patch('server.time.time',return_value=2010):
   self.assertEqual(self.post('clock')[1]['remaining'],5390);self.post('admin/action',{'action':'resume'})
  with patch('server.time.time',return_value=2015):self.assertEqual(self.post('clock')[1]['remaining'],5385)

 def test_deadline_and_admin_confirmation(self):
  self.register();self.start()
  self.assertEqual(self.post('admin/action',{'action':'restart'})[0],400)
  with server.db() as c:server.put(c,'start',__import__('time').time()-5401)
  self.assertEqual(self.submit(server.LEVELS[0])[0],403);self.assertEqual(self.post('clock')[1]['status'],'ended')

 def test_bad_token_and_rate_limit(self):
  for i in range(5):self.assertEqual(self.post('admin/login',{'admin':'incorrect'})[0],403)
  self.assertEqual(self.post('admin/login',{'admin':'incorrect'})[0],429)

 def test_read_script_is_checked_with_different_inputs(self):
  self.register();self.start();level=next(l for l in server.LEVELS if l['id']=='c-shell-02')
  self.assertFalse(self.submit(level,code='read location\necho "Dispatch: Main Library"')[1]['correct'])
  self.assertTrue(self.submit(level)[1]['correct'])

 def test_public_pages_with_game_query_and_no_admin_links(self):
  for path in ('/','/investigation?game=tryout','/leaderboard?game=competition','/control-room'):
   handler=object.__new__(server.Handler);handler.path=path;handler.wfile=io.BytesIO();response={}
   handler.send_response=lambda status:response.update(status=status);handler.send_header=lambda *args:None;handler.end_headers=lambda:None;handler.do_GET()
   self.assertEqual(response['status'],200)
   if not path.startswith('/control-room'):self.assertNotIn('/control-room',handler.wfile.getvalue().decode())

 def test_personal_tryout_restart_cannot_reset_competition(self):
  self.practice();self.submit(server.GAMES['tryout']['levels'][0],'tryout');self.register(display='Practice Detective');self.start();self.submit(server.LEVELS[0])
  self.assertEqual(self.post('restart-tryout',{'game':'tryout','level':'t-sql-01','confirm':'RESTART TRYOUT'})[0],409)
  before=self.post('admin/state',{'game':'competition'})[1]['users']
  self.post('admin/action',{'action':'show_tryout','confirm':'SHOW TRYOUT'})
  self.assertEqual(self.post('restart-tryout',{'game':'tryout','level':'t-sql-01'})[0],400)
  self.assertEqual(self.post('restart-tryout',{'game':'tryout','level':'t-sql-01','confirm':'RESTART TRYOUT'})[0],200)
  self.assertEqual(self.post('state',{'game':'tryout'})[1]['leaderboard'][0]['score'],0)
  after=self.post('admin/state',{'game':'competition'})[1]['users']
  self.assertEqual([(p['display'],p['score'],p['solved']) for p in before],[(p['display'],p['score'],p['solved']) for p in after])

 def test_free_practice_hints_do_not_change_score_tiebreak_time(self):
  self.practice();self.submit(server.GAMES['tryout']['levels'][0],'tryout')
  before=self.post('leaderboard',{'game':'tryout'})[1]['leaderboard'][0]['score_elapsed']
  self.post('hint',{'game':'tryout','level':'t-sql-02'})
  self.assertEqual(self.post('leaderboard',{'game':'tryout'})[1]['leaderboard'][0]['score_elapsed'],before)


 def test_inactive_game_endpoints_cannot_be_used_from_old_tabs(self):
  self.practice();self.register(display='Practice Detective');self.start()
  for path in ('begin','state','clock','leaderboard','query','submit','hint','explain','reset-terminal','restart-tryout','save-script'):
   status,result=self.post(path,{'game':'tryout','level':'t-shell-01','code':'echo hello','confirm':'RESTART TRYOUT'})
   self.assertEqual(status,409,path);self.assertEqual(result['code'],'game_changed');self.assertEqual(result['active_game'],'competition')
  self.assertEqual(self.post('lobby')[1]['active_game'],'competition')

 def test_nano_write_out_is_private_and_persists_across_runs(self):
  self.practice();level='t-shell-01';script='badge=Rookie\necho "Investigator: $badge"'
  self.assertEqual(self.post('save-script',{'game':'tryout','level':level,'code':script,'filename':'../escape.sh'})[0],400)
  status,result=self.post('save-script',{'game':'tryout','level':level,'code':script,'filename':'badge.sh'})
  self.assertEqual(status,200);self.assertEqual(result['path'],'/campus/work/badge.sh')
  self.post('query',{'game':'tryout','level':level,'code':script})
  current=next(row for row in self.post('state',{'game':'tryout'})[1]['levels'] if row['id']==level)
  self.assertEqual(current['saved_script'],script);self.assertEqual(current['script_file'],'badge.sh')
  self.cookie='';self.practice('Another detective')
  other=next(row for row in self.post('state',{'game':'tryout'})[1]['levels'] if row['id']==level)
  self.assertEqual(other['saved_script'],'')

 def test_completion_response_only_celebrates_first_award(self):
  self.practice();level=server.GAMES['tryout']['levels'][0]
  first=self.submit(level,'tryout')[1];second=self.submit(level,'tryout')[1]
  self.assertTrue(first['new_solve']);self.assertEqual(first['points_awarded'],50)
  self.assertFalse(second['new_solve']);self.assertEqual(second['points_awarded'],0)

 def test_terminal_last_command_can_replay_navigation_context(self):
  self.register();self.start()
  self.post('query',{'game':'competition','level':'c-linux-03','code':'cd evidence'})
  self.post('query',{'game':'competition','level':'c-linux-03','code':'pwd'})
  result=self.post('submit',{'game':'competition','level':'c-linux-03','code':"cd '/campus/evidence'\npwd"})[1]
  self.assertTrue(result['correct'])
