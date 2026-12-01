"""CSC101:Investigation — two games, original fictional evidence and moderate tasks."""
import os,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA=Path(os.environ.get('CSC_DATA_DIR',str(ROOT/'data')))
DATA.mkdir(parents=True,exist_ok=True)
EDITION='3'
TITLE='CSC101:Investigation'


def sql_task(id,title,points,story,prompt,solution,tables,explanation):
    return dict(id=id,title=title,kind='sql',subject='SQL',points=points,story=story,prompt=prompt,solution=solution,tables=tables,
                parents=[],hints=['Break the task into selected columns, source tables, filters and ordering. Consult the SQL section of the field guide.',explanation],explanation=explanation)

def shell_task(id,title,kind,points,story,prompt,solution,commands=(),constructs=(),files=(),check_files=(),cwd=False,stdin='',explanation=''):
    return dict(id=id,title=title,kind=kind,subject='Linux' if kind=='linux' else 'Shell',points=points,story=story,prompt=prompt,
                solution=solution,tables=[],parents=[],commands=list(commands),constructs=list(constructs),files=list(files),check_files=list(check_files),check_cwd=cwd,stdin=stdin,
                hints=['Use the terminal file list and the matching worked example in the field guide.',explanation or 'Build the command in small steps; inspect the output before saving it.'],explanation=explanation or 'Run the worked command from /campus and compare its output with the task.')

TRYOUT_LEVELS=[
 sql_task('t-sql-01','A warm-up report',50,'Before CSC101, CSSC runs a tiny rehearsal. Malli is safe and inspecting the registration desk. Find the practice report to learn how evidence appears.',
          'Return report_id and location for the report whose category is practice. Order by report_id.',"SELECT report_id,location FROM reports WHERE category='practice' ORDER BY report_id",['reports'],'SELECT chooses the columns; WHERE keeps the practice report. ORDER BY makes the answer deterministic.'),
 sql_task('t-sql-02','Know the helpers',50,'Two volunteers are setting out chairs while Malli tests every seat. Learn how to filter a list without reading the entire database.',
          'Return person_id and name for people with role volunteer, ordered by person_id.',"SELECT person_id,name FROM people WHERE role='volunteer' ORDER BY person_id",['people'],'Filter role with a quoted text value, and order the two requested columns by person_id.'),
 sql_task('t-sql-03','Count the snacks',50,'The rehearsal budget has a very serious fish-bun line item. One purchase row can represent several buns.',
          'Return one column named total containing the SUM of quantity for item fish bun.',"SELECT SUM(quantity) AS total FROM purchases WHERE item='fish bun'",['purchases'],'SUM totals quantities. COUNT would count purchase records instead of buns.'),
 sql_task('t-sql-04','A friendly join',75,'The rehearsal cat sighting stores a person ID. The people table stores the name. Connect them to learn the final SQL control.',
          'For sighting_id 1, return the person name and sighting location in that order.',"SELECT p.name,s.location FROM sightings s JOIN people p ON p.person_id=s.person_id WHERE s.sighting_id=1",['sightings','people'],'JOIN connects matching person_id values. Aliases make the column ownership clear.'),
 shell_task('t-linux-01','Where am I?','linux',50,'This is a classroom terminal with campus files. It cannot read your computer or the host server. Start by learning where commands run.',
            'Print the current working directory using pwd. The starting directory is /campus.','pwd',['pwd'],explanation='pwd prints the current directory; each fresh task starts at /campus.'),
 shell_task('t-linux-02','Open the rehearsal note','linux',50,'Malli has not eaten the welcome note. The Linux file reader can show it without any SQL.',
            'Print the full contents of evidence/welcome.txt.','cat evidence/welcome.txt',['cat'],files=['evidence/welcome.txt'],explanation='cat displays a text file. Relative paths start from the current directory.'),
 shell_task('t-linux-03','Find the cat line','linux',50,'The rehearsal log mixes helpful cat sightings with an umbrella report. Keep only the line mentioning Malli.',
            'Print the lines containing Malli from evidence/sightings.log.','grep Malli evidence/sightings.log',['grep'],files=['evidence/sightings.log'],explanation='grep keeps matching lines. Matching is case-sensitive unless -i is used.'),
 shell_task('t-linux-04','Count a short list','linux',50,'Three helpers signed the rehearsal attendance sheet. Count lines without typing a number yourself.',
            'Pipe evidence/helpers.txt into wc -l and print only the count (no filename).','cat evidence/helpers.txt | wc -l',['wc'],constructs=['pipe'],files=['evidence/helpers.txt'],explanation='cat sends file content down the pipe. wc -l counts newline characters; piped input does not add a filename.'),
 shell_task('t-shell-01','Your detective badge','shell',50,'A variable can hold the name on a temporary detective badge. No real name is needed in this exercise.',
            'Set badge to Rookie, then print Investigator: Rookie using echo.','badge=Rookie\necho "Investigator: $badge"',['echo'],['assignment'],explanation='Assignments have no spaces around =. Double quotes allow $badge to expand.'),
 shell_task('t-shell-02','Save a note','shell',50,'Evidence is read-only, but /campus/work belongs to your task. Save a scratch note there.',
            'Write Malli is safe followed by a newline to /campus/work/note.txt. Produce no terminal output.','echo "Malli is safe" > /campus/work/note.txt',['echo'],['redirect'],check_files=['/campus/work/note.txt'],explanation='> writes output to a file instead of displaying it. Use /campus/work for scratch output.'),
 shell_task('t-shell-03','Call the search party','shell',75,'A short loop can call two teams in order. This is practice; the only missing item is a biscuit.',
            'Use a for loop to print Team A and Team B on separate lines, in that order.','for team in A B; do\n echo "Team $team"\ndone',['echo'],['for'],explanation='for assigns each value to the variable and repeats the body. End the block with done.'),
 shell_task('t-shell-04','Check the welcome file','shell',75,'Use a simple file test to decide whether the welcome note exists. You have now tried the site’s three subjects.',
            'Use if with a -f file test. Print READY if evidence/welcome.txt exists, otherwise print MISSING.','if [ -f evidence/welcome.txt ]; then\n echo READY\nelse\n echo MISSING\nfi',['[','echo'],['if'],explanation='[ -f path ] tests for a regular file. Spaces around [ and ] matter; finish an if block with fi.'),
]

COMPETITION_LEVELS=[
 sql_task('c-sql-01','The guest lecturer vanishes',75,'Act I — The empty stage. The projector is ready, but Gamage Malli has missed his ceremonial stage walk. CSSC opens a missing-cat report. Other reports concern umbrellas and a stolen sandwich.',
          'Find reports on 2026-08-14 with category missing cat. Return report_id, location and description, ordered by report_id.',"SELECT report_id,location,description FROM reports WHERE day='2026-08-14' AND category='missing cat' ORDER BY report_id",['reports'],'Combine the date and category using AND. Do not select the rehearsal or lost-property report.'),
 sql_task('c-sql-02','Only our white-and-brown friend',75,'Act I — Several campus cats answered to Malli. The sighting log contains a black cat, a ginger cat and our wandering lecturer. Match the description rather than the nearest cat.',
          'Return distinct locations where cat_description is white with brown spots and confidence is confirmed. Order by location.',"SELECT DISTINCT location FROM sightings WHERE cat_description='white with brown spots' AND confidence='confirmed' ORDER BY location",['sightings'],'DISTINCT removes repeated locations after the description and confidence filters.'),
 sql_task('c-sql-03','Who saw the theatre entrance?',100,'Act I — Ruhuna Wala has more witnesses than seats today. A person ID is a lead, not a name. Connect the sighting and volunteer records.',
          'For confirmed sightings at Ruhuna Wala, return person name and seen_at, ordered by seen_at then name.',"SELECT p.name,s.seen_at FROM sightings s JOIN people p ON p.person_id=s.person_id WHERE s.location='Ruhuna Wala' AND s.confidence='confirmed' ORDER BY s.seen_at,p.name",['sightings','people'],'Join people to sightings by person_id, then filter location and confidence.'),
 sql_task('c-sql-04','Follow the fish buns',100,'Act II — The snack desk. Someone heard a bag rustle and suddenly remembered seeing a cat. Count quantities across repeat purchases; cancelled payments are not food in hand.',
          'For paid fish-bun purchases, return person_id and total quantity for buyers with at least 3 buns. Order by person_id.',"SELECT person_id,SUM(quantity) AS total FROM purchases WHERE item='fish bun' AND paid=1 GROUP BY person_id HAVING SUM(quantity)>=3 ORDER BY person_id",['purchases'],'WHERE filters paid fish buns before GROUP BY; HAVING filters each buyer’s SUM.'),
 sql_task('c-sql-05','The terrace reservation',100,'Act II — Someone booked Sandaluthalaya for a perfectly ordinary snack break. A cancelled reservation should not place a volunteer at the scene.',
          'Return the name and booking_id for uncancelled Sandaluthalaya bookings starting at or after 16:00. Order by booking_id.',"SELECT p.name,b.booking_id FROM bookings b JOIN people p ON p.person_id=b.person_id WHERE b.location='Sandaluthalaya' AND b.starts_at>='16:00' AND b.cancelled=0 ORDER BY b.booking_id",['people','bookings'],'Times are zero-padded HH:MM. Filter cancelled=0 as well as destination and time.'),
 sql_task('c-sql-06','Messages with a handle',100,'Act III — The empty blue bench. Malli has moved again, and a message mentions a carrier. The word must appear in the message body, not merely its subject.',
          'Return message_id and body for messages whose body contains carrier, ordered by message_id.',"SELECT message_id,body FROM messages WHERE body LIKE '%carrier%' ORDER BY message_id",['messages'],'LIKE with % on both sides finds the word anywhere in the body.'),
 sql_task('c-sql-07','Who has no snack alibi?',125,'Act III — Not every volunteer visited the snack desk. Check absence carefully: a left join can preserve people with no matching purchase.',
          'Return person_id and name for volunteers with no purchase record at all. Order by person_id.',"SELECT p.person_id,p.name FROM people p LEFT JOIN purchases b ON b.person_id=p.person_id WHERE p.role='volunteer' AND b.purchase_id IS NULL ORDER BY p.person_id",['people','purchases'],'Use LEFT JOIN and test the joined purchase primary key IS NULL, not = NULL.'),
 sql_task('c-sql-08','Count delivered water',125,'Act IV — A sensible rescue. Water deliveries went to several places. Pending and returned deliveries should not inflate the welfare supplies.',
          'For delivered water only, return destination and SUM(quantity), ordered by destination.',"SELECT destination,SUM(quantity) AS total FROM deliveries WHERE status='delivered' AND item='water' GROUP BY destination ORDER BY destination",['deliveries'],'Filter item and status before summing by destination.'),
 sql_task('c-sql-09','Two independent leads',125,'Act IV — A witness at the terrace and a carrier booking should point to the same person. Find the intersection; neither clue alone proves the rescue.',
          'Return person_id values present in confirmed Sandaluthalaya sightings AND uncancelled bookings whose purpose is carrier. Order by person_id.',"SELECT person_id FROM sightings WHERE location='Sandaluthalaya' AND confidence='confirmed' INTERSECT SELECT person_id FROM bookings WHERE purpose='carrier' AND cancelled=0 ORDER BY person_id",['sightings','bookings'],'INTERSECT retains IDs in both result sets. Each SELECT returns one compatible column.'),
 sql_task('c-sql-10','The unfinished delivery',125,'Act IV — One volunteer appears in the delivery roster but has never completed a delivery. A pending job is not a completed one.',
          'Return person_id and name for volunteers with no delivered delivery. Order by person_id. Volunteers with no delivery records also qualify.',"SELECT p.person_id,p.name FROM people p WHERE p.role='volunteer' AND NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.person_id=p.person_id AND d.status='delivered') ORDER BY p.person_id",['people','deliveries'],'NOT EXISTS checks for the absence of a matching delivered row and includes people with no deliveries.'),
 sql_task('c-sql-11','The smallest useful order',150,'Act V — The welfare desk needs two towels. Find the smallest completed towel delivery that meets that simple requirement. There is no graph search or universal kit proof.',
          'Among delivered towel deliveries with quantity at least 2, return delivery_id, destination and quantity. Choose the smallest quantity, breaking ties by delivery_id. Return one row.',"SELECT delivery_id,destination,quantity FROM deliveries WHERE item='towel' AND status='delivered' AND quantity>=2 ORDER BY quantity,delivery_id LIMIT 1",['deliveries'],'Filter eligibility, ORDER BY the quantity and tie-break ID, then LIMIT 1.'),
 sql_task('c-sql-12','The welfare desk receipt',150,'Act V — Bring the lecturer home. A current message confirms that Malli was moved out of the rain. Connect the messenger to the receipt; the cat is safe and demanding an attendance certificate.',
          'For subject reunion, return the messenger’s name and message body, ordered by message_id.',"SELECT p.name,m.body FROM messages m JOIN people p ON p.person_id=m.person_id WHERE m.subject='reunion' ORDER BY m.message_id",['people','messages'],'A final two-table join connects the reunion message to the volunteer. Full completion is optional; every solved case earns points.'),
]

LINUX_SPECS=[
 ('Locate the search desk','Print the current directory with pwd.','pwd',['pwd'],[],[],[],True),
 ('Inventory the evidence','List entries of /campus/evidence with ls, one per line in the terminal’s default format.','ls evidence',['ls'],[],[],[],False),
 ('Enter the evidence room','Change directory to /campus/evidence and print the new directory.','cd evidence\npwd',['cd','pwd'],[],[],[],True),
 ('Read the weather memo','Print the complete contents of evidence/weather.txt.','cat evidence/weather.txt',['cat'],[],['evidence/weather.txt'],[],False),
 ('First three timeline entries','Print the first 3 lines of evidence/timeline.txt.','head -n 3 evidence/timeline.txt',['head'],[],['evidence/timeline.txt'],[],False),
 ('The latest update','Print the final 2 lines of evidence/timeline.txt.','tail -n 2 evidence/timeline.txt',['tail'],[],['evidence/timeline.txt'],[],False),
 ('Search the sighting log','Print matching lines with line numbers for Malli in evidence/sightings.log.','grep -n Malli evidence/sightings.log',['grep'],[],['evidence/sightings.log'],[],False),
 ('Find every log file','Use find to list all regular *.log files beneath evidence. Sort the resulting relative paths.','find evidence -type f -name "*.log" | sort',['find','sort'],['pipe'],[],[],False),
 ('One helper, one name','Print the unique helper names from evidence/helpers.txt in alphabetical order.','sort evidence/helpers.txt | uniq',['sort','uniq'],['pipe'],['evidence/helpers.txt'],[],False),
 ('Count the library leads','Count the lines containing Library in evidence/sightings.log. Print only the number, no filename.','grep Library evidence/sightings.log | wc -l',['grep','wc'],['pipe'],['evidence/sightings.log'],[],False),
 ('Shortest walking estimate','Print the smallest number from evidence/walk_minutes.txt using a numeric sort and a one-line head.','sort -n evidence/walk_minutes.txt | head -n 1',['sort','head'],['pipe'],['evidence/walk_minutes.txt'],[],False),
 ('Who keeps reporting carriers?','Print the lines containing carrier (case-insensitive) in evidence/carriers.log, sorted, with adjacent duplicate counts. Preserve original letter case.','grep -i carrier evidence/carriers.log | sort | uniq -c',['grep','sort','uniq'],['pipe'],['evidence/carriers.log'],[],False),
]
LINUX_STORIES=[
 'Act I — The digital search desk starts in /campus. Establish your location before chasing a relative path.',
 'Act I — The incident export contains small text files, not a live operating system. Inventory the available evidence.',
 'Act I — A witness says the note is “in evidence”. Directory navigation is part of finding the right file.',
 'Act II — Rain changes a cat’s plans. The weather memo explains why an otherwise suspicious carrier trip could be helpful.',
 'Act II — The earliest events establish when Malli left the stage. Read just the beginning of the timeline.',
 'Act III — The search party reached an empty bench. The final updates record where the rescue went next.',
 'Act III — The log mixes Malli, other cats and unrelated umbrellas. Keep useful lines and their references.',
 'Act III — An archive clerk hid another log in a subdirectory. Search paths instead of guessing filenames.',
 'Act IV — Helpers signed in twice after going back for tea. Deduplicate names without losing anyone.',
 'Act IV — Count actual library leads before dispatching the entire search party to the wrong building.',
 'Act IV — Walking estimates include a slower detour. Numeric ordering is different from alphabetic ordering.',
 'Act V — Repeated carrier reports are not independent witnesses. Count duplicate lines to see what was repeated.',
]
for i,spec in enumerate(LINUX_SPECS,1):
    title,prompt,solution,commands,constructs,files,check_files,cwd=spec
    COMPETITION_LEVELS.append(shell_task(f'c-linux-{i:02}',title,'linux',75 if i<=4 else 100 if i<=8 else 125,LINUX_STORIES[i-1],prompt,solution,commands,constructs,files,check_files,cwd,explanation='Use '+', '.join(commands)+' as shown in the guide; preserve the requested order, line counts and output format.'))

SCRIPT_SPECS=[
 ('The search badge','Set cat to Gamage Malli and print Searching for Gamage Malli.','cat="Gamage Malli"\necho "Searching for $cat"',['echo'],['assignment'],[],[],''),
 ('Radio check','Read one line into location from the input panel. Print Dispatch: followed by that value. Test input is Main Library.','read location\necho "Dispatch: $location"',['read','echo'],[],[],[],'Main Library\n'),
 ('Make the scratch desk','Create /campus/work/search and print that path after changing into it.','mkdir /campus/work/search\ncd /campus/work/search\npwd',['mkdir','cd','pwd'],[],[],[],''),
 ('Save a filtered lead','Write all Malli lines from evidence/sightings.log into /campus/work/malli.log. Do not print terminal output.','grep Malli evidence/sightings.log > /campus/work/malli.log',['grep'],['redirect'],['evidence/sightings.log'],['/campus/work/malli.log'],''),
 ('Append a safe arrival','Write Stage and then Library as two lines in /campus/work/route.txt using > then >>. Print no terminal output.','echo Stage > /campus/work/route.txt\necho Library >> /campus/work/route.txt',['echo'],['redirect'],[],['/campus/work/route.txt'],''),
 ('Call three search teams','Use a for loop to print Search CS, Search Wala and Search Library on separate lines in that order.','for place in CS Wala Library; do\n echo "Search $place"\ndone',['echo'],['for'],[],[],''),
 ('Carry the briefing safely','Copy evidence/weather.txt to /campus/work/brief.txt, then rename the scratch copy to /campus/work/weather-copy.txt. Print no output; leave no brief.txt.','cp evidence/weather.txt /campus/work/brief.txt\nmv /campus/work/brief.txt /campus/work/weather-copy.txt',['cp','mv'],[],['evidence/weather.txt'],['/campus/work/weather-copy.txt','/campus/work/brief.txt'],''),
 ('Check the rescue note','If evidence/reunion.txt is a regular file, print RESCUE CONFIRMED; otherwise print KEEP SEARCHING. Use an if block and -f.','if [ -f evidence/reunion.txt ]; then\n echo "RESCUE CONFIRMED"\nelse\n echo "KEEP SEARCHING"\nfi',['[','echo'],['if'],[],[],''),
 ('Enough names for a team?','Read evidence/helpers.txt with wc -l through input redirection into variable count using command substitution. If count is at least 3 print TEAM READY; otherwise print NEED HELP.','count=$(wc -l < evidence/helpers.txt)\nif [ "$count" -ge 3 ]; then\n echo "TEAM READY"\nelse\n echo "NEED HELP"\nfi',['wc','[','echo'],['assignment','substitution','input_redirect','if'],['evidence/helpers.txt'],[],''),
 ('A three-step radio countdown','Use a while loop and integer arithmetic to print 3, 2, 1 on separate lines. Stop before zero.','n=3\nwhile [ "$n" -gt 0 ]; do\n echo "$n"\n n=$((n-1))\ndone',['[','echo'],['while','arithmetic'],[],[],''),
 ('Read every witness note','Use a for loop over evidence/notes/*.txt. Print each note’s contents in alphabetical filename order.','for note in evidence/notes/*.txt; do\n cat "$note"\ndone',['cat'],['for'],['evidence/notes/a.txt','evidence/notes/b.txt'],[],''),
 ('The final dispatch file','Read one location from the input panel. If it equals Main Library, save MALLI SAFE there to /campus/work/dispatch.txt; otherwise save VERIFY LOCATION. Substitute the actual input for there: expected line is MALLI SAFE Main Library. Print no terminal output.','read destination\nif [ "$destination" = "Main Library" ]; then\n echo "MALLI SAFE $destination" > /campus/work/dispatch.txt\nelse\n echo "VERIFY LOCATION" > /campus/work/dispatch.txt\nfi',['read','[','echo'],['if','redirect'],[],['/campus/work/dispatch.txt'],'Main Library\n'),
]
for i,spec in enumerate(SCRIPT_SPECS,1):
    title,prompt,solution,commands,constructs,files,check_files,stdin=spec
    story=('Act I — Assemble the search party. ' if i<=3 else 'Act II — Preserve the evidence. ' if i<=6 else 'Act IV — Check the rescue plan. ' if i<=9 else 'Act V — Bring our lecturer home. ')+[
      'Malli’s name belongs in a variable, not repeated in every command.', 'The search desk must handle a message supplied at run time.', 'Keep working files separate from the original evidence.',
      'A saved log lets the next volunteer verify the same lines.', 'Two scratch notes can form a tiny route without editing evidence.', 'A small loop calls each team without three copied commands.',
      'Preserve the source memo and give the working copy a clear name.', 'A file check stops a missing note becoming a false confirmation.', 'Use a line count in a simple decision; no advanced text processing is required.',
      'A bounded countdown is enough scripting for the radio check.', 'A wildcard can collect two witness notes in one repeatable script.', 'The rescue ends with a checked dispatch, a dry cat, and one very sleepy guest lecturer.'
    ][i-1]
    COMPETITION_LEVELS.append(shell_task(f'c-shell-{i:02}',title,'shell',75 if i<=3 else 100 if i<=6 else 125 if i<=9 else 150,story,prompt,solution,commands,constructs,files,check_files,False,stdin,explanation='Use the guide’s '+(', '.join(constructs) or ', '.join(commands))+' example. Run small parts first, then submit the complete script from /campus.'))

GAMES={
 'tryout':dict(id='tryout',name='Tryout: The Rehearsal',description='Malli is safe. Learn the map, editor and terminal with short guided exercises.',levels=TRYOUT_LEVELS,timed=False),
 'competition':dict(id='competition',name=TITLE,description='Find Gamage Malli through independent SQL, Linux and shell evidence trails. Highest score wins; no finish is required.',levels=COMPETITION_LEVELS,timed=True),
}
LEVELS=COMPETITION_LEVELS

# The map connects narrative leads without making any subject a compulsory gate.
for game in GAMES.values():
    rows=4 if game['id']=='tryout' else 12
    for lane,subject in enumerate(('SQL','Linux','Shell')):
        group=[level for level in game['levels'] if level['subject']==subject]
        for index,level in enumerate(group):
            level['map']={'x':170+lane*330,'y':100+index*115}
            level['leads']=[group[index-1]['id']] if index else []
            level['short_title']=level['title']
    game['map_height']=max(600,rows*115+130)
    game['max_points']=sum(l['points'] for l in game['levels'])


def evidence_files(game):
    if game=='tryout':
        return {'evidence/welcome.txt':'Welcome, investigator. Malli is safe at the registration desk.\n',
                'evidence/sightings.log':'09:00 Malli inspected the stage\n09:05 umbrella found\n',
                'evidence/helpers.txt':'Amaya\nBimal\nChathuri\n',
                'evidence/notes/rehearsal.txt':'This is a friendly practice story.\n'}
    return {
      'evidence/briefing.txt':'CSC101:Investigation\nWhite cat, brown spots: Gamage Malli.\nAll tasks are optional scoring opportunities.\n',
      'evidence/weather.txt':'16:20 Rain reached Sandaluthalaya.\nA volunteer moved Malli in a carrier to keep him dry.\n',
      'evidence/timeline.txt':'15:00 Malli visited CS Auditorium\n15:15 Fish buns reached the canteen\n15:35 Malli passed Ruhuna Wala\n16:10 Malli reached Sandaluthalaya\n16:20 Rain started\n16:35 Malli arrived at Main Library\n16:40 Welfare desk confirmed a safe cat\n',
      'evidence/sightings.log':'15:00 Malli CS Auditorium\n15:10 black cat CS LAB\n15:35 Malli Ruhuna Wala\n16:10 Malli Sandaluthalaya\n16:35 Malli Main Library\n16:40 umbrella Main Library\n',
      'evidence/helpers.txt':'Nimali\nIsuri\nKasun\nNimali\nIsuri\n',
      'evidence/walk_minutes.txt':'12\n4\n8\n10\n',
      'evidence/carriers.log':'Isuri carrier Library\nKasun bag Wala\nIsuri carrier Library\nNimali CARRIER Terrace\n',
      'evidence/reunion.txt':'Gamage Malli is safe at the Main Library welfare desk with Isuri.\n',
      'evidence/archive/weather.log':'RAIN 16:20\n',
      'evidence/notes/a.txt':'Nimali: Malli left the blue bench with a carrier volunteer.\n',
      'evidence/notes/b.txt':'Isuri: I took Malli to the Main Library welfare desk.\n',
    }


def build(game=None):
    for key in ([game] if game else GAMES):
        path=DATA/f'evidence-{key}-v3.db'
        if path.exists():continue
        temporary=path.with_suffix('.building')
        if temporary.exists():temporary.unlink()
        with sqlite3.connect(temporary) as c:
            c.executescript('''CREATE TABLE reports(report_id INTEGER PRIMARY KEY,day TEXT,location TEXT,category TEXT,description TEXT);
            CREATE TABLE people(person_id INTEGER PRIMARY KEY,name TEXT,role TEXT);
            CREATE TABLE sightings(sighting_id INTEGER PRIMARY KEY,person_id INTEGER,location TEXT,seen_at TEXT,cat_description TEXT,confidence TEXT);
            CREATE TABLE purchases(purchase_id INTEGER PRIMARY KEY,person_id INTEGER,item TEXT,quantity INTEGER,paid INTEGER);
            CREATE TABLE bookings(booking_id INTEGER PRIMARY KEY,person_id INTEGER,location TEXT,starts_at TEXT,cancelled INTEGER,purpose TEXT);
            CREATE TABLE messages(message_id INTEGER PRIMARY KEY,person_id INTEGER,subject TEXT,body TEXT);
            CREATE TABLE deliveries(delivery_id INTEGER PRIMARY KEY,person_id INTEGER,destination TEXT,item TEXT,quantity INTEGER,status TEXT);''')
            if key=='tryout':
                c.executemany('INSERT INTO reports VALUES(?,?,?,?,?)',[(1,'2026-08-13','CS Auditorium','practice','Malli is safe at registration.'),(2,'2026-08-13','CS LAB','lost umbrella','Blue umbrella found.')])
                c.executemany('INSERT INTO people VALUES(?,?,?)',[(1,'Amaya','volunteer'),(2,'Bimal','volunteer'),(3,'Rookie','student')])
                c.execute("INSERT INTO sightings VALUES(1,1,'Registration desk','09:00','white with brown spots','confirmed')")
                c.executemany('INSERT INTO purchases VALUES(?,?,?,?,?)',[(1,1,'fish bun',2,1),(2,2,'fish bun',1,1),(3,2,'tea',2,1)])
            else:
                c.executemany('INSERT INTO reports VALUES(?,?,?,?,?)',[(47,'2026-08-14','CS Auditorium','missing cat','Gamage Malli missed his stage visit. Follow the snack and witness trails.'),(48,'2026-08-14','CS LAB','lost umbrella','An umbrella has escaped again.'),(49,'2026-08-13','Ruhuna Wala','practice','Yesterday was only a rehearsal.')])
                c.executemany('INSERT INTO people VALUES(?,?,?)',[(1,'Nimali Perera','volunteer'),(2,'Kasun Silva','volunteer'),(3,'Isuri Fernando','volunteer'),(4,'Amaya Dias','volunteer'),(5,'Bimal Jayasinghe','student'),(6,'Tharushi Fernando','volunteer')])
                c.executemany('INSERT INTO sightings VALUES(?,?,?,?,?,?)',[(1,1,'CS Auditorium','15:00','white with brown spots','confirmed'),(2,2,'Ruhuna Wala','15:35','white with brown spots','confirmed'),(3,1,'Sandaluthalaya','16:10','white with brown spots','confirmed'),(4,3,'Sandaluthalaya','16:20','white with brown spots','confirmed'),(5,3,'Main Library','16:35','white with brown spots','confirmed'),(6,5,'CS LAB','15:10','black cat','confirmed'),(7,4,'Students Canteen','16:15','white with brown spots','rumour')])
                c.executemany('INSERT INTO purchases VALUES(?,?,?,?,?)',[(1,1,'fish bun',1,1),(2,1,'fish bun',2,1),(3,2,'fish bun',4,1),(4,3,'water',2,1),(5,5,'fish bun',9,0),(6,2,'tea',2,1)])
                c.executemany('INSERT INTO bookings VALUES(?,?,?,?,?,?)',[(729,1,'Sandaluthalaya','16:00',0,'snack break'),(730,3,'Sandaluthalaya','16:15',0,'carrier'),(731,2,'CS LAB','16:10',0,'project'),(732,4,'Sandaluthalaya','16:20',1,'carrier')])
                c.executemany('INSERT INTO messages VALUES(?,?,?,?)',[(1,1,'bench','The blue bench is empty; a carrier volunteer left with Malli.'),(2,2,'rumour','A carrier might be a very large shopping bag.'),(3,3,'reunion','Gamage Malli is safe at the Main Library welfare desk. I moved him out of the rain. He now wants an attendance certificate.'),(4,4,'lost property','The umbrella is still waiting for its owner.')])
                c.executemany('INSERT INTO deliveries VALUES(?,?,?,?,?,?)',[(1,1,'Ruhuna Wala','water',2,'delivered'),(2,3,'Main Library','water',3,'delivered'),(3,3,'Main Library','water',1,'delivered'),(4,2,'CS LAB','water',5,'pending'),(5,3,'Main Library','towel',2,'delivered'),(6,1,'Sandaluthalaya','towel',4,'delivered'),(7,4,'Main Library','towel',1,'returned')])
        c.close();os.replace(temporary,path)

# The scratch-desk task also checks the resulting working directory.
next(level for level in COMPETITION_LEVELS if level['id']=='c-shell-03')['check_cwd']=True
next(level for level in COMPETITION_LEVELS if level['id']=='c-shell-05')['constructs'].append('append')

# Cross-subject story leads are optional, never scoring/unlock prerequisites.
by_id={level['id']:level for level in COMPETITION_LEVELS}
for case,related in {
 'c-sql-03':['c-linux-07'],
 'c-linux-04':['c-sql-05'],
 'c-shell-04':['c-linux-07'],
 'c-sql-08':['c-shell-08'],
 'c-shell-12':['c-sql-12','c-linux-06'],
}.items():
    by_id[case]['leads'].extend(related)
by_id['c-sql-03']['story']+=' The Linux sighting-log case records the same walk; matching the two is an optional cross-check.'
by_id['c-linux-04']['story']+=' Compare it with the SQL terrace reservation if you want another angle on the handoff.'
by_id['c-shell-04']['story']+=' This script preserves the same Malli lines used by the Linux witness search.'
by_id['c-shell-12']['story']+=' The SQL welfare receipt and the final Linux timeline entries independently support the destination.'


# Evidence waypoints on the responsive, stylized campus redraw (1600 x 800).
# Pins denote game evidence waypoints, not surveyed cat-sighting coordinates.
CAMPUS_PINS=[(350,640),(425,730),(430,885),(535,1010),(625,885),(610,745),
 (540,590),(480,465),(585,400),(748,240),(820,120),(1025,140),
 (1130,290),(905,280),(814,368),(1000,358),(1170,440),(850,470),
 (1020,485),(750,570),(900,580),(1110,580),(1210,690),(1040,680),
 (900,715),(788,800),(978,825),(1130,800),(1275,900),(1170,900),
 (1080,990),(945,990),(950,1100),(1100,1120),(1230,1050),(810,900)]
# Project the original campus footprint into the margin-free landscape drawing.
CAMPUS_PINS=[(round(100+(x-350)*1.44),round(65+(y-120)*.635)) for x,y in CAMPUS_PINS]
# Interleave subjects spatially instead of laying out three subject columns.
for key,cfg in GAMES.items():
    cfg['map_width']=1600;cfg['map_height']=800
    pins=CAMPUS_PINS if key=='competition' else [CAMPUS_PINS[i] for i in (0,3,6,9,12,15,18,21,24,27,30,33)]
    for level,(x,y) in zip(cfg['levels'],pins):level['map']={'x':x,'y':y}
# Start the report trail near the Computer Science / Science cluster, then
# follow related record locations across campus. Remaining file cases use
# other campus evidence waypoints rather than subject-specific columns.
_report_pins=[14,17,24,20,13,15,25,26,18,27,23,19]
_pin_order=_report_pins+[i for i in range(len(CAMPUS_PINS)) if i not in _report_pins]
for level,index in zip(COMPETITION_LEVELS,_pin_order):
    x,y=CAMPUS_PINS[index];level['map']={'x':x,'y':y}
