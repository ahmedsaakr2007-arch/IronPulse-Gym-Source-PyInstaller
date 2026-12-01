# IronPulse Gym System

A gym management system (web app, Python + Flask + SQLite). Black and gold, high contrast, no blue or purple.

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
