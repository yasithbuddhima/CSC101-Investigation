import sys,unittest,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import test_support
from game import GAMES,DATA,build,evidence_files
from server import query,terminal_check,MYSTERIES
class GameTests(unittest.TestCase):
 def test_all_48_reference_answers(self):
  for game in GAMES.values():
   for level in game['levels']:
    with self.subTest(game=game['id'],case=level['id']):
     if level['kind']=='sql':
      _,rows,reads=query(level['solution'],game['id']);self.assertTrue(rows);self.assertTrue(set(level['tables'])<=reads)
     else:self.assertTrue(terminal_check(level,game['id'],level['solution'],level['stdin'])[2])
 def test_counts_and_balanced_subjects(self):
  self.assertEqual(len(GAMES['tryout']['levels']),12);self.assertEqual(len(GAMES['competition']['levels']),36)
  for game in GAMES.values():
   for subject in ('SQL','Linux','Shell'):self.assertEqual(sum(l['subject']==subject for l in game['levels']),len(game['levels'])//3)
   self.assertTrue(all(not l['parents'] for l in game['levels']))
   self.assertEqual(game['map_width'],1600);self.assertEqual(game['map_height'],800)
   coordinates={(l['map']['x'],l['map']['y']) for l in game['levels']}
   self.assertEqual(len(coordinates),len(game['levels']));self.assertGreater(len({x for x,y in coordinates}),3)
   self.assertTrue(all(0<x<game['map_width'] and 0<y<game['map_height'] for x,y in coordinates))
 def test_sql_expected_evidence(self):
  self.assertEqual(query(GAMES['competition']['levels'][3]['solution'])[1],[[1,3],[2,4]])
  self.assertEqual(query(GAMES['competition']['levels'][8]['solution'])[1],[[3]])
  self.assertEqual(query(GAMES['competition']['levels'][10]['solution'])[1],[[5,'Main Library',2]])
  self.assertIn('safe',query(GAMES['competition']['levels'][11]['solution'])[1][0][1])
 def test_distinct_evidence_and_no_advanced_requirements(self):
  self.assertEqual(query("SELECT COUNT(*) FROM reports WHERE category='missing cat'",'tryout')[1],[[0]])
  self.assertEqual(query("SELECT COUNT(*) FROM reports WHERE category='missing cat'",'competition')[1],[[1]])
  for game in GAMES.values():
   for level in game['levels']:
    if level['kind']=='sql':self.assertNotIn('WITH RECURSIVE',level['solution'].upper());self.assertNotIn('ROW_NUMBER',level['solution'].upper())
 def test_writes_and_escape_are_blocked(self):
  for code in ("DELETE FROM people","UPDATE people SET name='x'","ATTACH DATABASE ':memory:' AS otherdb","PRAGMA writable_schema=ON","SELECT load_extension('x')"):
   with self.subTest(code=code),self.assertRaises(PermissionError):query(code)
 def test_syntax_errors_and_limits(self):
  with self.assertRaises(ValueError):query('SELEC nope')
  with self.assertRaises(ValueError):query('SELECT a.name FROM people a,people b,people c,people d')
  self.assertTrue(query("SELECT name FROM sqlite_master WHERE type='table'")[1])
 def test_atomic_generator_and_integrity(self):
  for path in MYSTERIES.values():
   before=path.read_bytes();build();self.assertEqual(before,path.read_bytes())
   connection=sqlite3.connect(path)
   try:self.assertEqual(connection.execute('PRAGMA integrity_check').fetchone()[0],'ok')
   finally:connection.close()
 def test_no_terminal_constant_output_credit(self):
  level=next(l for l in GAMES['competition']['levels'] if l['id']=='c-linux-01')
  self.assertFalse(terminal_check(level,'competition','echo /campus','')[2])
