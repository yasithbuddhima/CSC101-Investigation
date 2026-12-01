# CSC101 SQL Mystery — requirements

## Confirmed
- Organizer: Computer Science Students Community (CSSC), University of Ruhuna, Wellamadama main campus, Matara, Sri Lanka.
- Funny campus story featuring friendly campus cat Gamage Malli.
- Locations requested: CS Auditorium, CS LAB, Art Wala, Sadaluthalaya.
- English is acceptable; light Sinhala mixing if accurate.
- Approximately 100 individual competitors; basic SQL, joins and subqueries knowledge.
- Two-hour physical session; approximately 90 minutes solving.
- Progressively harder levels; all investigative clues inside SQLite database.
- Website provides challenge interface and submissions; local network hosting and online-ready deployment.
- University computers run Ubuntu and Windows.
- No AI, outside help or external references. Supply a complete SQL reference with examples covering everything required.
- Points system, hints cost points. Winner precedence needs clarification: first finisher versus highest points.
- Organizer introduces game. Event title retains CSC101. Date undecided.
- Save all source, database, reference materials and organizer files in this folder.

## Research
Official campus map: https://www.tec.ruh.ac.lk/assets/docs/student-handbook/handbook-2019.pdf
Lists Computer Science department, main library, students' canteen and main entrance, among other locations. Does not establish local nicknames or identify CS Auditorium as the map's generic auditorium.

## Proposed, awaiting discussion
- Title: CSC101: The Gamage Malli Files.
- Six connected levels over 90 minutes.
- Fictional students and humorous missing event item; cat remains safe.
- Browser SQL editor; server controls answers, scores, timer and hint purchases.
- Local build first; no publication yet requested.

## Follow-up decisions
- Art Wala / Ruhuna Wala is the campus open-air theatre.
- Sandaluthalaya is the elevated viewpoint and open-air terrace at the campus's highest point (organizer-provided description).
- CS Auditorium is the main auditorium within the Department of Computer Science.
- Gamage Malli is white with brown spots, loved across campus, wanders widely and sometimes plays on the lecture-room stage.
- Mystery must concern Gamage Malli going missing; replace missing-bell premise.
- Ranking: highest points, then earliest completion.
- Registration: student ID, real name and chosen display name. Example IDs: SC/2024/14250 and SC/CS/2025/14964.
- Solving unlocks later levels; add branching investigations and a progressively revealed story map where practical.
- Require SQL submissions and validate their evidence, rather than accepting only typed answers.
- Organizer requests warnings for malicious SQL/site attacks; first two confirmed attempts warn, subsequent confirmed attempts deduct points. Distinguish normal SQL mistakes and unsupported queries from attacks; exact deductions to be decided.
- Security design: server-enforced read-only investigation database, restricted query execution, resource limits, isolated competition/account data, server-side scoring and query audit history. Do not rely on keyword blacklists for security.
- SQL submissions cannot by themselves prove independent authorship; shuffled evidence or equivalent per-player variants may reduce copying, subject to fairness and testing.

## Final planning choices
- Host on either Windows or Ubuntu; Python standard-library prototype chosen for installation simplicity.
- Leaderboard stays live throughout.
- Identical mystery, database and evidence queries for every participant.
- Account-bound completion tokens issued after accepted SQL; these are receipts, not protection against sharing SQL.
- Ten-point penalties after the first two blocked-operation warnings; organizer can review.
- English, fictional human characters and playful detective appearance approved.
- First implementation saved locally, without online publication.

## Edition 2 — 25 November 2026 (supersedes six-level proposals)
- Organizer pilot: almost all students finished edition 1 within approximately ten minutes.
- Requested a longer story and different, difficult end challenges; target remains around 90 minutes.
- NotebookLM URL inaccessible; organizer supplied `dbms-commands-and-theory-guide-v2.md`, which was read as the curriculum reference.
- Twelve case files now implemented. Old ending becomes an empty-bench twist; new final rescue is at Main Library with fictional volunteer Isuri Fernando.
- New challenges: corrected camera timestamps, latest bulletin revisions/retractions, alibi set difference, complete net supply coverage, constrained paths and combined final proof.
- SQLite reference updated with syllabus mappings, restrictions and worked advanced examples; supplied manual unchanged (read-only).
- Separate edition-2 database filenames preserve pilot data. Maximum 3,150 points, live leaderboard and identical evidence retained.
- Difficulty estimate unverified until another pilot. No browser/HTTP or 100-client validation completed in restricted environment.

## Multi-page interface — 27 November 2026
- User requested separate home (registration), investigation, styled leaderboard and hidden admin pages.
- Connected map with trails/waypoints replaces case-card grid, informed by competition and game progression references.
- Each case shows required schema tables and a few extra leads instead of every table. Full database remains available to SQL exploration.
- Unlisted /control-room protects all operations with server-authenticated admin sessions; private records and scores visible there only.
- Admin supports start, pause/resume, stop, restart preserving scores, audited score adjustments, user search and latest activity. Old /api/start is retired.
- Public leaderboard remains live and exposes display names only. Existing registrations/progress are preserved; additive score-adjustment migration.

## Edition 3 — confirmed two-game requirements (1 December 2026)

- Competition title is CSC101:Investigation. Keep the current visual design, page structure and full-width map/two-column case workspace.
- Two separate games: easy always-open Tryout and moderate 90-minute Competition.
- Tryout needs no organizer token, permits guests, has its own leaderboard and personal count-up timer from explicit Start. Free hints/worked explanations after an attempt; player can restart their own practice.
- Competition starts only through authenticated admin controls. Highest score wins even without full completion; students should earn through their strongest subject. No compulsory cross-subject gates. Live leaderboard retained.
- Cover SQL plus basic Linux commands and shell scripting inside the website. Requested commands: pwd, ls, cd, cat, head, tail, grep, find, sort, uniq, wc, pipes, redirection, variables, read, if, for and while. Additional safe scratch-file commands are documented.
- Implemented pool: 12 easy tryout tasks and 36 independent competition tasks, balanced by task count across SQL, Linux and Shell. 675 practice points, 3,900 competition points.
- Current SQL finales are moderate; retired recursion/window-function/universal-kit proof tasks remain only in archives. Story now has five connected parts and complementary SQL/log/script evidence.
- The browser terminal is a bounded, documented classroom shell over virtual campus files, not arbitrary host Bash. Runs preserve per-case exploration; submissions replay cleanly. Read scripts are tested with alternative inputs.
- Progress/hints/points/files/clocks isolated by game. Existing registrations and v2 historical results preserved. New private tables namespace edition-3 runs and new competition timer uses v3: settings.
- Combined participant guide maintained in SQL_REFERENCE.md, rendered to /reference with tools/build_guide.py. User-supplied general DBMS manual remains an input reference rather than a permitted-command list.
- Identical evidence for everyone, individual participation/no AI or outside help, and all necessary reference examples remain mandatory.

## Latest requested UX changes (supersedes parallel public availability)
- Show only Tryout before administrator Start; after Start hide Tryout and show only CSC101:Investigation. Remove the two game-switch buttons and user-irrelevant operational labels. Enforce the phase on server endpoints, not only through hidden buttons.
- Campus map uses the official university plan with scattered case pins, not three subject columns. Fit full viewport height; no map scrollbar. Zoom/pan and subject filter remain.
- Selected case opens in a dialog, with Back to campus preserving the map view. Do not place the challenge below the map.
- Linux has prompt-based Enter execution, history, path completion and cwd tracking; shell scripts have a nano-style editor with keyboard controls and virtual Write Out.
- Newly completed cases show an animated congratulations popup; duplicate submissions do not repeat awards.
- Home artwork caption changed to CSC101 CASE FILE / MALLI-001.
- Private Show tryout control returns the public phase to practice without clearing scores; inactive public APIs reject stale tabs.
