import sys,unittest,sqlite3,tempfile,os,atexit
from pathlib import Path
import test_support
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from server import query,MYSTERY
from game import LEVELS,build,DATA
class GameTests(unittest.TestCase):
 def test_solutions(self):
  for l in LEVELS:
   with self.subTest(level=l['id']):
    _,rows,reads=query(l['solution']);self.assertTrue(rows);self.assertTrue(set(l['tables'])<=reads)
 def test_first_act_preserved_but_no_premature_reveal(self):
  self.assertEqual(query(LEVELS[0]['solution'])[1],[[47,'W-204']])
  self.assertEqual(query(LEVELS[2]['solution'])[1],[['P-001','Nimali Perera',3],['P-002','Kasun Silva',4]])
  self.assertIn('empty',query(LEVELS[5]['solution'])[1][0][2])
 def test_clock_offsets_and_exclusions(self):
  self.assertEqual(query(LEVELS[6]['solution'])[1],[[1,'Sandaluthalaya','2026-08-14 16:48:00'],[2,'Main Library','2026-08-14 17:06:00']])
 def test_latest_before_cutoff_then_retraction(self):
  rows=query(LEVELS[7]['solution'])[1]
  self.assertNotIn('B1',[r[0] for r in rows]);self.assertIn(['B3',2,'V-03','Main Library'],rows)
  self.assertIn(['B5',1,'V-05','CS LAB'],rows)
 def test_alibi_boundaries(self):
  self.assertEqual([r[0] for r in query(LEVELS[8]['solution'])[1]],['V-02','V-03','V-05'])
 def test_division_handles_returns_and_cutoff(self):
  self.assertEqual(query(LEVELS[9]['solution'])[1],[['V-01',4],['V-03',4],['V-04',4],['V-06',4]])
 def test_routes_exclude_short_stairs_and_cycles(self):
  rows=query(LEVELS[10]['solution'])[1];self.assertEqual(len(rows),6)
  for path,dest,minutes in rows:
   nodes=path.split(' > ');self.assertEqual(len(nodes),len(set(nodes)));self.assertLessEqual(len(nodes)-1,4);self.assertLessEqual(minutes,15)
  self.assertNotIn(['Sandaluthalaya > Main Library','Main Library',3],rows)
 def test_final_combines_all_constraints(self):
  row=query(LEVELS[11]['solution'])[1];self.assertEqual(len(row),1)
  self.assertEqual(row[0][:4],['V-03','Isuri Fernando','Main Library','2026-08-14 17:04:00'])
  # Fastest route arrives 17:02, before staffing; next valid route arrives 17:04.
  self.assertIn('safe',row[0][4])
 def test_challenge_graph(self):
  known=set()
  for l in LEVELS:self.assertTrue(set(l['parents'])<=known);known.add(l['id'])
  self.assertEqual(len(known),12);self.assertEqual(sum(l['points'] for l in LEVELS),3150)
 def test_block_writes_and_escape(self):
  for sql in ["DELETE FROM people","UPDATE people SET name='x'","ATTACH DATABASE ':memory:' AS otherdb","PRAGMA writable_schema=ON","SELECT load_extension('x')"]:
   with self.subTest(sql=sql),self.assertRaises(PermissionError):query(sql)
 def test_bad_sql_is_not_attack(self):
  with self.assertRaises(ValueError):query('SELEC name FROM people')
 def test_row_limit(self):
  with self.assertRaises(ValueError):query('SELECT a.name FROM people a CROSS JOIN people b')
 def test_recursive_guide_techniques_are_allowed(self):
  self.assertEqual(query("WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM n WHERE x<3) SELECT MAX(x), COALESCE(NULL,0), instr('|A|','|A|') FROM n")[1],[[3,0,1]])
 def test_schema_exploration(self):self.assertTrue(query("SELECT name FROM sqlite_master WHERE type='table'")[1])
 def test_database_integrity(self):
  with sqlite3.connect(MYSTERY) as c:self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
  c.close()
 def test_generator_is_idempotent(self):
  original=MYSTERY.read_bytes();build();self.assertEqual(original,MYSTERY.read_bytes())
if __name__=='__main__':unittest.main()
