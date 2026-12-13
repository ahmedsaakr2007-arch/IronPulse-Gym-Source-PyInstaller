# IronPulse Gym System

![The IronPulse dashboard](screenshots/dashboard.png)

A gym management system (web app, Python + Flask + SQLite) for a single club: members and their plans, the class
timetable with capacity and waitlists, the check-in desk, billing, personal training, leads and reports, plus a
member portal where a member sees their own card, their next class, their month of visits and books classes.
Black and gold, high contrast, no blue or purple.


## Start
    pip install -r requirements.txt
    python app.py
The app opens in its own window (no browser tab, free port). Demo data (64 members, 5 weeks of classes, 6 months of payments) is created on first run.

## Staff logins (shown on the login page too)
| Role | Email | Password |
|---|---|---|
| Owner | gym | 4321 |
| Manager | manager@ironpulse.gym | manager123 |
| Front desk | desk@ironpulse.gym | desk123 |
| Coach | coach@ironpulse.gym | coach123 |

Members use the portal at /portal (code like GM1001 plus PIN; three demo members are listed on that page).

## Features (based on Glofox, Finegym, Gymdesk, GymApp and similar gym software)
- Members: search and filters, profiles, ID cards, waivers, freeze, suspend, renew, body measurements and progress chart, coach notes
- Plans: recurring, punch cards, drop-ins, free trials
- Classes: weekly calendar, recurring scheduling, capacity, automatic waitlist with promotion, rosters, attendance and no-shows
- Personal training bookings with coach clash detection
- Check-in desk (QR code or PIN), refuses expired, frozen, suspended and empty passes, auto-marks class attendance
- Billing: invoices, partial payments, overdue tracking, printable invoices
- Leads pipeline with sources and one-click conversion to member plus free trial
- Trainers and payroll (per class and per session), expenses, equipment maintenance
- Reports: revenue vs expenses, new members, busy-hours heat map, plan mix, retention, no-show rate, funnel
- Roles and permissions (owner, manager, front desk, coach), news board, member portal for booking classes

## Tests
    pip install pytest pyright
    python -m pytest tests
    pyright
Delete gym.db to reset the demo data.


## Languages
English and Arabic (RTL). Use the language switch at the bottom corner of any page. Translations live in `i18n.py`.

---

## Desktop window

`python app.py` opens the gym in a window of its own, never in a browser tab:
pywebview when it is installed (`pip install pywebview`), otherwise Microsoft
Edge or Google Chrome in app mode, otherwise your default browser. The server
picks a free port every time, so the gym can run beside the other projects.
Closing the window stops the server.

| Switch | What it does |
|---|---|
| `python app.py` | open the app window (the normal way) |
| `python app.py --browser` | use the default browser instead of a window |
| `python app.py --no-window` | serve only, open nothing (tests, servers) |

## Screens

| Screen | What it shows |
|---|---|
| `screenshots/dashboard.png` | the staff dashboard: today's numbers, check-ins over 14 days, today's classes, expiring members |
| `screenshots/portal.png` | the member portal: plan, card and access state, the next booked class, the month of visits, balance and the booking list |

Both are 1280x800 light-mode window shots. The staff side has no narrow layout;
the member portal is a single column that already stacks on a phone.

## Building the exe with PyInstaller

The app runs from source with `python app.py`. To hand it over as one Windows
executable:

1. `pip install pyinstaller flask pywebview`
2. `pyinstaller --noconfirm --onefile --windowed --name IronPulse --add-data "templates;templates" --add-data "static;static" --hidden-import webview --hidden-import webview.platforms.winforms --hidden-import webview.platforms.edgechromium --hidden-import clr --hidden-import clr_loader app.py`
   (on Linux or macOS the separator in `--add-data` is `:` instead of `;`; `--collect-all webview` can replace the five `--hidden-import` flags)
3. The exe lands in `dist/IronPulse.exe`. The first run creates `gym.db` next to
   it and loads the demo data, so the folder must be writable.
4. The hidden imports must be in the command itself, as above. Put them in
   PyInstaller's Advanced options instead and the build still succeeds, but the
   exe has no pywebview backend: it opens in Edge or Chrome instead of its own
   window.
5. Without pywebview the app falls back to Edge or Chrome in app mode, then to
   the default browser, so the exe still opens a window on a machine that has
   neither.
6. `--windowed` means the exe has no console, and the app prints as it starts and
   werkzeug writes a line per request. A frozen build whose stdout or stderr is
   None writes both to `ironpulse.log` next to the exe instead (desktop.py,
   `_keep_output`), so the windowed build cannot fail on a missing console; that
   is why `--windowed` is kept. Look in `ironpulse.log` if a built exe misbehaves.

## What changed in this build

See `CHANGES.md`. The member portal gained a **Next class** card and a **My
month** card, and the README gained the screenshots and the build section above.

## Licence

MIT, in [LICENSE](LICENSE).
