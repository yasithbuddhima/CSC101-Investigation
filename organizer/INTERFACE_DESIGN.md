# Interface redesign — 27 November 2026

## Routes
- `/`: story introduction, event overview, rules and participant registration. Existing session offers Continue investigation.
- `/investigation`: connected campus case map, current story, task, focused schemas, SQL editor, results and hints.
- `/leaderboard`: public live top three, full ranked table, search and completion bars. No student IDs or real names.
- `/reference`: existing participant SQL guide.
- `/control-room`: unlisted organizer login and operations. Public pages contain no link here. The URL itself is not a security boundary; server-side admin authentication protects private APIs.

## Visual references
- [CTFd challenge requirements](https://docs.ctfd.io/docs/challenges/requirements/): prerequisite-based challenge trees and progression through connected cases.
- [CTFd scoring overview](https://docs.ctfd.io/docs/scoring/overview/): dedicated competition scoreboard. Our event keeps its own agreed score and tiebreak rules and does not freeze standings.
- [Path of Exile passive skill tree](https://www.pathofexile.com/passive-skill-tree): connected-node progression and state emphasis, adapted to a much smaller illustrated campus case map.

These informed original code-native artwork and interaction patterns; no third-party visual assets were copied. The CSSC palette is forest green, pale green and warm gold. Home has a white/brown-spotted cat illustration, map has a fictional coast/contour/building backdrop, and cases sit on connecting trails rather than in a block grid. Map locations are schematic story positions, not a geographic survey.

## Focused schemas
Each level carries a `schemas` array: required tables plus two extra leads (and protocols for the advanced act). Locked levels have no schemas. The frontend displays columns/type only for the selected case. The database remains fully queryable for discovery; this is navigation help, not a table-access restriction. No full schema blob is included in player state.

## Control room
Sign in using server's printed admin token. A separate random HttpOnly SameSite=Strict cookie gives an eight-hour admin session, held server-side and invalidated on server restart. Five failed token logins per address per minute are throttled. HTTPS deployment must set CSC_HTTPS=1. Keep token private and use HTTPS for untrusted networks.

Authenticated operations:
- View all participants' IDs, real/display names, solves, hints, warnings, penalties, adjustments and final scores.
- Start an event that has not started.
- Pause (save remaining time, block queries/hints/submissions) and resume.
- Stop submissions; explicit typed STOP required.
- Restart a new 90-minute clock; typed RESTART required. Accounts/scores/progress/hints remain intact. This does not create a fresh competition or delete data.
- Adjust a participant's score by signed integer with a required reason. It is a separate additive adjustment, and every change is audited.
- Review latest 100 query/submission/blocked-operation/organizer events and sign out.

`/api/start` has been retired. Use `/api/admin/login`, `/api/admin/state`, `/api/admin/action`, `/api/admin/logout`. POST `admin/action` takes action start/pause/resume/stop/restart/adjust_score. Stop/restart need confirm equal to uppercase action. Score adjustments need player, delta and reason. A token passed directly to an action is not sufficient; login cookie is required.

The private DB gets an additive `players.adjustment INTEGER DEFAULT 0` migration. Clock states are persisted in settings (`start`, `clock_status`, `paused_remaining`). Existing databases and legacy saved start times are supported. No accounts, scores or historical solves are cleared automatically.

## Verification
31 tests passed, including socket-free request handler checks for all new auth boundaries, scoped schemas, clock transitions, privacy, adjustments, logout and public page separation. One network HTTP test was skipped because this environment cannot open a listening socket. Python compilation and JavaScript syntax passed. Firefox headless crashed before a local screenshot, so browser appearance/interaction and actual LAN behavior still need verification on the event machine. No successful 100-client test has been recorded.

## Investigation workspace layout
The map spans the investigation page width above a full-width case panel. The case panel has description, objective and focused schema on the left; SQL editor, action buttons, hints and results on the right. Below 800px these columns stack. Map background and trail SVGs stretch together to keep waypoint connections aligned in the wide map viewport.
