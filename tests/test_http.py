import unittest,sys,tempfile,sqlite3,threading,json,urllib.request,http.cookiejar
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import test_support
import server
class HTTPTests(unittest.TestCase):
 def test_complete_event(self):
  with tempfile.TemporaryDirectory() as td:
   original=server.STATE
   backup=sqlite3.connect(Path(td)/'state.db')
   with server.db() as source:source.backup(backup)
   for table in ('players','solves','hints','audit','settings'): backup.execute('DELETE FROM '+table)
   backup.commit()
   backup.close();server.STATE=Path(td)/'state.db'
   try: http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
   except PermissionError:
    server.STATE=original
    self.skipTest('Environment does not permit binding a local HTTP server')
   thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
   opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(__import__('http.cookiejar',fromlist=['CookieJar']).CookieJar()))
   def post(path,data):
    req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/api/{path}',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with opener.open(req) as r:return json.load(r)
   try:
    post('register',{'id':'SC/2024/14250','name':'Test Participant','display':'Test Investigator'})
    post('admin/login',{'admin':server.ADMIN})
    post('admin/action',{'action':'start'})
    post('hint',{'level':'brief'})
    for level in server.LEVELS:self.assertTrue(post('submit',{'level':level['id'],'sql':level['solution']})['correct'])
    state=post('state',{})
    self.assertEqual(state['leaderboard'][0]['score'],sum(l['points'] for l in server.LEVELS)-25)
    self.assertEqual(len({x['token'] for x in state['levels']}),len(server.LEVELS))
    self.assertTrue(all(x['solved'] for x in state['levels']))
   finally:http.shutdown();http.server_close();thread.join();server.STATE=original
