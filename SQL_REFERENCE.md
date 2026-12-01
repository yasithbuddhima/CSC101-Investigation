# CSC101:Investigation — SQL, Linux and shell field guide

This is the allowed reference for both games. Examples use unrelated training data: adapt their table names, paths and values to your task. The site’s evidence tables and file lists provide the real names. You do not need AI, external references, advanced SQL, recursive queries or window functions.

## The two games

- Tryout: 12 easy rehearsal tasks. Click Start to create your own count-up timer. Choose a detective alias to begin. Hints are free. After a run or submission attempt, Worked explanation shows a solution and explains it. Completing all tasks freezes your personal timer. Its leaderboard shows each player’s elapsed time and is separate from competition. Restart my tryout starts a fresh personal attempt and clears only that game’s score, hints and practice progress.
- Competition: CSC101:Investigation, 36 tasks, 90 minutes. Register a student ID, name and display name. The shared clock gives everyone the same time window. All SQL, Linux and Shell tasks open together: choose what you know best. You do not need to finish every task to win.
- Highest score wins. Equal scores use the earlier elapsed time at which the current score was reached; full completion receives no special priority. Each task awards points only once.
- Competition hints cost 25 points each. Wrong answers, ordinary SQL syntax mistakes and unsupported classroom-terminal commands cost nothing. Forbidden SQL operations receive two warnings, then 10-point deductions; ask an organizer to review accidental triggers.
- The rehearsal and investigation keep separate progress, scores and files. The navigation takes you to the current case files; your earlier work is preserved when the event changes.

## Using the interface

Open your case file from Home. The campus map fills the screen. Select a numbered marker to open its case; Back to campus returns to the same view. Use the map controls to zoom, then drag to move around. Show cases filters by subject; trails connect related leads rather than imposing prerequisites.

For SQL tasks, use the query editor, inspect the focused table cards and return the requested columns and ordering. Ctrl/Command + Enter runs the query.

For Linux tasks, type commands at the terminal prompt and press Enter. Up/Down recall history and Tab completes commands or paths. cd changes the working directory. clear clears the visible screen. Submit last command checks the last successful command using the directory where it ran. This allows exploratory commands without submitting all their output.

For Shell tasks, write the whole script in the nano-style editor. Ctrl+O opens Write Out; confirm the filename with Enter to save it under /campus/work/. Ctrl+T runs the script; Ctrl+X returns to campus. The footer buttons provide the same actions. Ctrl+K cuts a line and Ctrl+U pastes it; Alt+W searches if your browser reserves Ctrl+W. Tab inserts two spaces. Drafts are kept while browsing cases.

Shell Run preserves the task's directory, variables and scratch files. Submit always checks the complete script from fresh /campus evidence; include your setup commands. Reset terminal clears exploration, not points. For read in a script, use the input panel. In the Linux terminal, read name waits for the next line you enter.

An accepted case displays a celebration with awarded points. Back to campus closes the case; Review my evidence keeps it open. A case awards points only once.

## SQL: read, filter and order

```sql
SELECT title, room FROM workshops;
SELECT * FROM workshops LIMIT 10;
SELECT DISTINCT room FROM workshops ORDER BY room;

SELECT title, room
FROM workshops
WHERE day = '2026-01-01' AND seats >= 20
ORDER BY title;

SELECT title FROM workshops
WHERE room = 'Hall A' OR room = 'Hall B';

SELECT title FROM workshops
WHERE title LIKE '%robot%';

SELECT title FROM workshops
WHERE seats BETWEEN 10 AND 30;
```

SELECT names output columns. WHERE filters rows. AND requires both conditions; OR allows alternatives. Use parentheses to group conditions. Quote text with single quotes. LIKE uses % for any-length text and _ for one character. BETWEEN includes both boundaries. Comparison operators include =, !=, <, <=, > and >=.

ORDER BY is ascending by default; DESC reverses it. Add a second ordering column to break ties predictably. LIMIT applies after sorting.

```sql
SELECT title, seats FROM workshops
WHERE seats >= 10
ORDER BY seats ASC, workshop_id ASC
LIMIT 1;
```

Dates are ISO text and times are zero-padded. YYYY-MM-DD values and HH:MM values can be compared lexically. Boolean evidence fields use 1 and 0; check the task’s meaning rather than guessing.

## SQL: NULL, aggregates and groups

NULL means missing information; test with IS NULL or IS NOT NULL, not = NULL.

```sql
SELECT title FROM workshops WHERE tutor_id IS NULL;
SELECT title FROM workshops WHERE tutor_id IS NOT NULL;

SELECT COUNT(*) AS sessions FROM workshops;
SELECT COUNT(DISTINCT room) AS rooms FROM workshops;
SELECT SUM(seats) AS total_seats FROM workshops;
SELECT MIN(seats), MAX(seats), AVG(seats) FROM workshops;

SELECT tutor_id, SUM(seats) AS total
FROM workshops
WHERE cancelled = 0
GROUP BY tutor_id
HAVING SUM(seats) >= 50
ORDER BY tutor_id;
```

WHERE filters rows before grouping; HAVING filters resulting groups. COUNT(*) counts rows; SUM(quantity) adds quantities, which is different when one row represents several items. Group every selected column that is not aggregated. AS gives a result column a label.

## SQL: connect tables

```sql
SELECT w.title, t.name
FROM workshops AS w
JOIN tutors AS t ON t.tutor_id = w.tutor_id
WHERE w.cancelled = 0
ORDER BY w.title, t.name;

-- Keep tutors with no workshop at all:
SELECT t.tutor_id, t.name
FROM tutors t
LEFT JOIN workshops w ON w.tutor_id = t.tutor_id
WHERE w.workshop_id IS NULL
ORDER BY t.tutor_id;
```

JOIN keeps matching rows. LEFT JOIN also keeps unmatched rows from the left table and fills right-side columns with NULL. Aliases shorten names and resolve ambiguous columns. Joining two one-to-many tables can multiply rows; aggregate carefully rather than blindly summing a multiplied result.

## SQL: subqueries and absence

```sql
SELECT name FROM tutors
WHERE tutor_id IN (
  SELECT tutor_id FROM workshops WHERE seats >= 30
);

SELECT title FROM workshops
WHERE seats = (SELECT MAX(seats) FROM workshops);

-- Tutors with no uncancelled workshop:
SELECT t.tutor_id, t.name
FROM tutors t
WHERE NOT EXISTS (
  SELECT 1 FROM workshops w
  WHERE w.tutor_id = t.tutor_id AND w.cancelled = 0
)
ORDER BY t.tutor_id;
```

IN checks membership. A scalar subquery used with = should return one value. EXISTS tests whether at least one matching row exists. A correlated subquery refers to the current outer row, such as t.tutor_id. NOT EXISTS includes records with no related rows at all. NOT IN can behave unexpectedly when its subquery returns NULL; NOT EXISTS is a clearer absence test.

## SQL: set operations

```sql
-- Members of both lists:
SELECT tutor_id FROM morning_roster
INTERSECT
SELECT tutor_id FROM afternoon_roster
ORDER BY tutor_id;

-- Members of either list, without duplicates:
SELECT tutor_id FROM morning_roster
UNION
SELECT tutor_id FROM afternoon_roster;

-- Morning members absent from the afternoon:
SELECT tutor_id FROM morning_roster
EXCEPT
SELECT tutor_id FROM afternoon_roster;
```

Each component needs the same number of compatible columns. UNION removes duplicates; UNION ALL keeps them. INTERSECT gives the overlap; EXCEPT gives the difference. Put ORDER BY on the combined result.

## SQL: schema and permitted scope

```sql
SELECT name FROM sqlite_master
WHERE type = 'table'
ORDER BY name;

-- Comments begin with two dashes.
SELECT * FROM workshops LIMIT 5;
```

The game uses SQLite. SHOW TABLES is MySQL syntax and is not supported. The .tables command belongs to SQLite’s terminal program, not this website’s SQL editor. Use the table cards or sqlite_master.

One read-only statement per request; at most 500 returned rows and a bounded execution time. Writes, schema changes, PRAGMA, ATTACH, file functions and extension loading are unavailable. CREATE DATABASE, GRANT, REVOKE, TOP, ROWNUM and quantified ANY/ALL comparisons from the general DBMS manual must not be copied into this editor. No DDL, DCL, formal calculus, normalization proof, recursive CTE or window function is required by the current tasks.

## Linux: what this terminal is

The website provides a classroom shell with a virtual filesystem, not a full Bash instance or access to your PC. It never starts host processes. All players receive identical original evidence; each task’s scratch files are private to that player and game. Only /campus/work/ is writable. Paths outside /campus are inaccessible.

Supported commands: pwd, ls, cd, cat, head, tail, grep, find, sort, uniq, wc, echo, printf, read, mkdir, touch, cp, mv, rm, test, help and clear. Supported syntax includes variables, pipes, <, >, >>, for, if/else, while, [ tests ], command substitution and integer arithmetic. The sections below describe the supported subset precisely.

## Linux: navigation, listing and reading

```bash
pwd
ls
ls evidence
ls -a evidence
ls -l evidence
cd evidence
pwd
cd ..
cat evidence/fruit.txt
cat evidence/notes/a.txt evidence/notes/b.txt
head -n 3 evidence/fruit.txt
tail -n 2 evidence/fruit.txt
```

pwd prints the working directory. A relative path starts there; an absolute path starts with /. A single dot means the current directory, and .. its parent. Fresh tasks start at /campus. cd with no argument returns there in this classroom shell.

ls lists entries alphabetically, one per line. -a includes hidden names; the classroom listing omits the synthetic . and .. entries. -l uses a short d/f type prefix rather than GNU permission/date columns. These presentation differences are deliberate; do not parse real Linux permission bits from this teaching output.

cat concatenates files. head and tail accept -n NUMBER (0–500); the default is 10 lines. Use the spaced -n 3 form. Evidence files end in a newline, which matters when counting lines.

## Linux: grep and find

```bash
grep apple evidence/fruit.txt
grep -i apple evidence/fruit.txt
grep -n apple evidence/fruit.txt
grep -v apple evidence/fruit.txt
grep -c apple evidence/fruit.txt
grep -q apple evidence/fruit.txt

find evidence -type f -name "*.log"
find evidence -type d
```

grep prints matching lines. -i ignores case, -n adds line numbers, -v keeps nonmatching lines, -c prints the matching count, and -q sets success/failure without printing. Flags may be combined. In this classroom implementation, patterns are literal text with optional ^ start and $ end anchors; full regular expressions, grep -E and backreferences are not supported. -F treats even anchors literally. A match exits with status 0; no match exits 1.

find searches recursively inside its starting path. -type f means regular files; -type d means directories. -name matches filename wildcards (*, ?, brackets). Quote the pattern. Output uses the supplied starting path, so find evidence produces evidence/... paths. find -exec, shell execution and arbitrary flags are unavailable.

## Linux: sorting, uniqueness and counts

```bash
sort evidence/fruit.txt
sort -r evidence/fruit.txt
sort -n evidence/prices.txt
sort evidence/fruit.txt | uniq
sort evidence/fruit.txt | uniq -c
sort -u evidence/fruit.txt
cat evidence/fruit.txt | wc -l
cat evidence/fruit.txt | wc -w
cat evidence/fruit.txt | wc -c
wc -l evidence/fruit.txt
```

sort orders lines. -r reverses ordering; -n sorts numerically (this classroom mode expects one number per line); -u removes duplicates. uniq removes adjacent duplicates, so sort first when duplicates can be separated. uniq -c prefixes each line with its count, right-aligned to seven characters and one space.

wc -l counts newline characters, -w whitespace-separated words, -c UTF-8 bytes. No flag prints all three counts. A named input file adds its filename to the output; piped input does not. Pipes send one command’s standard output into the next command’s input. They do not change the evidence file.

```bash
grep -i apple evidence/fruit.txt | sort | uniq -c
sort -n evidence/prices.txt | head -n 1
```

## Linux: scratch files and redirection

```bash
mkdir /campus/work/review
mkdir -p /campus/work/review/drafts
touch /campus/work/empty.txt
cp evidence/fruit.txt /campus/work/fruit-copy.txt
mv /campus/work/fruit-copy.txt /campus/work/review/fruit.txt
rm /campus/work/empty.txt

echo first > /campus/work/notes.txt
echo second >> /campus/work/notes.txt
cat /campus/work/notes.txt
wc -l < evidence/fruit.txt
```

mkdir makes directories; -p creates missing parents. touch creates an empty scratch file if missing. cp copies a file; mv renames/moves scratch files; rm removes a scratch file. No recursive deletion or moving/deleting evidence is allowed. Destination parent directories must already exist unless mkdir -p creates them.

> replaces a file’s contents, >> appends, and < supplies a file as standard input. Redirection normally produces no terminal output. The site shows scratch-file contents beneath a run so you can inspect output saved to a file. Work is bounded to keep mistakes small; evidence remains unchanged.

## Shell: variables, echo, printf and read

```bash
badge="Garden Team"
echo "$badge"
echo "Assigned to $badge"
echo '$badge'
printf '%s\n' "$badge"

read destination
echo "Destination: $destination"
```

Assignments have no spaces around =. Reference a value with $name or ${name}. Double quotes expand variables; single quotes keep literal text. Quote values containing spaces. echo adds a newline unless -n is used. printf supports %s, %d, %%, and \n / \t escapes in its format string. Repeating a printf format for extra arguments, alignment formatting and GNU extensions are not implemented.

read accepts one variable name and consumes one line from the Script input panel. For a task with the default input Hall A, supply that in the panel; read destination stores it without printing. The grader can use another input to check that your script reads the variable rather than hard-coding the example.

## Shell: if, tests and else

```bash
if [ -f evidence/fruit.txt ]; then
  echo "FILE READY"
else
  echo "FILE MISSING"
fi

read count
if [ "$count" -ge 4 ]; then
  echo "ENOUGH"
else
  echo "NEED MORE"
fi
```

Spaces inside [ and ] matter: they are separate tokens. -f tests for a file; -d for a directory; -n for a nonempty string; -z for an empty string. String tests use = or !=. Integer comparisons use -eq, -ne, -lt, -le, -gt and -ge. Finish with fi. The command form test is also available. elif, compound test expressions and functions are not part of this subset; use nested if blocks if necessary.

## Shell: for loops and wildcards

```bash
for team in Red Blue Green; do
  echo "Team $team"
done

for file in evidence/notes/*.txt; do
  cat "$file"
done
```

for assigns each list item to the variable and executes the body. A filesystem wildcard expands in alphabetical path order and does not cross directory boundaries. * means zero or more characters; ? means one. Finish the loop with done. Use literal lists or an unquoted path wildcard; variable-driven Bash word-splitting and advanced globbing are not implemented.

## Shell: while, integer arithmetic and a bounded countdown

```bash
n=4
while [ "$n" -gt 0 ]; do
  echo "$n"
  n=$((n-1))
done

while read team; do
  echo "Received: $team"
done
```

while repeats while its command/test succeeds. Update the tested variable so the loop ends. The read loop stops at the end of the input panel. Arithmetic supports integer +, -, *, / and %. Division truncates toward negative infinity in this teaching implementation; tasks use positive counters. No exponentiation or arbitrary expression execution is available. A script step limit stops accidental endless loops.

## Shell: command substitution

```bash
count=$(wc -l < evidence/fruit.txt)
echo "Lines: $count"

if [ "$count" -ge 4 ]; then
  echo "LARGE LIST"
else
  echo "SMALL LIST"
fi
```

$(command) captures output with trailing newlines removed. $((expression)) computes integer arithmetic; these are different constructs. Use input redirection with wc to capture only the count rather than a count plus filename. Backticks are not supported. Substitution output and read values stay data; they are not executed again as shell commands.

## Shell: supported syntax and limits

Use a new line or semicolon between commands. Write control blocks in the forms shown above (for ...; do, if ...; then, while ...; do). Comments start with #. The Linux prompt provides command history, directory changes and completion; the script editor runs complete scripts. These are classroom tools with a persistent exploratory workspace, not a full operating-system PTY. It has no host shell, editor programs, packages, networking, environment secrets, executable scripts, permissions changes, background jobs, && / ||, arrays, functions, here-documents or unrestricted regular expressions.

Limits: script 12,000 characters; input 4,000 characters; 1,200 interpreted steps; at most 100 loop items; output and individual scratch files bounded to 20,000 characters. Errors explain unsupported features. These errors do not cost points. If a valid technique is outside this documented subset, use an equivalent supported form and tell the organizer for a guide improvement.

## Before pressing Submit

- Check which game and subject are selected. Tryout and competition points are separate.
- SQL: return the exact requested columns, rows and order. Query the evidence rather than emitting typed answers.
- Linux/Shell: submit the whole reproducible command/script from fresh /campus. Use the requested technique, read the required evidence and produce the exact output or scratch files.
- For read tasks, use variables correctly; changing the input should change the result where appropriate.
- Explore freely. Wrong answers cost no points. Use the rehearsal explanations to learn the submission controls.
- In the competition, choose another task or subject when stuck. Highest points wins even if the story is unfinished.
