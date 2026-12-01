# CSC101 Second Edition — organizer runbook (private)

Read EDITION_2_DESIGN.md for story spoilers, level structure and calibration notes. The six-level pilot was completed in about ten minutes; edition 2 has twelve levels, with a harder second act. Another pilot is required to measure duration.

## Before the event
- Start `python3 app/server.py` (Windows: `py app/server.py`). See README for LAN configuration. Python 3.11+ intended; current verification used 3.14.
- Confirm it creates/uses `data/mystery-v2.db` and `data/competition-v2.db`. The pilot's `mystery.db` and `competition.db` are preserved and ignored by edition 2. Do not copy old solve records into the new competition.
- Test with an empty second-edition competition database. Archive rehearsal state with the process stopped before resetting; do not remove registrations without organizer agreement. Keep matching source and mystery data together.
- Verify Windows and Ubuntu browsers can register and access `/reference`. This reference includes all required techniques and scope restrictions. Do not distribute source or organizer files.
- Configure persistent random CSC_SECRET and CSC_ADMIN_TOKEN values. The admin token is printed on startup. Keep it private.
- Prepare attendance checks and a recovery procedure: registration is self-declared, and the prototype has no recovery UI. A student ID is not proof of identity.
- Verify LAN reachability, firewall port 8000, machine sleep settings, backups, a 100-client load test and a student difficulty pilot. Public internet deployment still needs production hardening.

## Suggested two-hour session
- 0–15 minutes: story, interface, rules and SQLite reference. Demonstrate an unrelated CTE/route example; players should not first encounter reference navigation while under time pressure.
- 15–25: registration and connectivity checks.
- 25–115: sign in at `/control-room` using the organizer token and start the shared 90-minute clock. Give only built-in hints during solving.
- 115–120: review leading submissions and penalties, announce results, reveal the happy reunion.

## Rules and scoring
Individual work. No AI, outside references or collaboration. Supplied SQLite field guide allowed. Highest score wins; earlier completion of all twelve levels breaks ties. Live leaderboard throughout. Decide unresolved ties among non-finishers before prizes.

Maximum score 3,150. Two hints per level at 25 points each. Wrong answers/syntax errors cost zero. Forbidden authorizer operations are blocked immediately; first two warnings cost zero, subsequent blocked attempts deduct 10 points. This detects blocked operations, not malicious intent: unsupported PRAGMA can trigger warnings. Review disputed penalties. Broader website-attack detection is not implemented.

Query result checking cannot establish authorship. Account-bound receipt tokens stop token reuse across accounts, not copying queries. Logs retain exploratory and submitted SQL. Review leading competitors' reasoning if suspicious. SQL that merely reads required tables while returning hard-coded answers may defeat the current heuristic.

## Operations and privacy
Competition state includes real names, student IDs, hashed sessions, hints, solves, penalties and SQL logs. Display names alone appear on the leaderboard. Agree retention and back up consistently; SQLite WAL may have live companion files. Stop process before simple file-copy resets/backups. Reset is manual, not a UI button. Control room supports start, pause/resume, stop/restart, user/score review, audited score adjustment and recent activity. Account recovery and exports are still not implemented.

To reverse an unjust penalty, use the control room score-adjustment form to add the corresponding points, with a written reason. The original penalty remains visible and the compensation is audited. Never expose the competition DB for players to query.

## Readiness limits
Standard-library development HTTP server, global API lock, no comprehensive request throttling or worker isolation. Browser flow and 100-player performance have not been verified in this environment. Database/query tests, socket-free request-handler tests and syntax checks pass; network HTTP test skips where listening sockets are prohibited. Keep it on a controlled network until deployment/load work is complete.


## Current control-room procedure
Open `/control-room` directly (no public navigation link). Authenticate with the token printed in the terminal. Never share that token or participant records with competitors. Start begins a waiting event; Pause freezes remaining time and closes queries/hints/submissions; Resume continues it. Stop and Restart require typed confirmation; both preserve accounts, hints and scores. Restart starts 90 minutes even if an event was already running. It is not a score reset. Use user search and score adjustments with reasons for disputed deductions. Recent activity shows the last 100 entries. Sign out when done; server restart also invalidates admin sessions.
