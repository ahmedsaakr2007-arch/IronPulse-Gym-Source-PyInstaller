"""Database layer and business rules for IronPulse Gym System."""
from __future__ import annotations

import os
import sys
import sqlite3
from datetime import date, datetime, timedelta
from typing import Any, Optional

if getattr(sys, "frozen", False):
    _RUN_DIR = os.path.dirname(sys.executable)
else:
    _RUN_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("GYM_DB", os.path.join(_RUN_DIR, "gym.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS staff(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL, role TEXT NOT NULL, trainer_id INTEGER);
CREATE TABLE IF NOT EXISTS plans(id INTEGER PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL,
  price REAL NOT NULL, duration_days INTEGER NOT NULL, visits INTEGER, description TEXT, color TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS members(id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL, email TEXT,
  phone TEXT, gender TEXT, dob TEXT, joined TEXT, status TEXT DEFAULT 'active', plan_id INTEGER, start_date TEXT,
  end_date TEXT, visits_left INTEGER, pin TEXT, waiver_signed TEXT, emergency TEXT, notes TEXT, frozen_until TEXT);
CREATE TABLE IF NOT EXISTS trainers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, specialty TEXT, bio TEXT,
  class_rate REAL DEFAULT 0, pt_rate REAL DEFAULT 0, color TEXT);
CREATE TABLE IF NOT EXISTS class_types(id INTEGER PRIMARY KEY, name TEXT NOT NULL, duration INTEGER, capacity INTEGER,
  level TEXT, color TEXT, description TEXT);
CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, class_type_id INTEGER NOT NULL, trainer_id INTEGER,
  start TEXT NOT NULL, capacity INTEGER NOT NULL, room TEXT, cancelled INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL, member_id INTEGER NOT NULL,
  status TEXT NOT NULL, created TEXT, UNIQUE(session_id, member_id));
CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY, member_id INTEGER NOT NULL, trainer_id INTEGER NOT NULL,
  start TEXT NOT NULL, duration INTEGER DEFAULT 60, status TEXT DEFAULT 'booked', notes TEXT, price REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS checkins(id INTEGER PRIMARY KEY, member_id INTEGER NOT NULL, ts TEXT NOT NULL,
  method TEXT, result TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS invoices(id INTEGER PRIMARY KEY, number TEXT UNIQUE, member_id INTEGER NOT NULL,
  description TEXT, amount REAL NOT NULL, paid REAL DEFAULT 0, issued TEXT, due TEXT, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, invoice_id INTEGER, member_id INTEGER NOT NULL,
  amount REAL NOT NULL, method TEXT, ts TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT, email TEXT, source TEXT,
  stage TEXT DEFAULT 'new', assigned TEXT, created TEXT, note TEXT, member_id INTEGER);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, category TEXT, amount REAL, date TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS measurements(id INTEGER PRIMARY KEY, member_id INTEGER NOT NULL, date TEXT, weight REAL,
  body_fat REAL, chest REAL, waist REAL);
CREATE TABLE IF NOT EXISTS announcements(id INTEGER PRIMARY KEY, title TEXT, body TEXT, created TEXT, author TEXT);
CREATE TABLE IF NOT EXISTS equipment(id INTEGER PRIMARY KEY, name TEXT, category TEXT, status TEXT DEFAULT 'ok',
  last_service TEXT, next_service TEXT);
CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, ts TEXT, text TEXT, kind TEXT);
"""


def connect(path: Optional[str] = None) -> sqlite3.Connection:
    con = sqlite3.connect(path or DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db(con: sqlite3.Connection) -> None:
    con.executescript(SCHEMA)
    con.commit()


def q(con: sqlite3.Connection, sql: str, args: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
    return con.execute(sql, args).fetchall()


def one(con: sqlite3.Connection, sql: str, args: tuple[Any, ...] = ()) -> Optional[sqlite3.Row]:
    return con.execute(sql, args).fetchone()


def now() -> datetime:
    return datetime.now().replace(second=0, microsecond=0)


def today() -> str:
    return date.today().isoformat()


def log(con: sqlite3.Connection, text: str, kind: str = "info") -> None:
    con.execute("INSERT INTO activity(ts,text,kind) VALUES(?,?,?)", (now().isoformat(timespec="minutes"), text, kind))


def membership_state(m: sqlite3.Row, on: Optional[str] = None) -> tuple[bool, str]:
    """Return (allowed, reason) for entering the gym."""
    on = on or today()
    if m["status"] == "banned":
        return False, "Membership suspended"
    if m["frozen_until"] and m["frozen_until"] >= on:
        return False, "Membership frozen until " + m["frozen_until"]
    if not m["plan_id"]:
        return False, "No active plan"
    if m["end_date"] and m["end_date"] < on:
        return False, "Plan expired on " + m["end_date"]
    if m["visits_left"] is not None and m["visits_left"] <= 0:
        return False, "No visits left on the pass"
    return True, "OK"


def next_class(con: sqlite3.Connection, member_id: int) -> Optional[sqlite3.Row]:
    """The member's next booked class that has not started yet."""
    return one(con, """SELECT s.*, c.name cname, c.color, tr.name tname FROM bookings b JOIN sessions s ON s.id = b.session_id
                       JOIN class_types c ON c.id = s.class_type_id LEFT JOIN trainers tr ON tr.id = s.trainer_id
                       WHERE b.member_id = ? AND b.status = 'booked' AND s.cancelled = 0 AND s.start >= ?
                       ORDER BY s.start LIMIT 1""", (member_id, now().isoformat(timespec="minutes")))


def month_visits(con: sqlite3.Connection, member_id: int, month: str) -> list[sqlite3.Row]:
    """The days of one month the member checked in, with the count for each day. month is YYYY-MM."""
    return q(con, """SELECT substr(ts, 1, 10) AS d, COUNT(*) AS n FROM checkins
                     WHERE member_id = ? AND result = 'ok' AND substr(ts, 1, 7) = ? GROUP BY d ORDER BY d""", (member_id, month))


def check_in(con: sqlite3.Connection, member_id: int, method: str = "desk") -> tuple[bool, str]:
    m = one(con, "SELECT * FROM members WHERE id=?", (member_id,))
    if m is None:
        return False, "Member not found"
    ok, reason = membership_state(m)
    ts = now().isoformat(timespec="minutes")
    if ok:
        dup = one(con, "SELECT id FROM checkins WHERE member_id=? AND result='ok' AND ts>=?",
                  (member_id, (now() - timedelta(minutes=30)).isoformat(timespec="minutes")))
        if dup is not None:
            return True, "Already checked in a moment ago"
        if m["visits_left"] is not None:
            con.execute("UPDATE members SET visits_left=visits_left-1 WHERE id=?", (member_id,))
        for b in q(con, """SELECT b.id, s.start FROM bookings b JOIN sessions s ON s.id=b.session_id
                           WHERE b.member_id=? AND b.status='booked' AND s.cancelled=0""", (member_id,)):
            st = datetime.fromisoformat(b["start"])
            if abs((st - now()).total_seconds()) <= 5400:
                con.execute("UPDATE bookings SET status='attended' WHERE id=?", (b["id"],))
        log(con, f"{m['name']} checked in ({method})", "checkin")
    con.execute("INSERT INTO checkins(member_id,ts,method,result,reason) VALUES(?,?,?,?,?)",
                (member_id, ts, method, "ok" if ok else "denied", None if ok else reason))
    con.commit()
    return ok, reason


def booked_count(con: sqlite3.Connection, session_id: int) -> int:
    r = one(con, "SELECT COUNT(*) c FROM bookings WHERE session_id=? AND status IN ('booked','attended')", (session_id,))
    return int(r["c"]) if r else 0


def book_session(con: sqlite3.Connection, session_id: int, member_id: int) -> tuple[str, str]:
    """Returns (status, message). status: booked | waitlist | error."""
    s = one(con, "SELECT * FROM sessions WHERE id=?", (session_id,))
    m = one(con, "SELECT * FROM members WHERE id=?", (member_id,))
    if s is None or m is None:
        return "error", "Not found"
    if s["cancelled"]:
        return "error", "This class was cancelled"
    if datetime.fromisoformat(s["start"]) < now():
        return "error", "This class already started"
    ok, reason = membership_state(m, s["start"][:10])
    if not ok:
        return "error", reason
    ex = one(con, "SELECT * FROM bookings WHERE session_id=? AND member_id=?", (session_id, member_id))
    if ex is not None and ex["status"] in ("booked", "waitlist", "attended"):
        return "error", "Already " + ex["status"]
    status = "booked" if booked_count(con, session_id) < s["capacity"] else "waitlist"
    if ex is not None:
        con.execute("UPDATE bookings SET status=?, created=? WHERE id=?", (status, now().isoformat(), ex["id"]))
    else:
        con.execute("INSERT INTO bookings(session_id,member_id,status,created) VALUES(?,?,?,?)",
                    (session_id, member_id, status, now().isoformat()))
    log(con, f"{m['name']} {'booked' if status == 'booked' else 'joined the waitlist for'} a class", "booking")
    con.commit()
    return status, "Booked" if status == "booked" else "Class is full, added to the waitlist"


def cancel_booking(con: sqlite3.Connection, session_id: int, member_id: int) -> Optional[int]:
    """Cancel and promote the first person on the waitlist. Returns promoted member id."""
    b = one(con, "SELECT * FROM bookings WHERE session_id=? AND member_id=?", (session_id, member_id))
    if b is None:
        return None
    con.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (b["id"],))
    promoted: Optional[int] = None
    s = one(con, "SELECT capacity FROM sessions WHERE id=?", (session_id,))
    if s is not None and b["status"] == "booked" and booked_count(con, session_id) < s["capacity"]:
        w = one(con, "SELECT * FROM bookings WHERE session_id=? AND status='waitlist' ORDER BY created, id LIMIT 1", (session_id,))
        if w is not None:
            con.execute("UPDATE bookings SET status='booked' WHERE id=?", (w["id"],))
            promoted = int(w["member_id"])
    con.commit()
    return promoted


def invoice_number(con: sqlite3.Connection) -> str:
    r = one(con, "SELECT COUNT(*) c FROM invoices")
    n = (int(r["c"]) if r else 0) + 1001
    return f"INV-{n}"


def create_invoice(con: sqlite3.Connection, member_id: int, description: str, amount: float, due_days: int = 7,
                   issued: Optional[str] = None) -> int:
    iss = issued or today()
    due = (date.fromisoformat(iss) + timedelta(days=due_days)).isoformat()
    cur = con.execute("INSERT INTO invoices(number,member_id,description,amount,paid,issued,due,status) VALUES(?,?,?,?,0,?,?,'open')",
                      (invoice_number(con), member_id, description, amount, iss, due))
    con.commit()
    return int(cur.lastrowid or 0)


def record_payment(con: sqlite3.Connection, invoice_id: int, amount: float, method: str = "cash",
                   ts: Optional[str] = None) -> tuple[bool, str]:
    inv = one(con, "SELECT * FROM invoices WHERE id=?", (invoice_id,))
    if inv is None:
        return False, "Invoice not found"
    due = round(inv["amount"] - inv["paid"], 2)
    if amount <= 0:
        return False, "Amount must be positive"
    if amount > due + 0.001:
        return False, f"Amount is more than the {due:.2f} still due"
    paid = round(inv["paid"] + amount, 2)
    status = "paid" if paid >= inv["amount"] - 0.001 else "partial"
    con.execute("UPDATE invoices SET paid=?, status=? WHERE id=?", (paid, status, invoice_id))
    con.execute("INSERT INTO payments(invoice_id,member_id,amount,method,ts) VALUES(?,?,?,?,?)",
                (invoice_id, inv["member_id"], amount, method, ts or now().isoformat(timespec="minutes")))
    log(con, f"Payment {amount:.2f} received for {inv['number']}", "payment")
    con.commit()
    return True, status


def assign_plan(con: sqlite3.Connection, member_id: int, plan_id: int, pay_now: bool = False,
                method: str = "cash", start: Optional[str] = None) -> int:
    """Assign or renew a plan. Renewing the same active plan extends from the current end date."""
    p = one(con, "SELECT * FROM plans WHERE id=?", (plan_id,))
    m = one(con, "SELECT * FROM members WHERE id=?", (member_id,))
    if p is None or m is None:
        raise ValueError("plan or member missing")
    st = start or today()
    if start is None and m["plan_id"] == plan_id and m["end_date"] and m["end_date"] >= today():
        st = (date.fromisoformat(m["end_date"]) + timedelta(days=1)).isoformat()
    end = (date.fromisoformat(st) + timedelta(days=int(p["duration_days"]) - 1)).isoformat()
    visits = p["visits"]
    if visits is not None and m["plan_id"] == plan_id and m["visits_left"]:
        visits += m["visits_left"]
    con.execute("UPDATE members SET plan_id=?, start_date=?, end_date=?, visits_left=?, status='active', frozen_until=NULL WHERE id=?",
                (plan_id, m["start_date"] if st > today() else st, end, visits, member_id))
    inv = create_invoice(con, member_id, f"{p['name']} membership", p["price"])
    if pay_now:
        record_payment(con, inv, p["price"], method)
    log(con, f"{m['name']} joined or renewed {p['name']}", "plan")
    con.commit()
    return inv


def freeze(con: sqlite3.Connection, member_id: int, days: int) -> str:
    m = one(con, "SELECT * FROM members WHERE id=?", (member_id,))
    if m is None:
        raise ValueError("member missing")
    until = (date.today() + timedelta(days=days)).isoformat()
    end = m["end_date"]
    if end:
        end = (date.fromisoformat(end) + timedelta(days=days)).isoformat()
    con.execute("UPDATE members SET frozen_until=?, end_date=? WHERE id=?", (until, end, member_id))
    log(con, f"{m['name']} frozen for {days} days", "plan")
    con.commit()
    return until


def member_balance(con: sqlite3.Connection, member_id: int) -> float:
    r = one(con, "SELECT COALESCE(SUM(amount-paid),0) b FROM invoices WHERE member_id=?", (member_id,))
    return float(r["b"]) if r else 0.0


def next_code(con: sqlite3.Connection) -> str:
    r = one(con, "SELECT COALESCE(MAX(id),0)+1 n FROM members")
    return f"GM{(int(r['n']) if r else 1) + 1000}"


def trainer_payroll(con: sqlite3.Connection, month: str) -> list[dict[str, Any]]:
    """Pay per class taught plus per personal training session, for a month (YYYY-MM), up to now."""
    out: list[dict[str, Any]] = []
    stamp = now().isoformat(timespec="minutes")
    for t in q(con, "SELECT * FROM trainers ORDER BY name"):
        c = one(con, "SELECT COUNT(*) c FROM sessions WHERE trainer_id=? AND cancelled=0 AND substr(start,1,7)=? AND start<?",
                (t["id"], month, stamp))
        a = one(con, "SELECT COUNT(*) c FROM appointments WHERE trainer_id=? AND status IN ('done','booked') AND substr(start,1,7)=? AND start<?",
                (t["id"], month, stamp))
        classes = int(c["c"]) if c else 0
        pts = int(a["c"]) if a else 0
        out.append({"trainer": t, "classes": classes, "pts": pts,
                    "pay": round(classes * t["class_rate"] + pts * t["pt_rate"], 2)})
    return out


def expire_sweep(con: sqlite3.Connection) -> None:
    """Mark members whose plan is over as expired and unpaid past-due invoices as overdue."""
    con.execute("UPDATE members SET status='expired' WHERE status='active' AND end_date<?", (today(),))
    con.execute("UPDATE invoices SET status='overdue' WHERE status IN ('open','partial') AND due<?", (today(),))
    con.commit()
