# CSC101:Investigation — edition 3 developer / AI handoff

Updated 1 December 2026. Project: /home/rick/university-sql-mystery. Private document: contains implementation and story details. Later explicit organizer instructions take precedence. Old handoffs and v2 sources are archived under organizer/archive/ and are historical, not current specifications.

## Objective and accepted decisions

CSSC, University of Ruhuna, Wellamadama main campus, Matara, Sri Lanka is holding a two-hour physical CSC101 event with about 100 individual competitors. Solving time is 90 minutes. Students know basic SQL, joins, subqueries, basic Linux commands and shell scripting. No AI, collaboration, outside help or external references; supplied guide must cover every needed command. Participants use Windows/Ubuntu browsers; host may be Kali on WSL with local-network access and a future online deployment path. No event date decided.

Title is now exactly **CSC101:Investigation**. Keep the established UI: home/registration, full-width connected campus map, full-width case panel with left description/schema and right editor/results, separate styled live leaderboard, and unlisted admin page. Preserve the visual palette, artwork and page layout; game choice, terminal fields, subject filtering and timing data are functional additions rather than a redesign.

Gamage Malli is a real friendly white cat with brown spots who wanders campus and sometimes plays on the lecture stage. Human characters, logs, welfare arrangements and routes in the game are fictional. Use affectionate comedy and a safe ending. Real location names supplied by organizer: CS Auditorium inside the CS department, CS LAB, Art Wala / Ruhuna Wala (open-air theatre), Sandaluthalaya (elevated viewpoint/terrace), Main Library. Official map context: https://www.tec.ruh.ac.lk/assets/docs/student-handbook/handbook-2019.pdf . UI positions are illustrative, not surveyed geography. English is approved; accurate Sinhala expressions optional. No logo/photo provided.

## Why the game changed

Version 1: six mostly direct SQL tasks; almost all pilot students finished in about ten minutes.
Version 2: twelve SQL tasks with advanced clock/revision/alibi/division/recursive-route final act; organizer found later tasks too difficult.
Version 3: broader moderate scoring, two games and website terminal. The organizer expressly requested basic Linux/scripting coverage, more story parts/tasks, an always-open easy tryout with leaderboard and a timer starting on entry, and an admin-started competition. Highest score must win even without completion, so students can earn points through their strongest subjects. All tasks now open independently; map connections communicate narrative leads, not prerequisites.

The supplied DBMS syllabus `dbms-commands-and-theory-guide-v2.md` remains an input reference. Its mixed-dialect DDL/DCL/theory sections are not required game commands. `SQL_REFERENCE.md` is the maintained combined SQL/Linux/shell guide; `tools/build_guide.py` renders it to static/reference.html. Current tasks do not require recursion, window functions, universal relational division, formal calculus or schema changes.

## Two-game product contract

| | Tryout | Competition |
| --- | --- | --- |
| Name | Tryout: The Rehearsal | CSC101:Investigation |
| Cases | 12: 4 SQL, 4 Linux, 4 Shell | 36: 12 SQL, 12 Linux, 12 Shell |
| Max points | 675 | 3,900 |
| Entry | Guest display name or existing account | Student ID, real name, display name |
| Clock | Personal count-up, begins on explicit Start | Shared 90-minute countdown, admin starts |
| End | No limit; full completion freezes elapsed | Time expiry or admin Stop closes scoring |
| Hints | Free | 25 per hint, two per case |
| Worked solutions | After run/submit attempt, free | Never exposed by player API |
| Leaderboard | Separate, displays personal elapsed | Separate, live throughout |
| Reset | Player may restart own practice, clearing only own practice progress/score | Admin Restart resets clock only and retains scores/progress |

Rank by score descending, then earlier elapsed time at which that score was reached, then display name for stable ordering. Full finishers receive no preference over higher-scoring partial finishers. Each case scores once. Competition lanes offer 1,350 SQL, 1,200 Linux and 1,350 Shell points, reflecting slightly simpler command tasks. No requirement to solve the ending or every subject. Identical evidence for all players. Do not add randomized evidence or compulsory cross-subject gates without organizer agreement.

Student ID examples SC/2024/14250 and SC/CS/2025/14964; regex SC/(?:CS/)?20\d{2}/\d{5}. Real names/IDs private; display names public. Guest IDs are GUEST- plus random hex; browser HttpOnly session cookie identifies accounts. A guest can register a student ID and preserve their tryout run, start time, hints and solves. Identity remains self-declared, not university-verified. No account recovery/SSO/logout for participants; admin logout exists.

## Narrative and content

Tryout is a safe rehearsal: Malli is at registration; tasks teach selection, filtering, SUM, JOIN, pwd/cat/grep/wc, variables/redirection/for/if.

Competition has five parts: missing stage appearance, snack trail, empty blue bench as rain arrives, sensible carrier rescue, safe library reunion. SQL identifies people, bun purchases, terrace bookings and water/towel deliveries. Linux files record the same weather/sightings and witness notes. Shell tasks preserve/filter leads and check dispatch. Isuri Fernando moves Malli to the Main Library welfare desk out of the rain; the cat asks for an attendance certificate. Incident date 2026-08-14 is fictional and distinct from event date.

Cases are defined in app/game.py; private catalogue and solutions in organizer/. No direct dynamic flag submission: HMAC completion receipts are issued after validated work, bound to account + game + case. They do not prevent query sharing or prove independence.

## Files

- app/game.py: GAMES, TRYOUT_LEVELS, COMPETITION_LEVELS; per-case story, prompt, points, SQL/shell solution, techniques, evidence files, map positions, optional narrative leads; deterministic SQLite generator.
- app/terminal.py: bounded classroom-shell interpreter. No subprocess, host filesystem reading, eval or general OS shell execution.
- app/server.py: routes, account/guest sessions, two-mode state, query/terminal execution, grading, score, clocks, hints, explanations, admin and audits.
- static/index.html: same home/registration, added two-game cards and tryout entry.
- static/investigation.html: same full-width map and split workspace; conditional SQL schema or terminal-file panel, input box for read, reset workspace and tryout explanation controls.
- static/leaderboard.html: public standings for chosen mode, with elapsed/time-at-score column.
- static/admin.html: token login, mode selector for private user/score review, competition controls, adjustments and activity.
- static/app.js: page-aware frontend, `?game=tryout|competition`, timers, map lanes, editor/result mode, game-specific API calls.
- static/style.css: original design retained; appended styles only for necessary game/terminal controls.
- SQL_REFERENCE.md: complete participant guide. Regenerate static/reference.html with python3 tools/build_guide.py after edits.
- organizer/RUNBOOK.md, EDITION_3_DESIGN.md, CASE_CATALOGUE.md: current operations, design and task index.
- organizer/SOLUTIONS.json: full private content snapshot; SOLUTIONS.sql and SOLUTIONS.sh.txt are convenient subsets. Shell solutions are NOT host scripts.
- tests/: content, terminal, mode-flow, legacy migration and actual HTTP tests; fixtures select a temporary CSC_DATA_DIR before server import.
- README.md, REQUIREMENTS.md: startup/current requirements and historical decisions.
- server-config.json, start-lan.sh, configure-wsl-lan.ps1: retained local/WSL LAN configuration.

## Data model and preservation

State remains data/competition-v2.db to keep existing accounts and sessions. Legacy players, solves/hints/audit/settings rows remain untouched. Old solves do not score in the two new games. New tables:

```text
runs(player, game, started, completed, violations, penalty, adjustment,
     score_elapsed, terminal JSON, attempted JSON, PRIMARY KEY(player,game))
game_solves(player, game, level, at, elapsed, token, PRIMARY KEY(player,game,level))
game_hints(player, game, level, n, PRIMARY KEY(player,game,level))
game_audit(at, player, game, kind, detail)
```

Existing players schema retains id/name/display/session plus v2 penalty fields. A missing players.adjustment is added for legacy compatibility but new scores use runs.adjustment/penalty. Session values are SHA-256 hashes of random cookies. New competition settings are prefixed v3: (`start`, `clock_status`, `paused_remaining`), so a saved v2 event cannot accidentally start the new competition. Old start settings remain historical.

Separate evidence databases:

```text
data/evidence-tryout-v3.db
data/evidence-competition-v3.db
```

Both share simple schemas but contain different evidence:

```text
reports(report_id,day,location,category,description)
people(person_id,name,role)
sightings(sighting_id,person_id,location,seen_at,cat_description,confidence)
purchases(purchase_id,person_id,item,quantity,paid)
bookings(booking_id,person_id,location,starts_at,cancelled,purpose)
messages(message_id,person_id,subject,body)
deliveries(delivery_id,person_id,destination,item,quantity,status)
```

All incident evidence is fictional. build() is idempotent if a DB exists and creates through a .building temporary file plus atomic replacement. It is not a migration/rebuild after editing content: stop and archive before intentionally regenerating. Data/ is private and git-ignored. Use SQLite backup API for live backups or stop before copying WAL databases. No destructive whole-event reset UI; never delete real accounts without an explicit organizer decision.

## API

GET whitelist: /, /investigation, /leaderboard, /control-room, /reference, /style.css, /app.js. Query strings select frontend mode; server static route matches URL path only. All API calls are POST JSON. `game` defaults to competition and must be tryout/competition; case IDs are mode-specific, preventing a practice request from grading competition work.

- /api/catalog: public names/descriptions/counts/maximums, no solutions.
- /api/begin: tryout starts/continues current player's personal run or creates a guest, sets cookie if needed. Competition requires a registered student account and joins a run without starting the shared clock.
- /api/register: student account, or promotion of current practice guest; preserves associated practice data. Unique IDs/display names.
- /api/clock: selected mode's clock; practice requires current account for its personal time and otherwise returns ready.
- /api/leaderboard: public mode-specific display names/scores/solves/elapsed/rank, no real IDs/names.
- /api/state: authenticated own state. Competition guest access denied. Prompts/schemas/files stay hidden until the shared competition starts; practice requires pressing Start. Each SQL case gets required schema plus two other leads; terminal cases get a virtual file list.
- /api/query: level, code (sql accepted as legacy field), stdin. SQL read-only execution or persistent per-case terminal exploration. Marks attempted, even for ordinary syntax failures.
- /api/submit: same fields; validates once, records game-specific solve/elapsed/HMAC token. Competition timing checked before and again after execution.
- /api/hint: selected case's next hint. Practice free; competition costs 25 and updates score timing. Solved-case hints rejected.
- /api/explain: practice only, after attempt, returns explanation + worked solution. Competition rejected, including forged case/mode combinations.
- /api/reset-terminal: clears only this task's exploratory workspace; no score change.
- /api/restart-tryout: existing practice run + valid case ID + confirm="RESTART TRYOUT"; clears only that player's practice solves/hints/run state and starts new personal clock. Competition rejects this route.
- /api/start: retired; no direct token-based clock operation.
- /api/admin/login: admin token, separate random HttpOnly SameSite=Strict cookie, eight-hour in-memory session. Five failed logins per address/minute are throttled.
- /api/admin/state: auth required; selected game's private user stats plus last 100 audit rows across modes.
- /api/admin/action: start/pause/resume/stop/restart operate competition only. stop/restart require uppercase confirmation. adjust_score is mode-specific, nonzero integer ±10000, player + reason (3–300 chars); audited.
- /api/admin/logout: revoke admin session/cookie. Server restart invalidates all admin sessions.

Practice timers count up from explicit begin and stop on full completion. Competition clocks pause/resume without consuming paused time. Stop closes competition scoring; restart begins 90 minutes while keeping scores/progress and does not affect practice. No prerequisite gates prevent scoring in any subject once active. Public live boards never freeze.

## Classroom shell and grading contract

Virtual root /campus, immutable evidence, writable /campus/work. Each account/game/case has its own saved exploration cwd/env/scratch JSON. Run reuses it; Submit always replays the full script from fresh evidence and ignores exploration. Input panel supplies stdin lines for read. Terminal errors and unsupported commands do not count as attacks or cost points.

Supported commands: pwd, ls, cd, cat, head, tail, grep, find, sort, uniq, wc, echo, printf, read, mkdir, touch, cp, mv, rm, test/[ ], help, clear. Supported syntax: assignment, double/single quotes, pipe, < > >>, for, if/else, while, $(command), $((integer arithmetic)), comments. Exact flags and differences from Bash/GNU are in the participant guide. In particular, no arbitrary processes, host files, network, shell functions, arrays, backticks, here-docs, advanced regex, && or ||. grep uses literal matching/optional simple anchors; ls -l is a short d/f format; sort -n expects one numeric value per line. This is a teaching interpreter, not a production container sandbox or full Bash terminal.

Bounds: 12k code chars, 4k input, 1,200 interpreted steps, 100 loop items, 20k output/individual scratch files, bounded workspace entries/variables and substitution nesting. Arithmetic uses a whitelisted AST evaluator, never Python eval. Variable/substitution outputs stay data, not new shell syntax. Paths normalize under /campus; no symlink or host file access exists.

Terminal grading compares reference output/status and declared scratch files/cwd, requires specified command/construct observations and evidence reads. read tasks are also tested with alternative input values. This checks practical use but cannot prove independent authorship or reject every cleverly hard-coded equivalent. SQL compares returned rows/column order/order to reference plus required table reads, not exact SQL text; likewise irrelevant reads plus constants may bypass that heuristic. Review suspicious leading submissions rather than claiming perfect anti-cheat.

## SQL/security boundaries

SQL uses mode-specific URI mode=ro and authorizer: SELECT/reads/functions allowed, writes/DDL/ATTACH/PRAGMA and file/extension functions denied. One statement, 12k query chars, progress timeout ~1.5s every 1,000 VM steps, 500 returned rows, SQLite length bound 200k. App state queries are parameterized. HTTP bodies <=20k; basic Origin check, SameSite cookies, frontend textContent rendering. Competition forbidden SQL: two zero-point warnings, then 10-point deductions, with manual review; syntax errors/terminal errors do not trigger penalties. Broader website attack detection remains unimplemented.

Private APIs require authenticated admin cookies, not just knowledge of /control-room or a token in an arbitrary action body. Public leaderboard never serializes private participant names/IDs/sessions. Runtime state, source and organizer files are not served through generic file routes. Login throttle is narrow; no comprehensive general rate limit, identity verification, account recovery, production web server or strong per-client process isolation. Global API lock serializes work; 100-user capacity is not verified. Before untrusted online use, add production serving, HTTPS, supervision, throttling, resource/load tests. Controlled-LAN prototype remains the intended initial environment.

## Run, configuration and verification

Python 3.11+ stdlib; no installation required on client machines. Start with ./start-lan.sh or python3 app/server.py (Windows py app/server.py). server-config.json retains 0.0.0.0:8000. CSC_HOST/PORT override. CSC_DATA_DIR chooses private data location; stable CSC_SECRET/CSC_ADMIN_TOKEN recommended; CSC_HTTPS=1 only for actual HTTPS. Windows WSL NAT forwarding/firewall script remains; rerun after WSL IP changes. See README for exact Windows Administrator command. No deployment or Git push requested/performed by this edition change.

Checks: python3 -m unittest discover -s tests -v; python3 -m py_compile app/server.py app/game.py app/terminal.py; node --check static/app.js; python3 tools/build_guide.py. Test fixtures set a temporary CSC_DATA_DIR and clone clean per-flow state, preserving actual registrations. All 48 reference tasks were exercised. The real localhost HTTP test successfully completed both games outside the socket-restricted sandbox. Tests cover mode isolation, guest promotion, practice clock/solutions/free hints, competition controls/deadline, score-only winning, scoped schemas, shell semantics/limits/escapes and legacy preservation. This is not cross-platform browser certification, 100-user load testing or a current difficulty pilot.

Next priorities: pilot the 36-task optional scoring pool, identify classroom-shell syntax gaps, test real browser flows and lab networking, measure concurrency and harden production deployment. Preserve settled UI, identical evidence, independent subject scoring, live leaderboards, separate clocks and partial-finisher eligibility. Ask for branding/date only when needed; do not reopen settled product choices unnecessarily.

Current revision verification: **48 tests passed**, including real localhost HTTP flows with isolated fixtures. Firefox smoke tests passed for the fitted map/no scrollbars, case dialogs, terminal Enter/history/Tab/cd and submission, nano Write Out/run/submit, congratulations popup, live phase switching, draft preservation and registration. Screenshots of the map and editor were inspected. Python/JavaScript syntax checks passed. A fresh student pilot and 100-client campus load test remain outstanding.

## Latest UX and event visibility (supersedes parallel game availability)

The user now requires a single public phase. `visible_game(c)` reads v3:public_game; without an explicit flag it selects competition if a v3 start was saved, otherwise tryout. Start/Restart publish competition. Pausing, stopping or expiring retain competition/results visibility. Private admin `show_tryout` with confirm=SHOW TRYOUT stops scoring and republishes rehearsal without deleting records. A later Start launches competition again.

Public `/api/lobby` returns only the current event, current account display/registered status and its clock. `/api/catalog` now returns the current event only. Public game-specific endpoints reject inactive requests with 409, code game_changed and active_game, even from an old tab or manually edited ?game URL. Admin review of both games remains authenticated and independent. Frontend polls every five seconds, preserves drafts, closes obsolete dialogs and adopts the current phase automatically. Player UI has no game-switch buttons, always-open/admin-started copy or inactive registration/game panels.

The case map uses `static/campus-map.png`, a local rendering of page 2 of the University of Ruhuna's official location plan: https://www.dceu.ruh.ac.lk/assets/convocation/2025Dec/Location-map-1.pdf . Provenance in static/CAMPUS_MAP_SOURCE.md. A fitted, zoomable/pannable map world replaces the three-column layout; case pins are fictional evidence waypoints, not surveyed sightings. Main view uses full viewport height and no map/page scrollbar. Case selection opens native case-dialog; Back restores map position. Subject filtering and accessible numbered markers remain.

Linux tasks now have a single-line terminal prompt, immediate Enter execution, transcript, history, Tab completion, read input and cwd changes. `Submit last command` prepends the original cwd to replay only the successful command, excluding exploratory output. Shell cases use the existing code textarea inside a nano-style editor (not a real host nano process): line numbers, Ctrl+O Write Out, Ctrl+T Run, Ctrl+X Exit, cut/paste/search, modified state and saved draft. `/api/save-script` accepts shell cases only, bounded code and a simple basename, writes to the player's per-case virtual /campus/work/, and preserves editor filename/text through subsequent runs. State returns only that player's cwd/script file/saved script.

Completion responses include new_solve and points_awarded; only a newly scored solve opens success-dialog with paw/confetti animation and map/review buttons. Reduced-motion preference disables animation. Native dialogs provide focus/escape handling. Home artwork label is CSC101 CASE FILE / MALLI-001.

Optional tools/browser_smoke.py uses Selenium plus installed Firefox with temporary fixture data; no browser-test dependency is needed by production. Real browser checks passed for prompt/history/completion/cwd, grading, celebration, nano file save/run/submit, live phase switch, draft preservation, registration and 36-pin map. Previously recorded browser timeout limits describe older revisions, not this verified flow. Source syntax/unit/HTTP checks are still required after further changes; 100-client LAN load and actual duration calibration remain unverified.
