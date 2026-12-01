"""Regenerate PRIVATE organizer task snapshots from app/game.py."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
from game import GAMES
lines=['# CSC101:Investigation — private case catalogue','','Edition 3. All tasks are independent scoring opportunities. Map trails are optional narrative leads.','']
answers={}
for key,game in GAMES.items():
 lines.extend(['## '+game['name'],'',f"{len(game['levels'])} cases; {game['max_points']} maximum points.",'','| ID | Subject | Points | Case |','| --- | --- | ---: | --- |'])
 answers[key]=[]
 for level in game['levels']:
  lines.append(f"| {level['id']} | {level['subject']} | {level['points']} | {level['title']} |")
  answers[key].append({k:v for k,v in level.items() if k not in ('map','leads','short_title')})
(ROOT/'organizer/CASE_CATALOGUE.md').write_text('\n'.join(lines)+'\n')
(ROOT/'organizer/SOLUTIONS.json').write_text(json.dumps(answers,indent=2)+'\n')
(ROOT/'organizer/SOLUTIONS.sql').write_text('-- Edition 3 — PRIVATE SQL SOLUTIONS\n\n'+'\n\n'.join('-- '+game['name']+' / '+level['title']+'\n'+level['solution']+';' for game in GAMES.values() for level in game['levels'] if level['kind']=='sql')+'\n')
(ROOT/'organizer/SOLUTIONS.sh.txt').write_text('# PRIVATE classroom-shell solutions. NOT a host setup script.\n\n'+'\n\n'.join('# '+game['name']+' / '+level['id']+' / '+level['title']+'\n# Input panel: '+repr(level['stdin'])+'\n'+level['solution'] for game in GAMES.values() for level in game['levels'] if level['kind']!='sql')+'\n')
