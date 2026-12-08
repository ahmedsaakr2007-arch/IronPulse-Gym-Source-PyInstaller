# Issues - IronPulse

## Correction, revision pass

- The My month grid was broken on screen: the month cells inherited the schedule calendar's `.day` size and spilled out of their card. The numbers were right, the layout was not. Fixed and measured on the running app (grid height 146 inside a 257px card, cells 26px).
- The PyInstaller section as written produced an exe with no pywebview backend, because the hidden imports were described as an Advanced-options step rather than being part of the command. Corrected.

## Fixed here

- **22.1 screenshots and build instructions.** The README had no image and no
  PyInstaller section. Added two shots and the build steps with the settings.
- **22.2 next booked class.** The portal card showed the plan, the visits left
  and the access state, but the member's next class only appeared as a "booked"
  tag inside the week table. Added a **Next class** card that names the class,
  the time and the coach.
- **22.5 month view of attendance.** The portal listed the last six check-ins as
  timestamps. Added a **My month** card: a day grid for the current month with
  the days the member trained marked, plus the month's visit count.
- **22.6 README opening.** The README now opens with a screenshot and a
  paragraph saying what the app is, before the run instructions.

## Checked and confirmed already done

- **22.3 front-desk check-in with a visible "not active" state.** Confirmed:
  `templates/checkin.html` takes a card code, code or PIN and shows the refusal,
  and the rules are `db.membership_state()` (`db.py:83`) refusing banned, frozen,
  no plan, expired and empty passes, with `check_in()` (`db.py:99`) returning the
  reason. Proven again on the delivered build by attempting each refusal; see
  the proof in the report.
- **22.4 class booking counts against the plan and is refused when used up.**
  Confirmed: `db.book_session()` (`db.py:129`) refuses through
  `membership_state()` with "No visits left on the pass", and the punch card
  decrements on check-in (`db.py:110`). Proven on the delivered build.

## Disputed

None.

## Out of scope

None.
