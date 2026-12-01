# CSC101: The Gamage Malli Files

Local-first playable prototype for CSSC, University of Ruhuna. Twelve connected SQLite investigations; 90-minute shared clock; two story branches; live leaderboard; SQL evidence submissions; paid hints; participant-specific completion receipts.

## Start on Ubuntu

Python 3.11 or newer, no third-party dependencies:

```sh
python3 app/server.py
```

Visit http://127.0.0.1:8000 to register. Participants use `/investigation` and `/leaderboard`. Organizers open the unlisted `/control-room` page and sign in with the token printed in the server terminal to operate the event.

For university LAN access:

```sh
CSC_HOST=0.0.0.0 python3 app/server.py
```

Participants visit `http://SERVER_LAN_IP:8000`. Allow inbound TCP port 8000 in the server firewall. Ask campus IT to confirm computers can reach that machine; Wi-Fi client isolation may prevent access.

## Start on Windows (PowerShell)

```powershell
$env:CSC_HOST = '0.0.0.0'
py app/server.py
```

Allow Python through Windows Firewall on the event network. Participants need only a modern browser; no SQLite installation.

## Online preparation

This prototype uses Python's development HTTP server. Before a public event, deploy behind a production reverse proxy providing HTTPS, request-body limits and per-IP request throttling; run the Python process under service supervision. Set `CSC_HTTPS=1` when HTTPS is active, and set persistent random `CSC_SECRET` and `CSC_ADMIN_TOKEN` environment variables. Never expose `data/`, `app/`, `organizer/`, source files or database downloads as static files. Only the explicitly routed frontend assets are public. Online deployment is not yet performed or production-qualified.

`data/competition-v2.db` persists registrations, sessions, solves, purchased hints, timer and audit records. Keep it private and back it up. `data/mystery-v2.db` contains only fictional evidence. Both are generated automatically. Stop the server before copying or resetting state. For a fresh event, archive the competition database and its `-wal`/`-shm` companions before starting again. Keep browser cookies for account access.

## Checks

```sh
python3 -m unittest discover -s tests -v
```

See organizer/RUNBOOK.md for rules, limitations and event preparation.

## Second edition (25 November 2026)

The first pilot was completed in around ten minutes. The expanded game adds a second act with camera correction, edited/retracted reports, alibis, signed supply ledgers, relational division, legal route search and a combined final proof. Maximum score: 3,150. Ninety-minute pacing still needs a fresh pilot.

The original pilot databases (`mystery.db`, `competition.db`) remain untouched and are not used by this edition. It starts independent state in `mystery-v2.db` and `competition-v2.db`. Restart the Python process to load the new code; use a fresh browser session to register for edition 2 if necessary. Old session cookies do not authenticate against new accounts.

The supplied `dbms-commands-and-theory-guide-v2.md` informed the curriculum; the adapted SQLite guide at `/reference` contains every required pattern, including advanced examples. The supplied manual itself remains unchanged. See `organizer/EDITION_2_DESIGN.md` for private story/pacing details and `DEVELOPER_HANDOFF.md` for current architecture and limits.

Optional `CSC_DATA_DIR` chooses a separate private data directory, useful for rehearsals and tests. Do not put runtime data under public static hosting.

`SQL_REFERENCE.md` is a shareable Markdown copy of the browser field guide. Keep it synchronized with `static/reference.html`.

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

## Pages and organizer control room

Home (`/`) contains registration. Investigation (`/investigation`) contains the connected case map and SQL workspace. Leaderboard (`/leaderboard`) is a separate live public page. Each case's schema panel shows only its required tables plus a few extra leads.

Open **`http://SERVER_IP:8000/control-room`** yourself to access organizer tools; it is not linked from participant pages. Sign in using the server terminal token. View/search private participant records and scores, pause/resume/start/stop/restart the event, apply audited score adjustments and review recent activity. Stop and restart require typed confirmation. Restart keeps scores, accounts and progress; it does not reset a competition. Use a deliberate state backup/reset for a fresh event.

`/api/start` is retired; event changes require an authenticated admin session via `/api/admin/*`. Admin sessions expire after eight hours or on server restart. Pause freezes the clock and blocks queries/submissions/hints; stop ends submissions; resume continues a paused clock. Older saved timers remain supported. Existing state gains one additive adjustment column; player records are preserved.

Restart Python and refresh the browser after updating. See `organizer/INTERFACE_DESIGN.md` for route/API details, visual references and verification limits.
