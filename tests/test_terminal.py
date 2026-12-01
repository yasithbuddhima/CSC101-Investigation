import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from terminal import ClassroomShell,ShellError
FILES={'evidence/a.txt':'Malli Library\numbrella Wala\nMalli Library\n','evidence/numbers.txt':'10\n2\n8\n','evidence/sub/b.log':'RAIN\n'}
class TerminalTests(unittest.TestCase):
 def shell(self,stdin=''):return ClassroomShell(FILES,stdin=stdin)
 def test_pipeline_filters_count_and_adjacent_unique(self):
  shell=self.shell();self.assertEqual(shell.run('grep Malli evidence/a.txt | sort | uniq -c').stdout,'      2 Malli Library\n')
  self.assertEqual(shell.run('grep Malli evidence/a.txt | wc -l').stdout,'2\n')
 def test_navigation_and_saved_state(self):
  shell=self.shell();shell.run('cd evidence');self.assertEqual(shell.run('pwd').stdout,'/campus/evidence\n')
  shell=ClassroomShell(FILES,shell.snapshot());self.assertIn('Malli',shell.run('cat a.txt').stdout)
 def test_redirection_append_and_file_ops(self):
  shell=self.shell();shell.run('mkdir /campus/work/x\necho hello > /campus/work/x/a.txt\necho world >> /campus/work/x/a.txt\ncp /campus/work/x/a.txt /campus/work/b.txt\nmv /campus/work/b.txt /campus/work/c.txt')
  self.assertEqual(shell.run('cat /campus/work/c.txt').stdout,'hello\nworld\n')
  shell.run('rm /campus/work/c.txt');self.assertNotIn('/campus/work/c.txt',shell.files)
 def test_numeric_sort_and_head_tail(self):
  self.assertEqual(self.shell().run('sort -n evidence/numbers.txt | head -n 1').stdout,'2\n')
  self.assertEqual(self.shell().run('tail -n 2 evidence/numbers.txt').stdout,'2\n8\n')
 def test_find_preserves_pattern_and_relative_paths(self):
  self.assertEqual(self.shell().run('find evidence -type f -name "*.log"').stdout,'evidence/sub/b.log\n')
 def test_for_if_while_read_and_arithmetic(self):
  shell=self.shell('Library\n');self.assertEqual(shell.run('read place\nfor n in 1 2; do\n if [ "$place" = Library ]; then\n echo "$place $n"\n fi\ndone').stdout,'Library 1\nLibrary 2\n')
  self.assertEqual(shell.run('n=2\nwhile [ "$n" -gt 0 ]; do\n echo "$n"\n n=$((n-1))\ndone').stdout,'2\n1\n')
 def test_command_substitution_input_redirect(self):
  self.assertEqual(self.shell().run('n=$(wc -l < evidence/a.txt)\necho "$n"').stdout,'3\n')
 def test_single_quotes_and_untrusted_read_stay_data(self):
  self.assertEqual(self.shell().run("x=Malli\necho '$x'").stdout,'$x\n')
  self.assertEqual(self.shell('$(cat /etc/passwd)\n').run('read value\necho "$value"').stdout,'$(cat /etc/passwd)\n')
 def test_host_and_evidence_escape_blocked(self):
  for code in ('cat /etc/passwd','cat ../../etc/passwd','python -c anything','sh -c pwd','curl example.com','rm evidence/a.txt','echo bad > evidence/a.txt','find . -exec pwd'):
   with self.subTest(code=code),self.assertRaises(ShellError):self.shell().run(code)
 def test_loops_and_output_have_bounds(self):
  with self.assertRaises(ShellError):self.shell().run('while [ 1 -eq 1 ]; do\n echo again\ndone')
  with self.assertRaises(ShellError):self.shell().run('n=$((2**99999))')
 def test_syntax_errors(self):
  for code in ('for n in 1 2; do echo yes','echo "unclosed','if [ 1 -eq 1 ]; then echo yes','echo foo |'):
   with self.subTest(code=code),self.assertRaises(ShellError):self.shell().run(code)
 def test_file_tests_and_stdin_while_loop(self):
  self.assertEqual(self.shell('A\nB\n').run('while read name; do\n echo "$name"\ndone').stdout,'A\nB\n')
  self.assertEqual(self.shell().run('if [ -f evidence/a.txt ]; then echo YES; else echo NO; fi').stdout,'YES\n')
