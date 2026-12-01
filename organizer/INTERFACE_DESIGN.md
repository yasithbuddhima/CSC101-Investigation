# Current interface — two games, same design

Edition 3, 1 December 2026. Preserve the established forest-green/gold palette, cat artwork, page typography, full-width campus map and two-column case panel. Original competition/game references were CTFd's separate challenge/scoreboard pages and Path of Exile's connected progression graph; no assets were copied. Older interface notes are archived.

## Functional additions

- Home retains artwork/registration, with two choice panels using existing styles: easy Tryout and CSC101:Investigation.
- Investigation and Leaderboard add a two-game switch using existing button styles. URL query `game=tryout|competition` selects the mode; selected case can be linked with its hash.
- The map uses three lanes (SQL, Linux, Shell), subject filter, optional story-lead trails and existing solved/open marker styling. All competition nodes open together on admin start. The long map scrolls vertically, retaining full page width.
- Case panel stays split: description and focused evidence on left; same code editor and output on right. SQL cases show table cards; terminal cases show virtual evidence paths and a read-input panel. Run/Submit/Hint retain their existing positions/styles.
- Terminal output is a themed monospace console; scratch files can be expanded below it. Workspace Reset clears exploration only. Practice adds free Worked explanation after an attempt and a personal Restart control. Restart clears only own practice score/progress, never competition.
- Tryout header counts personal elapsed time and stops at full completion. Competition header keeps the shared countdown/pause/stop states. Boards are mode-specific and show elapsed/time-at-score while preserving podium/search/progress styles.
- /control-room stays unlisted and requires server-side admin authentication. A selector chooses which game's users/scores to review; shared event controls apply only to Competition. Tryout cannot be globally stopped or paused. Score adjustments are mode-specific and audited.

## Routes

Home `/`; Investigation `/investigation?game=tryout` or `?game=competition`; Leaderboard `/leaderboard?game=...`; combined guide `/reference`; private organizer login `/control-room`. There are no public admin links. Hiding a URL is not the security boundary; authenticated APIs protect private records and all competition controls.

## Frontend/back-end contract

Catalog provides names/counts/max points. Player state provides kind, subject, map position, narrative leads, prompt/story, own solve/hint state and scoped schema/file list. It never sends competition solutions. Practice solutions are fetched separately only after attempt. The original HTML map and editor/result IDs remain, and renderers switch content by task type rather than replacing the UI.

The terminal is an explicit classroom subset, not a full PTY. The editor accepts whole scripts; Run preserves task state, Submit replays from /campus. The guide explains supported commands, flags, quoting, input and limits. No host shell or network command is exposed.

## Verification

Unit/handler coverage includes every case, mode isolation, independent scoring, personal and shared clocks, guest promotion, explanations, restart boundaries, private APIs, SQL restrictions and shell semantics/escapes/limits. A real localhost HTTP test completed both games using temporary data outside the socket-restricted sandbox. This does not verify every browser, campus networking with 100 clients or difficulty pacing. See the current handoff/runbook and test output for verification details.

Current revision verification: **48 tests passed**, including real localhost HTTP flows with isolated fixtures. Firefox smoke tests passed for the fitted map/no scrollbars, case dialogs, terminal Enter/history/Tab/cd and submission, nano Write Out/run/submit, congratulations popup, live phase switching, draft preservation and registration. Screenshots of the map and editor were inspected. Python/JavaScript syntax checks passed. A fresh student pilot and 100-client campus load test remain outstanding.

## Current player-focused revision

The public game selector has been removed. Before Start only rehearsal is shown; once Start publishes the investigation, rehearsal disappears from pages and public APIs. `/api/lobby` supplies the current phase, and navigation labels switch between Tryout and Investigation. Stale tabs receive game_changed and preserve drafts while switching. Staff can use Show tryout to republish rehearsal; stop/expiry keep investigation standings visible.

The official campus plan replaces three subject lanes. The displayed campus-map.svg is a stylized vector redraw based on page 2 of https://www.dceu.ruh.ac.lk/assets/convocation/2025Dec/Location-map-1.pdf. It removes print margins and scales uniformly within the available viewport; case coordinates use the same normalized layout. SQL markers are blue, Linux amber, and Shell purple, with a text legend and solved check marks. Pins are case waypoints, not surveyed incident locations. The explorer fits the viewport and uses zoom/drag without scrollbars. Cases open in native dialogs with focus management and Back to campus; map zoom/pan is retained.

Linux now uses a command-prompt UI with transcript/history/Tab/cd, not a textarea. Scripting uses a nano-style editor with real virtual Write Out, keyboard/footer controls, line numbers and saved/modified state. Newly scored cases open an animated celebration dialog, respecting reduced-motion preferences. Repeated submissions do not celebrate or score again. The home caption is CSC101 CASE FILE / MALLI-001. User-irrelevant operational labels are removed from public pages.
