# CSC101: The Gamage Malli Files — developer and AI handoff

Updated: 18 November 2026. Project directory: `/home/rick/university-sql-mystery`.

**Read this first:** this is a locally saved prototype, not a verified event-ready or publicly deployed application. This document records the agreed product direction, current implementation and outstanding work. It contains story spoilers and security details; do not distribute it to competitors. Source code is authoritative for implemented behavior. Later explicit organizer instructions supersede this document.

## 1. Purpose and event context

Build an original SQL detective game inspired by CS50 Fiftyville for the Computer Science Students Community (CSSC), University of Ruhuna, Wellamadama main campus, Matara, Sri Lanka. The event name must retain **CSC101**. Current working title is **CSC101: The Gamage Malli Files**; branding can change later.

Approximately 100 participants compete individually on university computers running Ubuntu or Windows. The physical session lasts two hours, with approximately 90 minutes of solving. The organizer introduces and runs it. No event date has been chosen. Participants know basic SQL, joins and subqueries. Difficulty should rise gradually. No AI, collaboration, outside assistance or external references are permitted. Supply a complete reference with unrelated examples covering every SQL feature needed to solve the game.

The website must provide the investigation interface, query execution and submissions. SQLite is preferred. Hosting must work on the campus local network and eventually online. Either Windows or Ubuntu can host; the organizer can install software. Players should need only a browser. All files must remain together in this project folder. No online publication has occurred.

## 2. Campus context and story

Gamage Malli is a real, beloved campus cat: white with brown spots, friendly, wandering everywhere. Sometimes he enters lecture rooms, goes onto the stage and plays by himself. The organizer explicitly chose a funny mystery about **him going missing**, replacing an earlier missing-bell idea. Keep the tone affectionate and the ending happy. Human characters in the game are fictional.

Locations supplied by the organizer:

| Name | Meaning |
| --- | --- |
| CS Auditorium | Main auditorium within the Department of Computer Science; do not confuse it with another campus auditorium |
| CS LAB | Computer Science laboratory |
| Art Wala / Ruhuna Wala | Campus open-air theatre |
| Sandaluthalaya | Famous elevated viewpoint and open-air terrace at the highest point of the Wellamadama campus |

Earlier conversation used spelling variants Sadaluthalaya and Sandaluthalaya. Current game uses **Sandaluthalaya**; confirm preferred spelling when polishing content.

An official map was found at https://www.tec.ruh.ac.lk/assets/docs/student-handbook/handbook-2019.pdf . It identifies the CS department, main library, students' canteen and other landmarks. Local nickname definitions above come from the organizer. Do not invent geographic precision from the map. Current UI is a story dependency map, not a geographic campus map.

Current fictional incident date is **2026-08-14**, chosen for the prototype; it is not the event date. Opening: Gamage Malli misses his usual lecture-stage appearance. Witness records and snack purchases reveal that he followed Nimali Perera's fish buns to Sandaluthalaya and fell asleep under a blue bench. Final explanation jokes that his next lecture is advanced napping. All investigative evidence resides in the mystery database.

English is approved; occasional accurate Sinhala expressions are acceptable. Current interface is predominantly English. Playful detective styling is approved and may be revised. No CSSC logo or cat photo has been supplied.

## 3. Agreed competition rules

- Identical mystery, database, tasks and accepted evidence for everyone. Do not introduce randomized evidence variants without new agreement.
- Student registers with student ID, real name and chosen display name. Example IDs: `SC/2024/14250`, `SC/CS/2025/14964`.
- Real names and IDs are private organizer data; display names appear publicly.
- Solving unlocks later levels. Two parallel investigation branches merge before the final level.
- A story map progressively marks available and completed investigations.
- Submit SQL, not only a typed answer. Accept equivalent SQL when it returns the required evidence.
- Highest points wins; earlier completion of all levels breaks a points tie. Finishing first does not override a higher score.
- Leaderboard stays live for the entire event. The organizer explicitly rejected freezing it.
- Hints cost points. Current implementation uses two hints per level, each costing 25 points.
- Wrong answers and ordinary syntax mistakes should not cost points.
- Requested abuse policy: two warnings, then 10-point deductions for subsequent confirmed violations, with organizer review possible. The detector must distinguish attacks from learning mistakes. Current implementation falls short of comprehensive attack detection; see security section.
- Organizer asked about CTF-style dynamic flags. Current implementation issues account-specific completion receipts after valid SQL. These do not change the shared mystery and do not establish independent work.

## 4. Current level design

| ID | Title | Unlocks after | Points | Evidence / skills |
| --- | --- | --- | --- | --- |
| brief | The empty stage | Start | 100 | Filter reports by date, location and category; return report ID and witness code |
| witness | Follow the pawprints | brief | 150 | Join report to witness statement; return destination and clue code |
| snacks | The snack trail | brief | 150 | Join people and purchases; GROUP BY, SUM and HAVING; identify qualifying fish-bun buyers |
| route | Theatre detective | witness | 200 | Follow witness destination and matching cat sightings; ordered evidence, joins/subqueries |
| helper | An innocent accomplice | snacks | 200 | Intersect qualifying snack buyers with terrace bookings using joins and subqueries |
| final | Gamage Malli, found! | route AND helper | 300 | Connect the helper's booking to a message containing location and explanation |

Maximum score: **1,100** before deductions. Dependencies:

```text
                 witness → route
brief →                              final
                 snacks  → helper
```

Both final prerequisites are required. Exact prompts, expected SQL, required tables and hints are in `app/game.py`; human-readable solutions are in `organizer/SOLUTIONS.sql`.

Key intended answers: report `47`, witness `W-204`, destination `Ruhuna Wala`, clue `PAW-17`; snack buyers `P-001` Nimali Perera (3) and `P-002` Kasun Silva (4); final matching sighting at `16:10` points to Sandaluthalaya; helper booking `B-729`; final message `M-PAWS`.

These levels have not been calibrated with students. Small datasets and direct prompts may make the current game much shorter than 90 minutes. Do not claim the target duration is verified.

## 5. Files and architecture

Python standard library backend, SQLite persistence, plain HTML/CSS/JavaScript frontend. No third-party dependencies or build step. README recommends Python 3.11+; work so far used Python 3.14.7, so older supported versions still need verification.

| Path | Responsibility |
| --- | --- |
| `README.md` | Local startup, LAN setup, online preparation and test commands |
| `REQUIREMENTS.md` | Chronological decisions; later entries supersede earlier proposals |
| `DEVELOPER_HANDOFF.md` | This consolidated handoff |
| `app/game.py` | Level definitions and deterministic fictional database generator |
| `app/server.py` | HTTP routes, registration/session handling, SQL execution, scoring and timer |
| `static/index.html` | Registration, game workspace, leaderboard and start controls |
| `static/style.css` | Responsive cream/green/ochre detective theme |
| `static/app.js` | API calls, results rendering, map, hints and periodic refresh |
| `static/reference.html` | Participant SQL field guide with unrelated examples |
| `data/mystery.db` | Generated fictional evidence; shared by everyone |
| `data/competition.db` | Private accounts, sessions, progress, hints, penalties, audit and timer |
| `organizer/RUNBOOK.md` | Event procedure, rules, caveats and manual review instructions |
| `organizer/SOLUTIONS.sql` | Private solution queries |
| `tests/test_game.py` | Database, expected answers, query restriction and limit tests |
| `tests/test_http.py` | HTTP registration-to-completion integration test; skipped when sockets are unavailable |

Do not expose project root as a static directory. Players must not receive source, organizer materials, solutions or competition data. Only explicit asset routes are public.

### Mystery schema

```text
reports(report_id, day, location, category, description, witness_code)
statements(witness_code, destination, clue_code, statement)
people(student_code, name)
purchases(purchase_id, student_code, day, item, quantity)
sightings(sighting_id, day, location, description, seen_at, next_location)
bookings(booking_code, student_code, day, location, starts_at)
messages(message_code, booking_code, hiding_spot, explanation)
```

Dates are ISO text; times are zero-padded 24-hour `HH:MM`. Noise data is generated with random seed 101. Generator skips creation if `mystery.db` exists; editing the generator does not migrate an existing database. Back up and regenerate deliberately when changing evidence.

### Competition schema

```text
players(id PRIMARY KEY, name, display UNIQUE, session, violations DEFAULT 0, penalty DEFAULT 0)
solves(player, level, at, token, PRIMARY KEY(player, level))
hints(player, level, n, PRIMARY KEY(player, level))
audit(at, player, kind, detail)
settings(key PRIMARY KEY, value)
```

`session` stores a SHA-256 hash of a random browser cookie; `at` stores Unix timestamps. SQLite WAL mode is enabled. Schema creation occurs when server module is imported. There is no migration framework. Backups of a running WAL database must use SQLite backup facilities or handle WAL consistently.

## 6. HTTP API and frontend behavior

All API requests use POST with JSON. Errors generally return `{error: message}`. GET routes: `/`, `/style.css`, `/app.js`, `/reference`. No generic static-file or database download route exists.

| Route | Request | Behavior |
| --- | --- | --- |
| `/api/register` | `id`, `name`, `display` | Creates account and sets `csc_session` HttpOnly, SameSite=Strict cookie |
| `/api/start` | `admin` | Starts shared clock once, using `INSERT OR IGNORE`; requires admin token |
| `/api/state` | empty object | Current player's level state and tokens, purchased hints, live leaderboard, timer and penalties |
| `/api/query` | `level`, `sql` | Runs exploratory SQL for an unlocked level while event is active |
| `/api/submit` | `level`, `sql` | Runs SQL, checks returned evidence and records first solve |
| `/api/hint` | `level` | Reveals next hint and deducts 25 points through computed scoring |

ID validation: `SC/(?:CS/)?20\d{2}/\d{5}`, normalized uppercase. Real name length 2–80, display name 2–40. No password, university identity verification, logout or account-recovery route exists. Duplicate student IDs and display names are rejected. A stolen or prematurely claimed student ID is an operational risk.

State exposes prompts only for unlocked levels, but all mystery tables are queryable from the first unlocked level. Level locking governs prompts and scoring, not evidence secrecy. Frontend polls every 10 seconds; displayed clock refreshes on polling rather than every second. Story map is currently a grid of cards, not a drawn node-and-edge diagram. Changing levels does not maintain separate query drafts. Tokens are included in API state but not presented as a separate flag workflow in the UI.

Score is calculated from solved-level points minus 25 times hints purchased minus stored penalties. A unique solve key prevents duplicate level awards. Leaderboard sorts by descending score, then final completion timestamp for fully completed players, then display name. Non-finishers with the same score have no competitive time tiebreaker; organizer must decide prize policy. Negative scores are possible. The hint API does not currently prevent buying hints after solving a level even though the UI disables that action.

## 7. SQL checking, dynamic receipts and security boundaries

User SQL is intentionally executed as the game mechanic. Do not treat every SQL input as SQL injection. Application account/scoring queries use parameterized SQL. Investigation queries run on a separate read-only connection to the fictional database.

Current protections:

- SQLite URI `mode=ro` for mystery queries.
- SQLite authorizer permits reads, SELECT, recursive queries and most SQL functions; blocks other operations and explicitly blocks `load_extension`, `readfile`, `writefile`.
- One statement per execute call; 12,000-character input maximum.
- Progress handler checks approximately 1.5-second query deadline every 1,000 SQLite VM steps.
- 200,000-byte SQLite length limit and at most 500 returned rows.
- HTTP body limit of 16,000 bytes.
- Basic same-origin check when Origin header is present.
- Frontend renders evidence and player text using textContent rather than injecting HTML.
- Scores and expected results stay server-side.

Submission validation compares returned rows against the reference solution's rows, including column order and row order; column labels are not compared. It also requires authorizer-observed reads from specified tables. It does **not** prove those tables meaningfully contributed to the returned answer. A constructed query with irrelevant table reads and hard-coded output can bypass that heuristic. Equivalent unordered results can fail if row order differs; explicit ordering and precise prompts need review.

Accepted submission creates `CSC101{...}` using a truncated HMAC-SHA256 of student ID and level ID with server secret. Receipt is stored on the solve. It is not user-submitted, not an additional challenge, and not an anti-collusion guarantee. Preserve a stable secret in deployment. Existing stored receipts persist through restarts; a new automatically generated secret changes receipts for future solves.

Denied SQLite authorizer actions increment `violations`; first two cost zero, later ones cost 10 points each. These are **blocked-operation warnings**, not reliable proof of malicious intent. Unsupported PRAGMA or innocent exploratory operations may trigger them. Syntax errors do not trigger penalties. Broader website attack detection requested by organizer is not implemented. Penalty reversal is manual; no review UI exists.

Known engineering limits:

- Development HTTP server; no production deployment, reverse-proxy config, TLS setup, comprehensive rate limiting or abuse monitoring.
- A global application lock serializes API work, including queries and leaderboard generation. 100-user throughput is unverified; slow queries can delay others.
- No socket request timeout, comprehensive SQLite memory sandbox, worker process isolation or robust denial-of-service protection. VM timeout does not bound every allocation or operation.
- Leaderboard generation makes per-player queries and runs on most authenticated requests.
- Sessions are browser-session cookies with no server expiry/revocation workflow. Student identity is self-declared. Admin token is printed on startup.
- HTTPS cookie flag is optional configuration; do not enable it for plain HTTP LAN use, where browsers would not send it.
- No polished administrative management, pause/end/reset, account recovery, penalty review or exports.
- Request validation and unexpected error handling are minimal; improve without exposing exception details to players.
- Event activity is checked before executing a query, not rechecked immediately before awarding a solve; review deadline-boundary behavior.

These limits should guide next work. Do not represent this prototype as hardened merely because write-blocking tests pass.

## 8. Run and configure

From project root on Ubuntu:

```sh
python3 app/server.py
# LAN binding:
CSC_HOST=0.0.0.0 python3 app/server.py
```

Windows PowerShell:

```powershell
$env:CSC_HOST = '0.0.0.0'
py app/server.py
```

Default local URL: `http://127.0.0.1:8000`. LAN players visit `http://SERVER_LAN_IP:8000`; allow inbound TCP 8000 and verify campus network reachability. Server generates databases if absent, prints admin token, and serves the game. Enter that token in Organizer controls to start the shared 5,400-second clock. Starting again does not reset it.

| Environment variable | Purpose |
| --- | --- |
| `CSC_HOST` | Bind address; default `127.0.0.1` |
| `PORT` | HTTP port; default 8000 |
| `CSC_ADMIN_TOKEN` | Stable administrator secret; random process token if omitted |
| `CSC_SECRET` | Stable HMAC secret; random process secret if omitted |
| `CSC_HTTPS` | Set `1` only behind actual HTTPS to mark session cookie Secure |

Do not put real deployment secrets into documentation or source control. For online use, add a production serving strategy, HTTPS reverse proxy, service supervision and throttling, then test. Current implementation has not been published online.

For a fresh event, stop the process, archive competition state consistently (including WAL/SHM if present), and deliberately remove/reset state before restart. Do not delete real registrations without organizer agreement. Mystery evidence and competition state are separate. Importing the server in tests creates/opens real project databases, so improve test isolation before expanding tests.

## 9. Verification state

Last recorded run: seven game/database tests passed; HTTP integration test skipped because the execution environment prohibited opening a listening socket. Python modules compiled successfully. No browser visual verification, successful full HTTP test, Windows run, older-Python compatibility run, student pilot or 100-player load test has been recorded.

Run:

```sh
python3 -m unittest discover -s tests -v
python3 -m py_compile app/game.py app/server.py
```

The HTTP test uses a temporary copy of the current competition DB. It assumes a fresh registration and top leaderboard score, so an existing real event state can invalidate its assumptions; make it create an independent clean fixture before relying on it. A skipped HTTP test is not a passed end-to-end test.

## 10. Recommended next steps and acceptance targets

1. Run locally where sockets are allowed. Complete registration, organizer start, both branches, hints and final solve in real browsers. Verify refresh/restart persistence, escaped display names, locked-level rejection, duplicate award prevention and deadline behavior.
2. Isolate test fixtures and expand integration checks for sessions, concurrent submissions, hints, penalty accounting, duplicate identities, wrong SQL and cross-origin requests.
3. Pilot the mystery with 5–10 students of the intended skill level. Measure duration, improve clue quality, add meaningful reasoning and realistic noise until 90-minute pacing is credible. Preserve identical evidence for all players.
4. Improve map presentation and cat personality; add approved logo/photo when supplied. Make accessibility, keyboard use, mobile fallback and SQL result readability deliberate.
5. Add organizer tools for attendance/account recovery, audit review, reversible penalties and safe event reset/export. Prevent hint charges after solving at the API level.
6. Strengthen query isolation, resource bounds and request throttling; replace the single-lock bottleneck as justified by measurements. Distinguish unsupported SQL from confirmed abuse before automatic deductions.
7. Test 100 concurrent clients on actual campus network and hardware; choose production hosting and backup procedure. Verify both Ubuntu and Windows participant browsers.
8. Finish the reference and print-friendly participant/rules materials. Ensure examples teach every required command without revealing answers. Reconcile stale historical proposals in REQUIREMENTS.md if maintaining it as a current spec.
9. Confirm branding, location spelling, final story, prize tie policy and event date with organizer when needed. Do not reopen settled choices such as live leaderboard, individual play or identical evidence without a concrete reason.

Definition of event-ready: reliable end-to-end operation, fair calibrated content, tested concurrency, recoverable organizer operations, protected private state and a rehearsed runbook. The present prototype is a foundation toward that target.
