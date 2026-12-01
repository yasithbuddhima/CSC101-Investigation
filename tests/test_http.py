"""Network smoke test for both modes; skipped only where sockets are prohibited."""
import unittest,sys,tempfile,sqlite3,threading,json,urllib.request,http.cookiejar
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import test_support
import server
class HTTPTests(unittest.TestCase):
 def test_tryout_and_competition_over_http(self):
  with tempfile.TemporaryDirectory() as directory:
   original=server.STATE;backup=sqlite3.connect(Path(directory)/'state.db')
   with server.db() as source:source.backup(backup)
   for table in ('players','runs','game_solves','game_hints','game_audit','settings'):backup.execute('DELETE FROM '+table)
   backup.commit();backup.close();server.STATE=Path(directory)/'state.db'
   class QuietHandler(server.Handler):
    def log_message(self,*args):pass
   try:httpd=server.ThreadingHTTPServer(('127.0.0.1',0),QuietHandler)
   except PermissionError:server.STATE=original;self.skipTest('Environment does not permit a local listening socket')
   thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
   opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   def post(path,data=None):
    req=urllib.request.Request(f'http://127.0.0.1:{httpd.server_port}/api/{path}',data=json.dumps(data or {}).encode(),headers={'Content-Type':'application/json'})
    with opener.open(req) as response:return json.load(response)
   try:
    post('begin',{'game':'tryout','display':'Network Rookie'})
    for level in server.GAMES['tryout']['levels']:self.assertTrue(post('submit',{'game':'tryout','level':level['id'],'code':level['solution'],'stdin':level.get('stdin','')})['correct'])
    self.assertEqual(post('leaderboard',{'game':'tryout'})['leaderboard'][0]['score'],675)
    post('register',{'id':'SC/2024/14250','name':'Test Participant','display':'Network Rookie'})
    post('admin/login',{'admin':server.ADMIN});post('admin/action',{'action':'start'})
    for level in server.LEVELS:self.assertTrue(post('submit',{'level':level['id'],'code':level['solution'],'stdin':level.get('stdin','')})['correct'])
    self.assertEqual(post('leaderboard')['leaderboard'][0]['score'],3900)
    with opener.open(f'http://127.0.0.1:{httpd.server_port}/investigation?game=tryout') as response:self.assertEqual(response.status,200)
   finally:httpd.shutdown();httpd.server_close();thread.join();server.STATE=original
