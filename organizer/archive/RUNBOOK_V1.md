# Organizer runbook — private

## Event schedule
- 0–15 minutes: introduce CSSC and the fictional disappearance; open the field guide; explain SQL editor and rules.
- 15–25: registration and an unrelated SQL demonstration. Verify every competitor can connect.
- 25–115: start shared 90-minute clock. All clues are in the database; offer only the built-in paid hints.
- 115–120: read the final leaderboard, verify leading competitors' audit logs, reveal Gamage Malli's advanced napping adventure.

## Rules
Individual participation. No AI, collaboration, external references or shared queries. Supplied field guide is allowed. Ranking: highest score, then earlier completion of all six levels. Participants tied without full completion remain tied; agree a prize tie policy before the event. Levels award 100, 150, 150, 200, 200, 300 points (1,100 total). Each of two hints per level costs 25. Wrong answers cost nothing. Forbidden SQLite operations are blocked immediately; two warnings, then 10 points per further blocked operation. Unsupported read-only operations may also trigger this detector: review penalties before awarding prizes. General website-attack detection and automatic penalties are not implemented; do not infer intent from ordinary HTTP errors.

## Account and integrity limits
Student IDs are self-declared, not authenticated against university records. Check attendance/registration at the door to prevent impersonation and duplicate accounts. An existing ID cannot be claimed again. Lost cookies require organizer intervention (no self-service recovery in this version). Real names and IDs are stored privately; only display names appear on the leaderboard. Agree retention and remove registration data after the event.

Completion receipts are HMAC tokens bound to account and level, issued after valid SQL. They are stored server-side and are not a separate submission requirement. They prevent token reuse across accounts; they do not stop query sharing. Queries must read the required tables and return expected rows, but clever hard-coded SQL combined with irrelevant reads could bypass this heuristic. Review suspicious leading submissions; automatic SQL checking cannot prove authorship.

## Before use
This is a playable prototype, not yet event-ready. Run a pilot with 5–10 comparable students; measure completion times and adjust difficulty. Current evidence includes deliberate noise but is relatively small; no pilot has established a 90-minute solve time. Test 100 concurrent clients on the actual campus network. Server serializes application operations to protect scoring; long queries block others briefly. No comprehensive HTTP rate limiter exists yet. Keep it on a controlled network until load tests and production hardening are complete.

Use a fresh database after rehearsal. Test Windows and Ubuntu browsers. Verify restart persistence and clock behavior. Keep the server machine awake and plugged in. Back up state. Do not distribute this folder to players: they need only the browser URL and reference page.

## Review and corrections
Use SQLite locally on competition.db while the server is stopped or with an appropriate database management tool. Audit columns are at (Unix timestamp), player (student ID), kind, detail (SQL). Review blocked actions against the student's intent. To reverse an unjust penalty, use a parameterized administrative script or SQLite update for that exact player's penalty field; record the correction separately. This prototype has a start panel but no full administrative review/recovery UI.

## Story and solutions
All students are fictional. Gamage Malli is safe: he followed Nimali Perera's fish buns to Sandaluthalaya and fell asleep under the blue bench. Six solution queries are in SOLUTIONS.sql. Branch map: brief → witness → route; brief → snacks → helper; route + helper → final. All evidence is visible from the start to support SQL exploration; level prompts and scoring unlock progressively.

Location names supplied by organizer: CS Auditorium (within CS department), CS LAB, Ruhuna Wala / Art Wala (open-air theatre), Sandaluthalaya (elevated terrace). Official map reference: https://www.tec.ruh.ac.lk/assets/docs/student-handbook/handbook-2019.pdf . The UI uses a story map, not a surveyed geographic map.
