"""CSC101 investigation data and level definitions. Organizer-only source."""
import sqlite3, random, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA=Path(os.environ.get('CSC_DATA_DIR', str(ROOT/'data')))
DATA.mkdir(parents=True,exist_ok=True)
EDITION='2'
LEVELS=[
 dict(id='brief',title='1 · The empty stage',parents=[],points=100,tables=['reports'],prompt='Find the missing-cat report filed at CS Auditorium on 2026-08-14. Return report_id, then witness_code.',solution="SELECT report_id, witness_code FROM reports WHERE location='CS Auditorium' AND day='2026-08-14' AND category='missing cat'",hints=['Filter the reports by location, date and category.','Use WHERE with three conditions joined by AND.']),
 dict(id='witness',title='2 · Follow the pawprints',parents=['brief'],points=150,tables=['reports','statements'],prompt='Follow the witness_code from the missing-cat report. Return the witness statement’s destination and clue_code.',solution="SELECT s.destination,s.clue_code FROM statements s JOIN reports r ON r.witness_code=s.witness_code WHERE r.report_id=47",hints=['Join statements to reports using witness_code.','The missing-cat report identifies the witness you need.']),
 dict(id='snacks',title='3 · The snack trail',parents=['brief'],points=150,tables=['purchases','people'],prompt='A note in the incident report mentions fish buns. Find who bought at least 3 fish buns in total on the incident date. Return student_code, name and total quantity, ordered by student_code.',solution="SELECT p.student_code,p.name,SUM(b.quantity) FROM people p JOIN purchases b ON b.student_code=p.student_code WHERE b.day='2026-08-14' AND b.item='fish bun' GROUP BY p.student_code,p.name HAVING SUM(b.quantity)>=3 ORDER BY p.student_code",hints=['Join purchases and people; filter the date and item.','GROUP BY the person and use HAVING SUM(quantity) >= 3.']),
 dict(id='route',title='4 · Theatre detective',parents=['witness'],points=200,tables=['sightings','statements','reports'],prompt='At the destination identified by the witness, find sightings matching the report’s cat description on the incident date. Return sighting_id, seen_at and next_location, ordered by seen_at.',solution="SELECT sighting_id,seen_at,next_location FROM sightings WHERE location=(SELECT s.destination FROM statements s JOIN reports r ON r.witness_code=s.witness_code WHERE r.report_id=47) AND description='white cat with brown spots' AND day='2026-08-14' ORDER BY seen_at",hints=['The witness points to Ruhuna Wala. Match the description in the report.','Use a subquery for the destination, or join through the witness statement.']),
 dict(id='helper',title='5 · An innocent accomplice',parents=['snacks'],points=200,tables=['purchases','people','bookings'],prompt='Of the people who bought at least 3 fish buns that day, who booked Sandaluthalaya after 16:00 on the incident date? Return student_code, name and booking_code, ordered by student_code.',solution="SELECT p.student_code,p.name,b.booking_code FROM people p JOIN bookings b ON b.student_code=p.student_code WHERE b.location='Sandaluthalaya' AND b.day='2026-08-14' AND b.starts_at>'16:00' AND p.student_code IN (SELECT student_code FROM purchases WHERE day='2026-08-14' AND item='fish bun' GROUP BY student_code HAVING SUM(quantity)>=3) ORDER BY p.student_code",hints=['Intersect qualifying snack buyers with the terrace bookings.','Use IN with a grouped purchases subquery.']),
 dict(id='final',title='6 · The empty blue bench',parents=['route','helper'],points=300,tables=['messages','bookings'],prompt='Follow both branches. At the final sighting’s next_location, find the message tied to the helper’s qualifying booking. Return message_code, hiding_spot and explanation.',solution="SELECT m.message_code,m.hiding_spot,m.explanation FROM messages m JOIN bookings b ON b.booking_code=m.booking_code WHERE b.booking_code='B-729' AND b.location='Sandaluthalaya'",hints=['Connect messages to bookings using booking_code.','Combine the terrace destination with the booking identified in level 5.'])]
def build():
 path=DATA/'mystery-v2.db'
 if path.exists(): return
 temporary=path.with_suffix('.building')
 if temporary.exists(): temporary.unlink()
 con=sqlite3.connect(temporary)
 con.executescript('''CREATE TABLE reports(report_id INTEGER PRIMARY KEY,day TEXT,location TEXT,category TEXT,description TEXT,witness_code TEXT);
 CREATE TABLE statements(witness_code TEXT PRIMARY KEY,destination TEXT,clue_code TEXT,statement TEXT);
 CREATE TABLE people(student_code TEXT PRIMARY KEY,name TEXT);
 CREATE TABLE purchases(purchase_id INTEGER PRIMARY KEY,student_code TEXT,day TEXT,item TEXT,quantity INTEGER);
 CREATE TABLE sightings(sighting_id INTEGER PRIMARY KEY,day TEXT,location TEXT,description TEXT,seen_at TEXT,next_location TEXT);
 CREATE TABLE bookings(booking_code TEXT PRIMARY KEY,student_code TEXT,day TEXT,location TEXT,starts_at TEXT);
 CREATE TABLE messages(message_code TEXT PRIMARY KEY,booking_code TEXT,hiding_spot TEXT,explanation TEXT);''')
 rng=random.Random(101)
 locations=['CS Auditorium','CS LAB','Ruhuna Wala','Sandaluthalaya','Main Library','Students Canteen']
 for i in range(1,121):
  if i==47: continue
  con.execute('INSERT INTO reports VALUES(?,?,?,?,?,?)',(i,'2026-08-13',rng.choice(locations),'lost umbrella','Another umbrella has graduated without its owner.',f'W-{i}'))
 con.execute('INSERT INTO reports VALUES(?,?,?,?,?,?)',(47,'2026-08-14','CS Auditorium','missing cat','Gamage Malli: white cat with brown spots. No stage appearance today! A volunteer mentioned fish buns. Investigate today’s records.','W-204'))
 con.execute('INSERT INTO statements VALUES(?,?,?,?)',('W-204','Ruhuna Wala','PAW-17','He walked toward Ruhuna Wala as if he owned the theatre. He looked perfectly happy.'))
 for i in range(1,81):
  con.execute('INSERT INTO statements VALUES(?,?,?,?)',(f'W-{i}',rng.choice(locations),f'NOTE-{i}','I saw a bag. Or perhaps a very ambitious leaf.'))
 names=['Nimali Perera','Kasun Silva','Tharushi Fernando','Amal Jayasinghe']
 for i in range(1,101):
  con.execute('INSERT INTO people VALUES(?,?)',(f'P-{i:03}',names[i-1] if i<=4 else f'Campus Volunteer {i}'))
  con.execute('INSERT INTO purchases VALUES(?,?,?,?,?)',(i,f'P-{i:03}','2026-08-14','fish bun' if i<=4 else rng.choice(['tea','plain bun','water']),1))
 con.executemany('INSERT INTO purchases VALUES(?,?,?,?,?)',[(101,'P-001','2026-08-14','fish bun',2),(102,'P-002','2026-08-14','fish bun',3),(103,'P-003','2026-08-13','fish bun',5)])
 for i in range(1,181):
  con.execute('INSERT INTO sightings VALUES(?,?,?,?,?,?)',(i,'2026-08-13' if i%2 else '2026-08-14',rng.choice(locations),'black cat','14:15',rng.choice(locations)))
 con.executemany('INSERT INTO sightings VALUES(?,?,?,?,?,?)',[(201,'2026-08-14','Ruhuna Wala','white cat with brown spots','15:35','CS LAB'),(202,'2026-08-14','Ruhuna Wala','white cat with brown spots','16:10','Sandaluthalaya')])
 con.executemany('INSERT INTO bookings VALUES(?,?,?,?,?)',[('B-729','P-001','2026-08-14','Sandaluthalaya','16:30'),('B-301','P-002','2026-08-14','CS LAB','16:45'),('B-302','P-003','2026-08-14','Sandaluthalaya','17:00'),('B-303','P-002','2026-08-13','Sandaluthalaya','17:00')])
 con.executemany('INSERT INTO messages VALUES(?,?,?,?)',[('M-PAWS','B-729','Blue bench at Sandaluthalaya','The bench is empty. A brown-spotted cat left with a volunteer carrying a carrier. Camera clocks drift; compare verified sightings, not rumours. Check the campus response protocols before accusing anyone.'),('M-LAB','B-301','CS LAB cupboard','Only spare keyboards here.'),('M-TEA','B-302','Terrace entrance','Tea delivery scheduled. No cats reported.')])
 advanced_data(con)
 con.commit();con.close()
 os.replace(temporary,path)


# Second edition: the terrace is a false ending, not the solution.
LEVELS[5]['prompt'] = "Combine both branches to locate the helper's message. Return message_code, hiding_spot and explanation. Read the explanation: finding an empty bench is only the halfway point."

def level(id, title, parents, points, tables, story, task, solution, hints, minutes):
 return dict(id=id, title=title, parents=parents, points=points, tables=tables,
             story=story, prompt=task, solution=solution, hints=hints, minutes=minutes)

LEVELS.extend([
 level('clocks','7 · CCTV: Cat Clock Verification',['final'],250,['camera_events','cameras'],
       "Nimali admits that her fish buns attracted three cats. One is white with brown spots; another is a ginger menace called Professor Biscuit. Worse, every camera has its own idea of time. The terrace camera caught a volunteer, but which direction did our cat actually go?",
       "Use protocol CLOCK to identify verified sightings of Gamage Malli after the empty-bench report. Return event_id, camera location and corrected_at, ordered by corrected_at then event_id. The protocol defines identity, time window, clock correction and verification rules.",
       """SELECT e.event_id,c.location,datetime(e.recorded_at,printf('%+d seconds',-c.offset_seconds)) AS corrected_at
FROM camera_events e JOIN cameras c ON c.camera_id=e.camera_id
WHERE e.coat='white-brown' AND e.collar='blue' AND e.verified=1
AND datetime(e.recorded_at,printf('%+d seconds',-c.offset_seconds)) BETWEEN '2026-08-14 16:40:00' AND '2026-08-14 17:10:00'
ORDER BY corrected_at,e.event_id""",
       ['Read protocols first. A positive camera offset means its recorded clock is ahead of real time.',"SQLite datetime(timestamp, printf('%+d seconds', -offset_seconds)) subtracts a variable offset; apply identity and verification filters before ordering."],8),
 level('revisions','8 · The rumour has nine lives',['final'],250,['bulletin_revisions'],
       "Someone posted CATNAPPED!!! in the volunteer bulletin. Someone else corrected it to CAT NAPPED. The export contains every edit, including retractions. Your job is to reconstruct what the campus actually knew—not the loudest version.",
       "Apply protocol BULLETIN. For each bulletin, select its latest revision at or before the cutoff, then discard retracted latest revisions. Return bulletin_id, revision_no, volunteer_code and destination for surviving bulletins about a cat carrier. Order by bulletin_id. Do not discard retractions before selecting the latest revision.",
       """WITH ranked AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY bulletin_id ORDER BY revision_no DESC) AS rn
 FROM bulletin_revisions WHERE edited_at<='2026-08-14 17:10:00'
) SELECT bulletin_id,revision_no,volunteer_code,destination FROM ranked
WHERE rn=1 AND status='active' AND subject='cat carrier' ORDER BY bulletin_id""",
       ['Latest is per bulletin, not one maximum across the entire table. A retracted final version invalidates earlier active claims.', 'Use ROW_NUMBER() OVER (PARTITION BY bulletin_id ORDER BY revision_no DESC) in a CTE after applying the cutoff. Filter rn=1 and status afterwards.'],9),
 level('alibi','9 · Everybody has a meeting',['clocks','revisions'],300,['volunteers','duties'],
       "Three volunteers have carriers. All insist they were extremely busy doing important committee things. A meeting titled Meeting About Future Meetings is not automatically an alibi. Only a verified duty overlapping the entire handoff interval rules someone out.",
       "Apply protocol HANDOFF. Among carrier-trained volunteers, eliminate anyone whose verified duty covers the ENTIRE handoff interval. Return volunteer_code and name for remaining candidates, ordered by volunteer_code. Cancelled duties and duties that overlap only part of the interval do not eliminate a candidate.",
       """SELECT volunteer_code,name FROM volunteers WHERE carrier_trained=1
EXCEPT
SELECT v.volunteer_code,v.name FROM volunteers v JOIN duties d ON d.volunteer_code=v.volunteer_code
WHERE d.status='verified' AND d.starts_at<='2026-08-14 16:48:00' AND d.ends_at>='2026-08-14 16:52:00'
ORDER BY volunteer_code""",
       ['NOT EXISTS can express the absence of a qualifying alibi. Compare both endpoints of the protocol interval.', 'A duty covers the whole interval only if starts_at <= handoff start AND ends_at >= handoff end. Use only verified duties.'],8),
 level('supplies','10 · The purrfect emergency kit',['clocks','revisions'],350,['kit_requirements','kit_ledger'],
       "The carrier trip may have been a rescue, not a kidnapping. Responsible cat couriers need every item on the welfare checklist. Some supplies were returned, and duplicate ledger lines make a simple COUNT dangerously convincing.",
       "Apply protocol KIT. Find volunteers whose NET quantity (issues positive, returns negative) meets EVERY row in kit_requirements at the cutoff. Return volunteer_code and total_required_units (sum of minimum quantities, not the stock actually held), ordered by volunteer_code. Missing items count as zero; later transactions do not count.",
       """WITH stock AS (SELECT volunteer_code,item,SUM(delta) AS qty FROM kit_ledger
WHERE happened_at<='2026-08-14 16:45:00' GROUP BY volunteer_code,item),
candidates AS (SELECT DISTINCT volunteer_code FROM kit_ledger)
SELECT c.volunteer_code,(SELECT SUM(min_qty) FROM kit_requirements) AS total_required_units
FROM candidates c WHERE NOT EXISTS (
 SELECT 1 FROM kit_requirements r WHERE COALESCE((SELECT s.qty FROM stock s
 WHERE s.volunteer_code=c.volunteer_code AND s.item=r.item),0)<r.min_qty)
ORDER BY c.volunteer_code""",
       ['Aggregate the signed ledger per volunteer and item before checking requirements. COUNT of ledger rows is not stock.', 'Use NOT EXISTS to reject any volunteer who has a missing or insufficient required item. COALESCE missing stock to zero.'],12),
 level('paths','11 · The carrier cannot climb stairs',['alibi','supplies'],400,['walkways','refuges'],
       "The corrected cameras establish the handoff at Sandaluthalaya. The campus carrier has one broken wheel and a handwritten label: NO STAIRS, MACHAN. Reconstruct every legal short route; the shortest-looking line on a map may be unusable.",
       "Apply protocol ROUTE. Enumerate directed, step-free, open paths from Sandaluthalaya to every welfare refuge, with no repeated location, at most 4 edges and total travel time at most 15 minutes. Return path_text, destination and minutes ordered by minutes then path_text. Include every qualifying path, not just the shortest. Path formatting is Location > Location.",
       """WITH RECURSIVE routes(destination,path_text,visited,minutes,hops) AS (
 SELECT 'Sandaluthalaya','Sandaluthalaya','|Sandaluthalaya|',0,0
 UNION ALL
 SELECT w.destination,r.path_text||' > '||w.destination,r.visited||w.destination||'|',r.minutes+w.minutes,r.hops+1
 FROM routes r JOIN walkways w ON w.origin=r.destination
 WHERE w.is_open=1 AND w.step_free=1 AND r.hops<4 AND r.minutes+w.minutes<=15
 AND instr(r.visited,'|'||w.destination||'|')=0
) SELECT path_text,destination,minutes FROM routes WHERE hops>0 AND destination IN
(SELECT location FROM refuges) ORDER BY minutes,path_text""",
       ['A recursive CTE carries current location, accumulated time, hop count and visited locations. Walkways are directed.', 'Build paths with UNION ALL; reject closed/stair edges, repeated nodes and routes exceeding either limit. The guide has a complete unrelated graph example.'],14),
 level('reunion','12 · Operation: bring the lecturer home',['paths'],500,['volunteers','duties','kit_ledger','kit_requirements','bulletin_revisions','walkways','refuges'],
       "Now assemble the whole case. A current bulletin identifies a courier and a refuge, but only one claim survives the alibi, kit and accessibility checks. Find where Gamage Malli could actually have arrived while the refuge was staffed. He is safe; your SQL must prove where.",
       "Return volunteer_code, volunteer name, refuge location, earliest_arrival and reunion_note for the unique valid rescue. Combine HANDOFF, KIT, BULLETIN and ROUTE protocols: the courier has carrier training, no full verified handoff alibi, a complete kit at cutoff, and an active latest cat-carrier bulletin naming that refuge. Travel begins at handoff END. A legal route must arrive within the refuge's inclusive staffed interval. If multiple legal routes qualify, use earliest arrival. Order by volunteer_code, location.",
       """WITH RECURSIVE
latest AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY bulletin_id ORDER BY revision_no DESC) rn
 FROM bulletin_revisions WHERE edited_at<='2026-08-14 17:10:00'),
stock AS (SELECT volunteer_code,item,SUM(delta) qty FROM kit_ledger
 WHERE happened_at<='2026-08-14 16:45:00' GROUP BY volunteer_code,item),
routes(location,visited,minutes,hops) AS (
 SELECT 'Sandaluthalaya','|Sandaluthalaya|',0,0 UNION ALL
 SELECT w.destination,r.visited||w.destination||'|',r.minutes+w.minutes,r.hops+1
 FROM routes r JOIN walkways w ON w.origin=r.location
 WHERE w.is_open=1 AND w.step_free=1 AND r.hops<4 AND r.minutes+w.minutes<=15
 AND instr(r.visited,'|'||w.destination||'|')=0)
SELECT v.volunteer_code,v.name,f.location,
MIN(datetime('2026-08-14 16:52:00',printf('+%d minutes',r.minutes))) earliest_arrival,f.reunion_note
FROM volunteers v JOIN latest b ON b.volunteer_code=v.volunteer_code
JOIN refuges f ON f.location=b.destination JOIN routes r ON r.location=f.location
WHERE v.carrier_trained=1 AND b.rn=1 AND b.status='active' AND b.subject='cat carrier'
AND NOT EXISTS (SELECT 1 FROM duties d WHERE d.volunteer_code=v.volunteer_code AND d.status='verified'
 AND d.starts_at<='2026-08-14 16:48:00' AND d.ends_at>='2026-08-14 16:52:00')
AND NOT EXISTS (SELECT 1 FROM kit_requirements k WHERE COALESCE((SELECT s.qty FROM stock s
 WHERE s.volunteer_code=v.volunteer_code AND s.item=k.item),0)<k.min_qty)
AND datetime('2026-08-14 16:52:00',printf('+%d minutes',r.minutes)) BETWEEN f.staffed_from AND f.staffed_until
GROUP BY v.volunteer_code,v.name,f.location,f.reunion_note ORDER BY v.volunteer_code,f.location""",
       ['Build reusable CTEs for latest bulletins, net kit stock and legal routes. Join their results only after applying their own rules.', 'Eliminate alibis and incomplete kits with NOT EXISTS. Compute each arrival from 16:52, apply staffed-window bounds, then MIN the remaining arrivals per courier/refuge.'],16)
])

for l in LEVELS[:6]:
 l.setdefault('story', 'Act I: reconstruct Gamage Malli’s afternoon. Keep your evidence; the terrace is only one stop in a much longer campus adventure.')
 l.setdefault('minutes', 3)

def advanced_data(c):
 c.executescript("""
 CREATE TABLE protocols(code TEXT PRIMARY KEY,rule TEXT);
 CREATE TABLE cameras(camera_id TEXT PRIMARY KEY,location TEXT,offset_seconds INTEGER);
 CREATE TABLE camera_events(event_id INTEGER PRIMARY KEY,camera_id TEXT,recorded_at TEXT,coat TEXT,collar TEXT,verified INTEGER);
 CREATE TABLE bulletin_revisions(bulletin_id TEXT,revision_no INTEGER,edited_at TEXT,status TEXT,subject TEXT,volunteer_code TEXT,destination TEXT,PRIMARY KEY(bulletin_id,revision_no));
 CREATE TABLE volunteers(volunteer_code TEXT PRIMARY KEY,name TEXT,carrier_trained INTEGER);
 CREATE TABLE duties(duty_id INTEGER PRIMARY KEY,volunteer_code TEXT,starts_at TEXT,ends_at TEXT,status TEXT);
 CREATE TABLE kit_requirements(item TEXT PRIMARY KEY,min_qty INTEGER);
 CREATE TABLE kit_ledger(entry_id INTEGER PRIMARY KEY,volunteer_code TEXT,item TEXT,delta INTEGER,happened_at TEXT);
 CREATE TABLE walkways(edge_id INTEGER PRIMARY KEY,origin TEXT,destination TEXT,minutes INTEGER,is_open INTEGER,step_free INTEGER);
 CREATE TABLE refuges(location TEXT PRIMARY KEY,staffed_from TEXT,staffed_until TEXT,reunion_note TEXT);
 """)
 c.executemany('INSERT INTO protocols VALUES(?,?)',[
 ('CLOCK','Gamage Malli wears a blue collar; camera coat label white-brown. Only verified=1 evidence counts. Real timestamp = recorded_at minus cameras.offset_seconds. Include real times from 2026-08-14 16:40:00 through 17:10:00 inclusive.'),
 ('BULLETIN','Cutoff 2026-08-14 17:10:00 inclusive. Among revisions at/before cutoff, greatest revision_no is authoritative per bulletin. Retracted latest revisions erase earlier claims. Use active cat carrier bulletins only.'),
 ('HANDOFF','Carrier handoff occupies 2026-08-14 16:48:00 through 16:52:00 inclusive. Eliminate a carrier-trained volunteer only if one verified duty covers that entire interval. Partial overlaps and cancelled duties do not count. Departure is 16:52:00.'),
 ('KIT','Complete kit means net SUM(delta) per item at/before 2026-08-14 16:45:00 meets every kit_requirements.min_qty. Returns are negative. Treat missing stock as zero. Count every ledger entry once.'),
 ('ROUTE','Use directed walkways. is_open=1 AND step_free=1. Start Sandaluthalaya. No repeated locations. Up to 4 edges, total minutes <=15. Refuge locations are listed in refuges; those are the only destinations eligible for rescue. Arrival must lie inside inclusive staffed interval. These are fictional game routes, not campus navigation advice.')])
 c.executemany('INSERT INTO cameras VALUES(?,?,?)',[('C-T','Sandaluthalaya',120),('C-L','Main Library',-90),('C-C','Students Canteen',60)])
 events=[(1,'C-T','2026-08-14 16:50:00','white-brown','blue',1),(2,'C-L','2026-08-14 17:04:30','white-brown','blue',1),(3,'C-C','2026-08-14 17:00:00','white-brown','red',1),(4,'C-T','2026-08-14 16:51:00','white-brown','blue',0),(5,'C-L','2026-08-14 16:37:30','white-brown','blue',1)]
 rng=random.Random(2026)
 for i in range(6,1206): events.append((i,rng.choice(['C-T','C-L','C-C']),f'2026-08-{rng.choice([12,13]):02} 16:50:00',rng.choice(['ginger','white-brown','black']),'blue',i%2))
 c.executemany('INSERT INTO camera_events VALUES(?,?,?,?,?,?)',events)
 c.executemany('INSERT INTO volunteers VALUES(?,?,?)',[(f'V-{i:02}',name,int(i!=6)) for i,name in enumerate(['', 'Dulani Wickrama','Sahan Madushanka','Isuri Fernando','Ravindu Perera','Amaya Silva','Bimal Dias']) if i])
 c.executemany('INSERT INTO duties VALUES(?,?,?,?,?)',[(1,'V-01','2026-08-14 16:00:00','2026-08-14 17:00:00','verified'),(2,'V-02','2026-08-14 16:48:00','2026-08-14 16:50:00','verified'),(3,'V-03','2026-08-14 16:30:00','2026-08-14 17:00:00','cancelled'),(4,'V-04','2026-08-14 16:48:00','2026-08-14 16:52:00','verified'),(5,'V-05','2026-08-14 17:10:00','2026-08-14 18:00:00','verified')])
 c.executemany('INSERT INTO kit_requirements VALUES(?,?)',[('water',2),('towel',1),('carrier',1)])
 ledger=[]
 def entry(v,item,delta,t='2026-08-14 16:30:00'):ledger.append((len(ledger)+1,v,item,delta,t))
 for v in ['V-01','V-02','V-03','V-04','V-05','V-06']:
  for item,qty in [('water',2),('towel',1),('carrier',1)]:entry(v,item,qty)
 entry('V-02','water',-1);entry('V-02','water',1,'2026-08-14 16:46:00')
 entry('V-05','carrier',-1)
 entry('V-03','water',1);entry('V-03','water',-1)
 c.executemany('INSERT INTO kit_ledger VALUES(?,?,?,?,?)',ledger)
 revisions=[('B1',1,'16:30:00','active','V-01','Main Library'),('B1',2,'16:55:00','retracted','V-01','Main Library'),('B2',1,'16:40:00','active','V-02','Students Canteen'),('B3',1,'16:45:00','active','V-03','Students Canteen'),('B3',2,'17:05:00','active','V-03','Main Library'),('B3',3,'17:15:00','active','V-03','CS LAB'),('B4',1,'16:35:00','active','V-04','Main Library'),('B5',1,'17:10:00','active','V-05','CS LAB'),('B6',1,'16:42:00','active','V-06','Main Library')]
 c.executemany('INSERT INTO bulletin_revisions VALUES(?,?,?,?,?,?,?)',[(b,n,'2026-08-14 '+t,status,'cat carrier',v,dest) for b,n,t,status,v,dest in revisions])
 edges=[('Sandaluthalaya','Ruhuna Wala',4,1,1),('Ruhuna Wala','Main Library',6,1,1),('Sandaluthalaya','Main Library',3,1,0),('Sandaluthalaya','CS LAB',7,1,1),('CS LAB','Main Library',5,1,1),('Ruhuna Wala','Students Canteen',5,1,1),('CS LAB','Students Canteen',2,0,1),('Main Library','Sandaluthalaya',2,1,1),('Students Canteen','Main Library',4,1,1),('Main Library','CS LAB',3,1,1)]
 c.executemany('INSERT INTO walkways VALUES(?,?,?,?,?,?)',[(i,*e) for i,e in enumerate(edges,1)])
 c.executemany('INSERT INTO refuges VALUES(?,?,?,?)',[
 ('Main Library','2026-08-14 17:03:00','2026-08-14 17:08:00','Gamage Malli is safe beside the library welfare desk. Isuri moved him out of the rain. He slept through the entire search and now demands a lecture attendance certificate.'),
 ('Students Canteen','2026-08-14 16:00:00','2026-08-14 17:30:00','The ginger cat here is Professor Biscuit, not Gamage Malli.'),
 ('CS LAB','2026-08-14 16:00:00','2026-08-14 17:30:00','A toy cat is guarding a keyboard. Wrong lecturer.')])


FIRST_ACT_STORIES = [
 "Five minutes before CSC101, the microphone works, the projector works, and the university's least qualified guest lecturer has vanished. Gamage Malli normally strolls onto the CS Auditorium stage like he is about to explain normalization. Today, nothing. CSSC has opened an incident file. First establish which report actually concerns our white-and-brown friend; the campus loses many things, especially umbrellas.",
 "The first witness is certain Gamage Malli headed toward Ruhuna Wala. Unfortunately, the statement archive also contains enthusiastic accounts of suspicious leaves and unidentified bags. Follow the witness attached to the incident, rather than picking the most dramatic testimony. The cat was walking voluntarily. So far, the only proven crime is missing the opening ceremony.",
 "Meanwhile, a volunteer remembers fish buns. This is valuable intelligence: Gamage Malli has never respected a timetable when a snack timetable was available. Investigate today's purchases, combining repeat purchases by the same person. A large order yesterday does not establish who had snacks this afternoon. Two people may have enough buns; resist announcing an arrest based on pastry ownership alone.",
 "At Ruhuna Wala, students saw a white cat with brown spots taking the scenic route. He apparently inspected the CS LAB before heading uphill. Sightings are useful only when they match both the date and the cat. Put them in order and keep the final destination for later. The search party has already spent ten minutes following a black cat who is delighted with the attention.",
 "The snack trail leads into room bookings. A buyer with fish buns also reserved Sandaluthalaya late that afternoon. That looks convincing—but a booking is permission to be somewhere, not proof of what happened there. Identify the overlap and preserve the booking reference. You will need it to retrieve the right message rather than someone's tea delivery instructions.",
 "The search party reaches the blue bench. No cat. No ransom note. Just one very defensive volunteer insisting that several cats answered to 'Malli'. The message attached to the booking records what happened next. This is the first big turn in the case: following the buns has found a handoff, not a hiding place. The second act starts with noisy camera clocks and a bulletin that cannot make up its mind."
]
for entry, story in zip(LEVELS, FIRST_ACT_STORIES):
 entry['story'] = story
