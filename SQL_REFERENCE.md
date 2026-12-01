# SQL field guide


All examples use unrelated training data. Every required investigation can be solved using the commands here. Table and column names appear in the game’s schema panel. SQL keywords are case-insensitive; quoted text values must match the data.


## Read and filter


```sql
SELECT title, room FROM workshops;
SELECT DISTINCT room FROM workshops;
SELECT * FROM workshops WHERE room = 'Hall A';
SELECT * FROM workshops
WHERE day = '2026-01-01' AND seats >= 20;
SELECT * FROM workshops WHERE room = 'Hall A' OR room = 'Hall B';
SELECT * FROM workshops WHERE title LIKE '%robot%';
SELECT * FROM workshops WHERE seats BETWEEN 10 AND 30;
SELECT * FROM workshops WHERE room IS NULL;
SELECT * FROM workshops WHERE room IS NOT NULL;
SELECT * FROM workshops WHERE room != 'Hall A';
```


Put text in single quotes. Use AND for conditions that must all hold, OR for alternatives, and parentheses to group conditions. SELECT * is useful for exploring records. NULL represents missing information.


## Order and limit


```sql
SELECT title, seats FROM workshops
ORDER BY seats DESC, title ASC LIMIT 10;
```


ASC is ascending (the default), DESC descending. ISO dates and zero-padded HH:MM times can be compared as text. Return columns in the order requested by each task.


## Connect tables


```sql
SELECT w.title, t.name
FROM workshops AS w
JOIN tutors AS t ON t.tutor_id = w.tutor_id;

SELECT w.title, t.name
FROM workshops w
LEFT JOIN tutors t ON t.tutor_id = w.tutor_id;
```


JOIN keeps matching rows. LEFT JOIN also retains unmatched rows from the left table. Aliases shorten table names. Prefix ambiguous columns with their table alias.


## Count and group


```sql
SELECT room, COUNT(*) AS sessions, SUM(seats) AS total
FROM workshops
WHERE day = '2026-01-01'
GROUP BY room
HAVING SUM(seats) >= 50
ORDER BY room;
```


WHERE filters individual records; GROUP BY collects records; HAVING filters groups. COUNT(*), SUM(column), MIN(column), MAX(column), AVG(column) are available. Group every selected column that is not aggregated.


## Subqueries


```sql
SELECT name FROM tutors
WHERE tutor_id IN (
  SELECT tutor_id FROM workshops
  WHERE seats > 30
);

SELECT title FROM workshops
WHERE seats = (SELECT MAX(seats) FROM workshops);
```


IN matches any value returned by a one-column subquery. A scalar subquery used with = should return one value. Subqueries can themselves contain joins, grouping and filtering.


## Explore the schema


```sql
SELECT name, sql FROM sqlite_master WHERE type = 'table';
-- This is a comment. Explain your investigation here.
SELECT * FROM workshops LIMIT 10;
```


The game accepts one read-only SQL statement per request. End it with an optional semicolon. sqlite3 shell commands such as .tables are not SQL; use the provided schema or sqlite_master instead. Editing records, PRAGMA, ATTACH, file functions and server access are unavailable. Syntax errors do not cost points. Queries are limited to 500 returned rows and a short execution time.


## Submission checklist


Return exactly the requested evidence columns, matching rows and specified order. Query the evidence tables: returning hard-coded answers is insufficient. You can explore freely before submitting. Each hint costs 25 points. Wrong answers cost no points. Two warnings precede 10-point penalties for blocked forbidden operations; ask the organizer to review accidental triggers.


## Second edition: syllabus and SQLite scope


This field guide adapts the organizer's Complete DBMS Manual: All SQL Commands, Syntax & Theoretical Foundations (dbms-commands-and-theory-guide-v2.md). Use this SQLite edition during CSC101. It contains all techniques used by the official solutions, including the extension examples below. Example values and tables are unrelated to the mystery.


The manual spans several database dialects. In this game use LIMIT, not TOP or ROWNUM. CREATE DATABASE, GRANT, REVOKE, TRUNCATE and quantified ANY/ALL comparisons are not SQLite game commands. CREATE, ALTER, DROP, INSERT, UPDATE, DELETE and PRAGMA are unavailable in the shared read-only investigation. Do not try them in this editor. The manual's written clause order is SQL syntax order, not the database's physical execution order. No schema editing or formal calculus notation is required as a submission.



## Set operations and relational algebra


Projection corresponds to selecting columns (use DISTINCT for set semantics), selection to WHERE, join to JOIN, intersection to INTERSECT and difference to EXCEPT. Each component of a set operation needs the same number of compatible columns. UNION removes duplicates; UNION ALL keeps them.


```sql
-- Workers registered for both workshops:
SELECT worker_id FROM morning_enrolment
INTERSECT
SELECT worker_id FROM afternoon_enrolment;

-- Trained workers who have no confirmed assignment:
SELECT worker_id FROM trained_workers
EXCEPT
SELECT worker_id FROM assignments WHERE status = 'confirmed';

-- Combine two archives; order the complete result:
SELECT worker_id FROM archive_a
UNION
SELECT worker_id FROM archive_b
ORDER BY worker_id;
```


Prefer explicit JOIN ... ON over NATURAL JOIN: identically named columns can have different meanings. LEFT JOIN keeps unmatched rows and fills the right side with NULL. CROSS JOIN generates all pairs and can create a very large result.



## Correlated subqueries, EXISTS and interval logic


```sql
-- A correlated subquery refers to the current outer row (w).
SELECT w.worker_id, w.name
FROM workers w
WHERE NOT EXISTS (
  SELECT 1 FROM assignments a
  WHERE a.worker_id = w.worker_id
    AND a.status = 'confirmed'
    AND a.starts_at <= '2026-01-01 09:10:00'
    AND a.ends_at >= '2026-01-01 09:20:00'
);
```


This eliminates workers with one assignment covering the entire interval. Merely touching or partially overlapping the interval is different. Compare both endpoints. BETWEEN includes its endpoints. Avoid NOT IN when its subquery might return NULL; NOT EXISTS expresses absence directly.



## NULL and signed stock ledgers


```sql
SELECT worker_id, item, SUM(change) AS net_stock
FROM stock_changes
WHERE happened_at <= '2026-01-01 09:00:00'
GROUP BY worker_id, item;

SELECT COALESCE(NULL, 0); -- returns 0
SELECT CASE WHEN seats >= 20 THEN 'large' ELSE 'small' END
FROM workshops;
```


Issues are positive; returns negative. COUNT of transactions is not quantity held. Aggregate before joining other one-to-many tables, otherwise joins may multiply ledger rows. COALESCE supplies a fallback for missing values.



## CTEs: name an intermediate result


```sql
WITH totals AS (
  SELECT worker_id, SUM(change) AS quantity
  FROM stock_changes
  GROUP BY worker_id
), enough AS (
  SELECT worker_id FROM totals WHERE quantity >= 5
)
SELECT w.name FROM workers w
JOIN enough e ON e.worker_id = w.worker_id;
```


WITH defines statement-local query results, similar to named intermediate relations in relational algebra. It does not create or modify a table. Several CTEs can be separated by commas.



## Relational division: EVERY required item


“For every requirement, there is enough stock” can be written as “there exists no requirement with insufficient stock.” This is the relational division idea in the supplied manual.


```sql
WITH stock AS (
  SELECT worker_id, item, SUM(change) AS qty
  FROM stock_changes
  WHERE happened_at <= '2026-01-01 09:00:00'
  GROUP BY worker_id, item
)
SELECT w.worker_id
FROM workers w
WHERE NOT EXISTS (
  SELECT 1 FROM required_equipment r
  WHERE COALESCE((
    SELECT s.qty FROM stock s
    WHERE s.worker_id = w.worker_id AND s.item = r.item
  ), 0) < r.minimum
);
```


Missing stock becomes zero. This handles duplicate ledger entries, returns and quantities greater than one. A simple COUNT comparison does not necessarily mean all distinct requirements are met.



## Latest version per record: window function extension


```sql
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY document_id ORDER BY version_no DESC
  ) AS rn
  FROM document_versions
  WHERE edited_at <= '2026-01-01 12:00:00'
)
SELECT document_id, version_no, body
FROM ranked
WHERE rn = 1 AND status = 'active';
```


PARTITION BY starts numbering independently for each document. ORDER BY ... DESC makes the newest version number 1. Apply the time cutoff before ranking, and status filters afterwards. Otherwise a withdrawn document can incorrectly revive its previous version. The same task can be solved with a correlated MAX(version_no) subquery; window functions are a convenience, not a mandatory syntax.



## SQLite timestamps and text tools


```sql
-- Camera clock is 90 seconds ahead; subtract its offset:
SELECT datetime('2026-01-01 10:01:30',
                printf('%+d seconds', -90));
-- Result: 2026-01-01 10:00:00

SELECT datetime('2026-01-01 10:00:00',
                printf('+%d minutes', 7));
-- Result: 2026-01-01 10:07:00

SELECT 'Room A' || ' > ' || 'Room B'; -- concatenate text
SELECT instr('|A|B|', '|B|'); -- positive position if found, 0 otherwise
```


Use complete ISO timestamps when comparing across a day. datetime returns YYYY-MM-DD HH:MM:SS. printf inserts numeric quantities into a modifier string; %+d includes a plus or minus sign. Use a delimiter around visited node names so one name does not accidentally match part of another.



## Bounded route search: recursive CTE extension


This complete unrelated example searches a directed graph. The anchor creates the starting route; the recursive term extends it one edge at a time. Limits and visited-node checks ensure termination. The game's route limits are defined in its evidence protocols.


```sql
WITH RECURSIVE
edges(origin, destination, cost) AS (
  VALUES ('A','B',2), ('B','C',3), ('A','C',7), ('C','A',1)
),
routes(location, path_text, visited, minutes, hops) AS (
  SELECT 'A', 'A', '|A|', 0, 0
  UNION ALL
  SELECT e.destination,
         r.path_text || ' > ' || e.destination,
         r.visited || e.destination || '|',
         r.minutes + e.cost,
         r.hops + 1
  FROM routes r JOIN edges e ON e.origin = r.location
  WHERE r.hops < 3
    AND r.minutes + e.cost <= 10
    AND instr(r.visited, '|' || e.destination || '|') = 0
)
SELECT path_text, location, minutes
FROM routes WHERE location = 'C'
ORDER BY minutes, path_text;
```


This returns A > B > C (5) and A > C (7). Additional edge conditions, such as accessibility or closure status, belong inside the recursive term. To find the earliest acceptable arrival, compute arrivals, filter them to the destination's staffed window, then take MIN of those remaining. The fastest route may arrive before staff are present.



## Combining evidence without changing the database


Build one CTE for each independently checked claim, then join the surviving candidates. Use NOT EXISTS for exclusions and missing requirements; use GROUP BY and MIN when several routes support the same conclusion. Only the final SELECT's rows are submitted. Query the schema and protocols whenever you need precise column names or rules. All displayed return columns and requested ordering matter.


The theory manual additionally covers normalization, dependencies and relational calculus. Those help reason about data, but you are not required to submit formal algebra, calculus, DDL or DCL in this edition.
