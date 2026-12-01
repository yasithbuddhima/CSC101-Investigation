# CSC101:Investigation — edition 3 organizer runbook

## Games and rules

Tryout: 12 easy cases, visible before the investigation starts. A guest chooses a display name and presses Start. That player's count-up timer begins at the request, not on page view. There is no time limit. Completing all cases freezes elapsed time. Hints and worked explanations after an attempt are free. The separate tryout leaderboard shows points and elapsed times. Restart my tryout clears that player's practice score/progress and starts a new personal timer; competition is unaffected.

Competition: 36 independent cases (12 SQL, 12 Linux, 12 Shell), maximum 3,900 points, 90 shared minutes. Register student ID, real name and display name. Only an authenticated organizer starts the competition. All subject lanes open together, so a student can solve their strongest subject without compulsory cross-subject gates. Highest score wins even without finishing. Equal scores use earlier elapsed time at the current score; there is no full-finisher preference. The leaderboard stays live. Identical evidence for everyone.

Individual work. No AI, external help or outside references. Supplied /reference is allowed. Hints cost 25 points each in the competition, with two available per case. Wrong answers, normal SQL errors and unsupported terminal commands do not cost points. Forbidden SQL operations are blocked immediately; first two warnings cost zero, subsequent blocked attempts deduct 10 points. This detects forbidden operations, not intent; review disputed deductions.

## Host and start

1. Run ./start-lan.sh in Kali (or python3 app/server.py). Existing LAN configuration and Windows forwarding script are retained. See README for WSL commands.
2. The terminal prints a private admin token. Open /control-room yourself; it is not linked publicly. Sign in with the token.
3. Choose Competition in the admin game selector to review participants and operate the shared clock. Start begins a waiting event. Pause freezes time and blocks competition queries/submissions/hints; Resume continues it. Stop and Restart need typed confirmation; both keep scores, accounts and progress. Restart gives 90 minutes, not a fresh score reset. Tryout is hidden from players once the investigation starts, including during pause/stop/results.
4. Choose Tryout to review practice records and scores; its private user records remain reviewable. Every practice participant has a personal timer.
5. Score adjustments apply only to the selected game, require a reason and are audited. Private real names/IDs appear only to organizers; public boards show display names.

## Story and difficulty

The tryout is a safe rehearsal with Malli at registration. The competition tells a five-act story: empty stage, snack desk, empty terrace bench, sensible rescue, and safe reunion at the Main Library welfare desk. Routes, camera/log exports and welfare arrangements are fictional evidence, not claims about real facilities. Human characters are fictional; Gamage Malli is the real beloved white-and-brown campus cat.

Every subject lane follows parts of the same events. Students can discover the ending without solving everything; this is intentional in a points competition. The advanced recursive route search, window-function revisions and universal kit proof from edition 2 are retired. Current final tasks combine ordinary joins, groups, pipes, variables, loops and if tests.

See CASE_CATALOGUE.md for every task and points. SOLUTIONS.json is the canonical private content snapshot; SOLUTIONS.sql and SOLUTIONS.sh.txt are convenient subsets. Never run SOLUTIONS.sh.txt as a real host setup script: its paths belong to the classroom terminal.

## Terminal operation

The website terminal is a bounded interpreter, not Bash or a PTY. It never invokes a server shell. It supports the exact command/flag/syntax subset listed in /reference. Evidence is read-only and scratch work is limited to /campus/work/. Explore with Run; it preserves per-case workspace and variables. Submit replays the complete script against fresh evidence, validates required techniques/output/files and checks read-based scripts with alternative inputs. Reset terminal workspace does not affect points.

For read tasks, input goes in the Script input panel. There is no interactive prompt stream. Unsupported but benign commands produce errors without penalties. Report guide gaps to the organizer instead of treating them as attacks. This classroom subset has deliberate differences from full GNU utilities (notably simplified ls output, literal/anchor grep, positive-number sort examples and restricted shell grammar).

## Before the actual event

- Invite students to the tryout before competition day. The tryout teaches the site's submission model and supported syntax.
- Pilot edition 3 with comparable students. Prior pilots do not establish current pacing: version 1 was too short, version 2 too difficult. Thirty-six optional tasks are a points pool, not a promise that everyone can finish in 90 minutes.
- Confirm progress in all subjects and check whether points are fairly distributed. Do not make a late harder subject a compulsory gate.
- Test 100 clients on the actual LAN; test Windows and Ubuntu browsers; keep server awake and powered.
- Use stable CSC_SECRET and CSC_ADMIN_TOKEN environment secrets for the event. HTTPS is required before untrusted internet use.
- Review highest scores and suspicious submissions. Query/command checks do not prove independent authorship; copied valid work can pass. Account-specific receipts prevent token reuse, not collusion.

## State and backups

Private state stays in data/competition-v2.db for compatibility with existing registrations. Edition-3 results use runs, game_solves, game_hints and game_audit, namespaced by game. Existing v2 scores/timers are historical and not copied into the new games. Existing account cookies/names remain usable; opening Competition joins its new run. A practice guest can register a student ID and keep their practice progress and start time.

Evidence is regenerated in data/evidence-tryout-v3.db and data/evidence-competition-v3.db. Never distribute private state, source or organizer solutions. Stop the server before simple file-copy backups/reset; account for SQLite WAL companions or use SQLite backup API. No destructive whole-event reset UI is provided. Rehearse and archive state before deliberate reset. Do not delete real registration data without the organizer's decision.

## Verification limits

All 48 reference tasks have been verified, and a real localhost HTTP test completed both games outside the socket-restricted sandbox. Unit/handler tests cover game isolation, personal and shared clocks, hints, explanations, script evaluation, privacy, authentication and preservation of legacy records. These are not a 100-client load test, cross-platform browser certification or calibrated difficulty pilot. The standard-library HTTP server and serialized API lock are still prototype infrastructure; production hosting and rate/resource hardening remain outstanding.

Current revision verification: **48 tests passed**, including real localhost HTTP flows with isolated fixtures. Firefox smoke tests passed for the fitted map/no scrollbars, case dialogs, terminal Enter/history/Tab/cd and submission, nano Write Out/run/submit, congratulations popup, live phase switching, draft preservation and registration. Screenshots of the map and editor were inspected. Python/JavaScript syntax checks passed. A fresh student pilot and 100-client campus load test remain outstanding.

## Current publishing and navigation procedure

Players see only rehearsal before Start, and only the investigation after Start. They no longer choose a mode. Start switches open tabs automatically within a polling interval; drafts are retained. Pause/Stop/expiry keep investigation/results on display. To return to practice, use Show tryout and type SHOW TRYOUT; this stops competition scoring and preserves all results. Start can then publish a new timed investigation, with existing scores retained. The private game selector is for reviewing each game's records, not the public navigation.

The map is the official campus plan, fitted to the screen with zoom/drag and no scrollbars. Cases open in a dialog with Back to campus. Linux uses a prompt and submits the last successful command with its cwd. Scripting uses the nano-style editor; Write Out stores a virtual file. New solves have an animated congratulation popup. The execution engine remains the documented classroom subset.
