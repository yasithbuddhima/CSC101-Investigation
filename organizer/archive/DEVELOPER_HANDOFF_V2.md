# CSC101: The Gamage Malli Files — current developer / AI handoff

Updated **27 November 2026**, edition **2**. Project: `/home/rick/university-sql-mystery`. Private: contains solutions and security details. The original edition-1 handoff is preserved in `organizer/archive/DEVELOPER_HANDOFF_V1.md`; its six-level counts, ending and file paths are historical, not current behavior.

## Product and organizer decisions
CSSC (Computer Science Students Community), University of Ruhuna, Wellamadama main campus, Matara, Sri Lanka, is organizing a physical CSC101 SQL mystery. Event date undecided. Around 100 individual participants, Ubuntu and Windows university computers; browser interface, SQLite evidence, university LAN hosting with a later online deployment path. Either OS may host and software can be installed. Two-hour session, about 90 minutes solving. Basic SQL, joins and subqueries are familiar. No AI, outside help, collaboration or external references. Provide a complete command-and-example guide for all required techniques. Keep every project file in this folder. No site has been published.

Current title: **CSC101: The Gamage Malli Files**; CSC101 must remain. English, occasional accurate Sinhala, fictional human characters and a playful detective look are approved. Branding can be revised. No logo or cat photo supplied.

Gamage Malli is the beloved real campus cat, white with brown spots. He wanders everywhere and sometimes plays on the lecture-room stage. Story must concern his disappearance, with funny, affectionate treatment and a safe ending. Real campus locations: CS Auditorium (within CS department), CS LAB, Art Wala / Ruhuna Wala (open-air theatre), Sandaluthalaya (elevated terrace/viewpoint). The latter spelling supersedes earlier variants pending organizer confirmation. Official map reference: https://www.tec.ruh.ac.lk/assets/docs/student-handbook/handbook-2019.pdf . Local nickname meanings come from organizer. Fictional walkways, cameras, welfare refuges and schedules are game evidence, not real-campus navigation claims.

Registration uses real name, student ID and chosen display name. Examples `SC/2024/14250`, `SC/CS/2025/14964`. Highest points wins; earliest ALL-level completion breaks equal scores. Live leaderboard never freezes. Identical database and challenges for every player: randomized evidence was explicitly rejected. Branching investigations unlock later case files; progressively filled story map. Require SQL evidence, not just a typed answer. Hints cost points. After two warnings, confirmed violations should cost 10 points with review possible. Ordinary syntax mistakes/wrong answers should not be penalized.

Organizer asked about dynamic CTF flags: implemented account-specific completion receipts issued after accepted SQL. They do not randomize the mystery and do not prevent query sharing or prove authorship.

## Why edition 2 exists
Organizer ran the first pilot; almost all students finished the entire six-level game within about ten minutes. Edition 2 keeps six introductory tasks but replaces the old final reveal with an empty-bench discovery, then adds six harder tasks. New 80–90-minute pacing is a design target, not validated duration. Returning pilot students know the first act; account for that in a new pilot.

NotebookLM share URL was inaccessible to the web tool. Organizer supplied **`dbms-commands-and-theory-guide-v2.md`** locally instead. That general DBMS manual was read and used; it is not a narrative document. It covers retrieval, joins, grouping, subqueries, set operations, relational division and theory across dialects. It is read-only here and remains unchanged. The adapted **`static/reference.html`** explains SQLite scope and adds CTE, timestamp, window-function and recursive-route worked examples absent from the supplied manual. DDL, DCL, writes, formal calculus and normalization submissions are not required. Do not claim the unread NotebookLM artifact itself was consulted.

## Current story, levels and private answers
On fictional incident date 2026-08-14 (not event date), Gamage Malli misses his stage appearance. Sightings and fish-bun purchases lead to a Sandaluthalaya booking. The blue bench is empty: a volunteer has moved the cat during rain. Clock corrections, bulletin versions, alibis, stock ledgers and step-free routes identify the real rescue. **Isuri Fernando (V-03), Main Library welfare desk, earliest staffed arrival 17:04**. The cat slept through the search and requests an attendance certificate.

| ID | Unlocks after | Points | Evidence / concepts |
| --- | --- | ---: | --- |
| brief | none | 100 | Correct incident report: 47, W-204 |
| witness | brief | 150 | Joined witness: Ruhuna Wala, PAW-17 |
| snacks | brief | 150 | SUM/HAVING: P-001 Nimali (3), P-002 Kasun (4) |
| route | witness | 200 | Ordered matching sightings: 201 and 202; last points to Sandaluthalaya |
| helper | snacks | 200 | Qualifying buyer and booking: P-001, B-729 |
| final | route AND helper | 300 | M-PAWS, empty bench; this ID now marks midpoint, not ending |
| clocks | final | 250 | Correct signed camera offsets; verified blue-collared white/brown cat |
| revisions | final | 250 | Latest revision per bulletin before cutoff, then retraction handling |
| alibi | clocks AND revisions | 300 | EXCEPT / NOT EXISTS; whole verified handoff alibi versus partial overlap |
| supplies | clocks AND revisions | 350 | Signed ledger + every minimum requirement (relational division) |
| paths | alibi AND supplies | 400 | Recursive directed paths, no cycles, accessible/open, hop/time bounds |
| reunion | paths | 500 | Combine latest bulletin, training, alibi, complete kit, legal route and staffing window |

Max **3,150** points. Two hints per level, **25** each. Up to 600 hint deductions. Wrong answers cost zero. Scores can be negative. Reference solution syntax is illustrative: equivalent read-only SQL is accepted if output and observed table reads satisfy checks. Full solutions in `organizer/SOLUTIONS.sql`; detailed results and pacing hypotheses in `organizer/EDITION_2_DESIGN.md`.

Critical late-case traps: positive clock offsets mean ahead, not behind; cutoff before latest-version selection, retraction after; cancelled duty is not an alibi; entire interval coverage differs from overlap; returns reduce stock; replacement after cutoff does not help; duplicate entries are not distinct supplies; directed stairs/closed edges cannot be used; fastest route arrives before staffing, so earliest acceptable arrival is later.

## Implementation and file map
Python standard library, SQLite, plain HTML/CSS/JavaScript. No dependencies or build step. Intended Python 3.11+; verification used 3.14.7. Browser clients need no SQLite installation.

- `app/game.py`: deterministic data generator, 12 level definitions, stories, points, dependencies, solutions, required table reads and hints. `DATA` from CSC_DATA_DIR; default project data folder. `build()` creates only if edition-2 mystery file is absent, using `.building` then atomic replace. It does not migrate/rebuild an existing database after content edits.
- `app/server.py`: standard-library threaded HTTP server, registration, hashed-cookie sessions, query restrictions, score/timer/state, tokens and audit. A global lock serializes API work. Database schema creation occurs at import.
- `static/index.html`: home/registration. `static/investigation.html`: map and SQL workspace. `static/leaderboard.html`: separate public live standings. `static/admin.html`: unlisted control-room login and management. Shared `style.css` and page-aware `app.js` provide original cat artwork, illustrated connected case map, focused schema cards, scoreboard podium/search/progress, and admin tools. Per-case drafts survive switching cases in memory, not reload. Poll every ten seconds; clock ticks each second and freezes while paused. Map geography is illustrative.
- `static/reference.html`: playable SQL field guide at `/reference`, all required syntax with unrelated examples and dialect cautions. `SQL_REFERENCE.md` is its shareable Markdown edition. Keep both synchronized when editing teaching material.
- `dbms-commands-and-theory-guide-v2.md`: user-supplied syllabus material, unchanged.
- `data/mystery-v2.db`: edition-2 fictional evidence, generated automatically.
- `data/competition-v2.db`: edition-2 private persistent accounts, solves, hints, audit and shared timer.
- `data/mystery.db`, `data/competition.db` (if present): preserved pilot files, ignored by current server. Do not import old solves into edition 2.
- `organizer/RUNBOOK.md`, `EDITION_2_DESIGN.md`, `SOLUTIONS.sql`: private current operational/content material. `organizer/archive/`: historical v1 documentation.
- `tests/test_game.py`: evidence/security regression tests. `tests/test_flow.py`: real handlers exercised without sockets (all-level flow, hints, duplicate awards, receipts, penalties and deadline gates). `tests/test_http.py`: network HTTP registration-to-all-solves test. `tests/test_support.py`: shared temporary-data bootstrap.
- `REQUIREMENTS.md`: historical decisions, with current edition addendum. This handoff is consolidated current guidance.

Never distribute this project folder to players or serve it as a generic static root. They receive only the game URL and reference. Expected answers and account data must remain private.

### Evidence schema
Original tables:

```text
reports(report_id, day, location, category, description, witness_code)
statements(witness_code, destination, clue_code, statement)
people(student_code, name)
purchases(purchase_id, student_code, day, item, quantity)
sightings(sighting_id, day, location, description, seen_at, next_location)
bookings(booking_code, student_code, day, location, starts_at)
messages(message_code, booking_code, hiding_spot, explanation)
```

Second-act tables:

```text
protocols(code PRIMARY KEY, rule)
cameras(camera_id PRIMARY KEY, location, offset_seconds)
camera_events(event_id PRIMARY KEY, camera_id, recorded_at, coat, collar, verified)
bulletin_revisions(bulletin_id, revision_no, edited_at, status, subject,
                   volunteer_code, destination) -- composite PK bulletin_id + revision_no
volunteers(volunteer_code PRIMARY KEY, name, carrier_trained)
duties(duty_id PRIMARY KEY, volunteer_code, starts_at, ends_at, status)
kit_requirements(item PRIMARY KEY, min_qty)
kit_ledger(entry_id PRIMARY KEY, volunteer_code, item, delta, happened_at)
walkways(edge_id PRIMARY KEY, origin, destination, minutes, is_open, step_free)
refuges(location PRIMARY KEY, staffed_from, staffed_until, reunion_note)
```

Dates/times ISO text; camera/duty/etc timestamps include date and HH:MM:SS. Game rules live in protocols. All evidence is queryable from first unlocked level; locks restrict prompts and scoring, not access to tables. Table schemas are derived server-side; each unlocked level receives a schemas array with its required tables plus extra leads defined in DISTRACTORS. No complete schema blob is delivered. Locked levels have empty arrays. This is guidance, not a SQL access restriction.

Competition schema (WAL mode):

```text
players(id PRIMARY KEY, name, display UNIQUE, session, violations DEFAULT 0, penalty DEFAULT 0, adjustment DEFAULT 0)
solves(player, level, at, token, PRIMARY KEY(player, level))
hints(player, level, n, PRIMARY KEY(player, level))
audit(at, player, kind, detail)
settings(key PRIMARY KEY, value)
```

Session hashes are SHA-256. Timestamps in competition state are Unix seconds. An additive migration adds players.adjustment with default zero to existing state. Settings now also hold clock_status and paused_remaining. No general migration framework, account recovery or retention automation exists.

## Routes, API and control room

GET whitelist: `/`, `/investigation`, `/leaderboard`, `/control-room`, `/style.css`, `/app.js`, `/reference`. `/control-room` is unlisted in public navigation, but its security comes from authenticated APIs. All API routes are POST JSON.

| Route | Body / result |
| --- | --- |
| `/api/register` | id, name, display; sets participant cookie |
| `/api/clock` | Public start, remaining, status |
| `/api/leaderboard` | Public live standings with display names, never real names/IDs |
| `/api/state` | Participant session required; progress, case-scoped schemas, stories, own hints/receipts, clock, public standings |
| `/api/query`, `/api/submit` | level, sql; event must be running and level unlocked |
| `/api/hint` | level; running/unlocked/unsolved, next hint costs 25 |
| `/api/admin/login` | admin token; separate eight-hour random HttpOnly SameSite=Strict admin cookie |
| `/api/admin/logout` | Revoke current admin session, clear cookie |
| `/api/admin/state` | Admin cookie required: users, real names/IDs, scores, hints, penalties, adjustments, clock and last 100 audit entries |
| `/api/admin/action` | Admin cookie required: start / pause / resume / stop / restart / adjust_score |
| `/api/start` | Retired, returns 404; no token-based direct start |

Admin action start only begins a waiting event (repeated running start is harmless). Pause stores remaining time and blocks queries/hints/submissions; resume preserves remaining time. Stop requires confirm=STOP and closes the event. Restart requires confirm=RESTART and starts 90 minutes while retaining all accounts/progress/hints/scores. It does not reset the competition. Score changes take player ID, integer delta ±10000, and reason (3–300 chars), add to players.adjustment and are audited. Admin sessions are server-side in memory and invalidated by process restart; token login failures are limited to five per IP per minute. This is a narrow login limit, not a global traffic limit.

Student IDs use `SC/(?:CS/)?20\d{2}/\d{5}`, uppercase; real name 2–80 chars, unique display name 2–40. Identity is self-declared; no SSO or recovery workflow. Only display name appears publicly.

Ranking: solved points minus hints/penalties plus additive adjustment, descending; earlier final completion breaks full-finisher ties, then display name stabilizes display order. Non-finishers tied on points need an agreed prize policy. Leaderboard remains live throughout.

## Security and integrity: actual guarantees and limits
Evidence queries use separate read-only SQLite connection; account/scoring SQL is parameterized. SQLite authorizer permits SELECT/reads/functions/recursive CTEs, blocks writes/DDL/ATTACH/PRAGMA and explicitly file/extension functions. Most functions are otherwise allowed. Single statement, <=12,000 characters; VM progress timeout about 1.5s (checked every 1,000 steps), <=500 output rows, SQLite length limit 200,000 bytes. HTTP body limit 16,000 bytes. Basic same-origin check when Origin is supplied; textContent rendering prevents evidence/display-name HTML injection.

Checking compares output values/column order/row order to private reference result and requires reads of designated tables. Labels are not checked. Irrelevant table reads plus hard-coded output can beat the current heuristic; it does not prove reasoning. Unordered alternative queries can fail if row order differs. Do not require exact SQL text, since equivalent solutions are legitimate.

Account-specific completion receipts use HMAC-SHA256 of ID + level, truncated to 24 hex characters, format CSC101{...}. Stored on first solve and exposed in own state, not a separate player flag submission flow. Not displayed as an independent UI feature. Stable CSC_SECRET needed across restarts; existing stored receipts persist. Query sharing remains possible.

Denied authorizer actions warn twice, then add 10 to stored penalty per blocked attempt. This is not robust attack-intent classification; innocent unsupported operations can trigger it. Normal syntax/wrong-answer errors do not cost points. General website-attack detection requested by user is NOT implemented. Review disputed penalties manually; no admin review UI.

Development HTTP server, global API lock, repeated per-player leaderboard queries, no comprehensive rate limiter, socket timeout, worker isolation or strong memory sandbox. Query VM timeout does not guarantee every allocation/operation is bounded. No authenticated student identity, account recovery, destructive competition-reset UI, exports or automated backup. Control room now has clock controls, user review, audited adjustments and recent activity. Submission timing is checked again before grading; test deadline boundaries when deploying. Do not call this production-hardened. Internet deployment needs production serving, HTTPS reverse proxy, throttling and supervision. LAN performance with 100 clients is unverified.

## Running and state management
From project root:

```sh
python3 app/server.py
# LAN:
CSC_HOST=0.0.0.0 python3 app/server.py
```

Windows PowerShell: `$env:CSC_HOST = '0.0.0.0'` then `py app/server.py`. Local URL `http://127.0.0.1:8000`; LAN clients use server LAN IP and port 8000. Firewall/client isolation may need campus IT. Open `/control-room` directly and sign in with the printed admin token. Repeated Start does not reset a running clock; explicit Restart does.

server-config.json defaults to 0.0.0.0:8000 for LAN use. Environment overrides: CSC_HOST, PORT, CSC_ADMIN_TOKEN (random if absent), CSC_SECRET (random if absent), CSC_HTTPS (`1` adds Secure cookie; only for actual HTTPS), CSC_DATA_DIR (override private data directory, useful for isolated tests). Keep secrets out of source and documentation.

Stop server before simple file-copy backups/resets; WAL data can be in companions. Prefer SQLite backup API for a live backup. Archive rehearsal state and deliberately reset competition-v2 before a fresh event; do not delete real registrations without organizer agreement. To revise evidence generation after an existing file was created, stop, archive mystery-v2 and regenerate; do not silently overwrite an active competition's evidence.

## Verification and next work
Current automated run: **31 tests passed; one HTTP integration test skipped** because this environment cannot bind a listening socket. Python compilation and JS syntax check passed. No successful browser visual verification, full network HTTP run, Windows test, 100-client load test or edition-2 student pilot recorded. A Firefox headless preview attempt crashed before producing a screenshot.

```sh
python3 -m unittest discover -s tests -v
python3 -m py_compile app/game.py app/server.py
node --check static/app.js
```

Tests cover exact new expected results, offset sign, retraction/cutoff ordering, interval boundaries, returns/late stock, route exclusions/cycle bounds, staffed-arrival final result, dependency graph, generator idempotence, read-only restrictions and limits. All test modules import test_support to choose temporary CSC_DATA_DIR before importing server. HTTP/handler fixtures also use isolated clean competition state. The network integration test remains skipped when binding sockets is unavailable. Socket-free handler coverage is not a browser or network test.

Next priorities: run real browser/HTTP flow on an unrestricted host, verify visual layout, pilot difficulty with representative students (measure per-case times/hints), verify 100-user campus capacity, improve query isolation/concurrency, add account recovery and exports, review abuse classification and deadline boundaries. Confirm title/spelling/assets/date when needed. Preserve settled choices: identical evidence, individual play, live leaderboard, SQL submissions, all necessary reference examples and highest-points ranking.


## Interface references and readiness

See `organizer/INTERFACE_DESIGN.md` for route changes, CTFd and Path of Exile design references, admin semantics and verification. Schemas now guide beginners without changing identical-evidence fairness. Current user requests and this updated handoff supersede historical descriptions of a one-page interface, full schema list and start-only admin controls.
