"""Ensure a pilot database survives the additive admin-score migration."""
import json,os,sqlite3,subprocess,sys,tempfile,unittest
from pathlib import Path
class MigrationTests(unittest.TestCase):
 def test_existing_accounts_progress_and_clock_survive(self):
  root=Path(__file__).resolve().parents[1]
  with tempfile.TemporaryDirectory() as folder:
   with sqlite3.connect(Path(folder)/'competition-v2.db') as c:
    c.executescript('''CREATE TABLE players(id TEXT PRIMARY KEY,name TEXT,display TEXT UNIQUE,session TEXT,violations INTEGER DEFAULT 0,penalty INTEGER DEFAULT 0);
    CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE solves(player TEXT,level TEXT,at REAL,token TEXT,PRIMARY KEY(player,level));
    INSERT INTO players VALUES('SC/2024/14250','Existing Student','Existing Detective','hash',2,10);
    INSERT INTO settings VALUES('start','1000');
    INSERT INTO solves VALUES('SC/2024/14250','brief',1001,'receipt');''')
   c.close()
   env=dict(os.environ,CSC_DATA_DIR=folder)
   code="""import sys,json;sys.path.insert(0,'app');import server
with server.db() as c:
 p=dict(c.execute('SELECT * FROM players').fetchone())
 print(json.dumps({'player':p,'start':server.setting(c,'start'),'solves':c.execute('SELECT COUNT(*) FROM solves').fetchone()[0]}))
"""
   result=subprocess.run([sys.executable,'-c',code],cwd=root,env=env,capture_output=True,text=True,check=True)
   result=json.loads(result.stdout)
   self.assertEqual(result['player']['adjustment'],0)
   self.assertEqual(result['player']['display'],'Existing Detective')
   self.assertEqual(result['player']['penalty'],10)
   self.assertEqual(result['player']['session'],'hash')
   self.assertEqual(result['start'],'1000');self.assertEqual(result['solves'],1)
