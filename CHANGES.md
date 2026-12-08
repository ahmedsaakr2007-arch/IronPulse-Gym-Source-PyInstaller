# Changes - IronPulse Gym System

## Revision after the tester's review

1. **The My month grid was visually broken.** `templates/portal.html` gives each month cell the class `day`, and `static/style.css` sizes `.day` for the schedule calendar (`min-height:160px; border:1px solid`). Every month cell was 160px tall in a 26px row and spilled out of the card. Fixed in the month-grid rule: `.monthgrid .day` now sets `min-height:0; border:0`, so the cells are 26px and the grid sits inside the card. Measured after the fix, on the running app: grid top 167, height 146, card top 75, height 257 - the grid ends 19px above the card's bottom edge. Screenshot retaken through the UI (portal login, then the portal home): `screenshots/portal.png`.
2. **The PyInstaller instructions produced a broken exe.** The five hidden imports were listed as a step in PyInstaller's Advanced options, so following steps 1 to 3 gave an exe with no pywebview backend. They are now in the command itself:
   `pyinstaller --noconfirm --onefile --windowed --name IronPulse --add-data "templates;templates" --add-data "static;static" --hidden-import webview --hidden-import webview.platforms.winforms --hidden-import webview.platforms.edgechromium --hidden-import clr --hidden-import clr_loader app.py`
   and step 4 now says what goes wrong if they are left out.
3. **The windowed build could die on a missing console.** `--windowed` gives the exe no console, and desktop.py prints while werkzeug writes to stderr per request. `desktop.py` now calls `_keep_output()` at import: when `sys.stdout` or `sys.stderr` is None, both are pointed at `ironpulse.log` next to the exe (append, line-buffered). `--windowed` is kept, and the README says so and says where the log lands.
4. **The README opening paragraph repeated a sentence.** The duplicate line is gone.

Built from `ahmedsaakr2007-arch/IronPulse-Gym-Source-PyInstaller` at commit `b2c9cc1`.
Full files, not patches. No password, key, token or `.env` is in this zip; the
demo database (`gym.db`) and `__pycache__` are not either - the app creates and
seeds the database on first run. No schema change was needed for this list.

## 22.1 Screenshots and how to run the built exe

`README.md` gains a **Screens** section with two 1280x800 light-mode window
shots (`screenshots/dashboard.png`, `screenshots/portal.png`) and a **Building
the exe with PyInstaller** section with the exact command, the `--add-data`
arguments for `templates` and `static`, the hidden imports, where the exe and
`gym.db` land, and the fallback order when pywebview is missing.

## 22.2 Next booked class on the member home

`db.next_class(con, member_id)` returns the member's next booked class that has
not started, and the portal shows it in a **Next class** card with the class, the
time and the coach. When nothing is booked the card says so and points at the
booking list below.

## 22.5 Month view of the member's attendance

`db.month_visits(con, member_id, "YYYY-MM")` returns the days of a month with the
number of visits on each. The portal shows it as a **My month** card: a seven
column grid of the days, the days the member trained in gold, today outlined,
and the visit count for the month above it. `static/style.css` has the grid.

## Tests

`tests/test_rules.py` gains `test_next_class_and_month_visits`: a booked future
class is returned as the next class, and check-ins on two days of the current
month come back grouped by day.

    python -m pytest tests -q   ->  25 passed

## Out of scope, left alone

22.3 (front-desk check-in with a visible not-active state) and 22.4 (class
booking counted against the plan, refused when used up) were checked in this
repo and were already there; see ISSUES.md. 22.6 asked for a README that opens
with what the app does plus one screenshot - the screenshot is the first thing
in the README now, and the opening paragraph says what the app is.
