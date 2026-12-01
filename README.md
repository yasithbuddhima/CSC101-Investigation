# CSC101:Investigation

A campus investigation for CSSC, University of Ruhuna, featuring Gamage Malli. Two separate scoring games share a player-focused campus explorer: a rehearsal first, then the investigation.

| Game | Tasks | Maximum points | Clock | Access |
| --- | ---: | ---: | --- | --- |
| Tryout: The Rehearsal | 12 (4 per subject) | 675 | Personal count-up, starts on Start; no time limit | Guest or registered, visible before the investigation |
| CSC101:Investigation | 36 (12 per subject) | 3,900 | Shared 90 minutes | Student registration; visible after organizer Start |

All competition tasks open together. Highest score wins even without finishing; earlier elapsed time at the current score breaks ties. Practice hints/solutions are free; competition hints cost 25. Every game has its own progress and leaderboard.

## Start locally

Python 3.11+, no third-party packages:

```sh
./start-lan.sh
# Or:
python3 app/server.py
```

Windows PowerShell: `py app/server.py`. `server-config.json` retains the LAN binding `0.0.0.0:8000`; CSC_HOST and PORT override it. Visit http://127.0.0.1:8000 locally. Participants on the LAN use `http://SERVER_LAN_IP:8000`. Keep the server awake/running and allow inbound TCP 8000.

## Player flow and organizer controls

- `/` shows only the current event: Tryout before the investigation, then competition registration/continuation after Start. There are no player-facing game switches.
- `/investigation` shows the official Wellamadama campus plan in a viewport-height map, with numbered case pins, subject filtering, zoom and drag. Selecting a case opens a dialog; Back to campus preserves the map view. No map/page scrollbar is required.
- `/leaderboard` follows the same current event, with separate stored scores for rehearsal and competition.
- `/reference` is the combined SQL/Linux/shell guide.
- `/control-room` is the unlisted, token-authenticated organizer page.

The server terminal prints the admin token. Start publishes the competition and hides the tryout, including old-tab API access. Clients detect the change and preserve open drafts. Pause/Stop/expiry keep competition results visible. Show tryout explicitly returns participants to rehearsal and stops competition scoring; scores are preserved. Start can launch the investigation again from rehearsal. Restart resets the shared clock only, not progress. Both games remain available for private admin review and score adjustments.

Legacy `?game=` URLs cannot bypass the current event. Public endpoints reject an inactive game with `409 game_changed`; there is no inactive leaderboard or worked-solution access during competition.

## Terminal and script editor

Linux cases use a command prompt: Enter executes, Up/Down recall history, Tab completes commands/paths, clear clears the screen, and cd updates the prompt. Submit last command replays that command in its original directory. Exploration output is not included in the answer.

Shell cases use a nano-style editor with line numbers, modified/saved state, Write Out, search, cut/paste, run and exit shortcuts. Ctrl+O plus Enter saves a real virtual working file; Ctrl+T runs and Ctrl+X returns to the map. Use Alt+W for search if your browser reserves Ctrl+W. The complete script is graded from fresh evidence. Accepted new solves open an animated congratulations dialog; repeated submissions do not award or celebrate twice.

The execution engine is still a bounded Python teaching interpreter over virtual files, not a host shell or full GNU nano process. It never invokes host commands. Evidence is read-only; scratch output is under `/campus/work/`. Supported syntax/differences are in the guide. No Linux installation is needed on player computers.

## Guide and organizer material

Maintain `SQL_REFERENCE.md` (now a combined guide), then regenerate the browser version:

```sh
python3 tools/build_guide.py
# Refresh PRIVATE organizer snapshots after changing tasks:
python3 tools/build_catalogue.py
```

Private organizer material: `organizer/RUNBOOK.md`, `EDITION_3_DESIGN.md`, `CASE_CATALOGUE.md`, `SOLUTIONS.json`, `SOLUTIONS.sql`, `SOLUTIONS.sh.txt`. Do not distribute source or organizer files to players. Historical edition-2 code/documents are archived under `organizer/archive/`; their counts, clock APIs and advanced tasks are retired. `DEVELOPER_HANDOFF.md` describes the current implementation.

## Persistent data and upgrade

Existing registrations/sessions remain in `data/competition-v2.db`. Edition 3 adds `runs`, `game_solves`, `game_hints`, and `game_audit`, with game-specific records. Old v2 solves/hints/timer remain historical; they do not score in either new game. New competition clock settings are prefixed `v3:`.

Original evidence is generated separately in `data/evidence-tryout-v3.db` and `data/evidence-competition-v3.db`. Files under data/ are private and ignored by Git. Do not overwrite an active game's evidence after editing its generator: stop and archive before regeneration. Stop before simple file-copy backups/resets, or use SQLite's backup API to account for WAL. No destructive whole-competition reset UI is provided.

Optional CSC_DATA_DIR selects a separate private directory (useful for rehearsals/tests). CSC_SECRET and CSC_ADMIN_TOKEN should be stable random environment secrets. CSC_HTTPS=1 enables Secure cookies only when actually serving HTTPS. Keep secrets out of source control.

## Checks and readiness

```sh
python3 -m unittest discover -s tests -v
python3 -m py_compile app/server.py app/game.py app/terminal.py
node --check static/app.js
```

Tests include every reference solution, shell safety/limits, two-game isolation, guest promotion, personal/shared clocks, partial-finisher ranking, paid/free hints and practice-only explanations. The real localhost HTTP test has completed both games successfully outside the socket-restricted sandbox. This does not establish 100-user LAN throughput or 90-minute difficulty pacing. Pilot edition 3 and test the actual network before the event.

The standard-library HTTP server and serialized API lock remain prototype infrastructure. Before internet hosting, use production serving/proxy supervision, HTTPS, request throttling and resource/load testing. Existing WSL LAN scripts are retained.

## Kali on WSL2: configured LAN startup

`server-config.json` now defaults to `0.0.0.0:8000`, so no environment-variable prefix is needed. `CSC_HOST` and `PORT` still override this file. Use `127.0.0.1` in the file if you want local-only binding again.

1. Inside Kali, in this folder, run `./start-lan.sh`. Keep that terminal open.
2. Open **Windows PowerShell as Administrator** and run:

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File "\\wsl.localhost\Kali-Linux\home\rick\university-sql-mystery\configure-wsl-lan.ps1"
   ```

3. The script prints Windows IPv4 addresses. Share the Wi-Fi/Ethernet address on the participants' network, e.g. `http://192.168.1.25:8000`. Do not share the WSL internal address or `0.0.0.0`.

The Windows script enables TCP forwarding to the current Kali address and creates one named firewall rule limited to LocalSubnet. It uses the WSL2 NAT portproxy approach from [Microsoft's WSL networking documentation](https://learn.microsoft.com/windows/wsl/networking#accessing-a-wsl-2-distribution-from-your-local-area-network-lan). Run it again after restarting WSL, because the internal IP may change. It assumes the distribution is named `Kali-Linux`; pass `-Distribution <name>` if `wsl --list --verbose` shows another name. Pass `-Port` if you change the project port. A portproxy mapping already using that listener/port will be updated; choose another port if another app owns port 8000.

To undo only the Windows forwarding/firewall changes:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "\\wsl.localhost\Kali-Linux\home\rick\university-sql-mystery\configure-wsl-lan.ps1" -Remove
```

Windows administrator changes must be applied from Windows; saving this script does not activate forwarding. These files have not been tested against a live Windows LAN. Campus client isolation may still require IT support. WSL mirrored-network setups can have different firewall requirements; this script targets NAT networking.


Current revision verification: **48 tests passed**, including real localhost HTTP flows with isolated fixtures. Firefox smoke tests passed for the fitted map/no scrollbars, case dialogs, terminal Enter/history/Tab/cd and submission, nano Write Out/run/submit, congratulations popup, live phase switching, draft preservation and registration. Screenshots of the map and editor were inspected. Python/JavaScript syntax checks passed. A fresh student pilot and 100-client campus load test remain outstanding.

## Current UX verification

The latest revision is checked by the real Firefox smoke test in `tools/browser_smoke.py`: map fit/no scrollbars, case dialogs, terminal Enter/history/Tab/cd, Linux submission and celebration, nano write/run/submit, live rehearsal-to-investigation switching, draft preservation and registration. Selenium/Firefox are optional development QA tools only; production remains Python standard library plus browser assets. Map source/provenance is in `static/CAMPUS_MAP_SOURCE.md`.
