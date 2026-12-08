import os
import sys
import tempfile
from datetime import date, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_tmp = tempfile.mkdtemp()
os.environ["GYM_DB"] = os.path.join(_tmp, "t.db")

import app as gym_app  # noqa: E402
import db  # noqa: E402


@pytest.fixture()
def con():
    c = db.connect()
    yield c
    c.close()


def one_row(con, sql, args=()):
    row = db.one(con, sql, args)
    assert row is not None
    return row


def make_member(con, plan_id, **kw):
    cur = con.execute("INSERT INTO members(code,name,joined,status,pin) VALUES(?,?,?,?,?)",
                      (db.next_code(con), "Test " + str(plan_id), db.today(), "active", "9999"))
    con.commit()
    mid = cur.lastrowid
    db.assign_plan(con, mid, plan_id, pay_now=True)
    return mid


def test_checkin_allows_active_member(con):
    mid = make_member(con, 1)
    ok, _ = db.check_in(con, mid)
    assert ok


def test_checkin_refuses_expired(con):
    mid = make_member(con, 1)
    con.execute("UPDATE members SET end_date=? WHERE id=?", ((date.today() - timedelta(days=1)).isoformat(), mid))
    con.commit()
    ok, reason = db.check_in(con, mid)
    assert not ok and "expired" in reason.lower()


def test_punchcard_decrements_and_stops(con):
    mid = make_member(con, 4)
    con.execute("UPDATE members SET visits_left=1 WHERE id=?", (mid,))
    con.commit()
    assert db.check_in(con, mid)[0]
    con.execute("DELETE FROM checkins WHERE member_id=?", (mid,))
    con.commit()
    ok, reason = db.check_in(con, mid)
    assert not ok and "visits" in reason


def test_frozen_member_refused_then_end_date_extended(con):
    mid = make_member(con, 1)
    before = one_row(con, "SELECT end_date FROM members WHERE id=?", (mid,))["end_date"]
    db.freeze(con, mid, 10)
    after = one_row(con, "SELECT end_date FROM members WHERE id=?", (mid,))["end_date"]
    assert date.fromisoformat(after) - date.fromisoformat(before) == timedelta(days=10)
    assert not db.check_in(con, mid)[0]


def test_capacity_waitlist_and_promotion(con):
    a, b, c = make_member(con, 1), make_member(con, 2), make_member(con, 3)
    ct = con.execute("INSERT INTO class_types(name,duration,capacity) VALUES('T',45,2)").lastrowid
    start = (db.now() + timedelta(days=2)).isoformat(timespec="minutes")
    sid = con.execute("INSERT INTO sessions(class_type_id,trainer_id,start,capacity) VALUES(?,1,?,2)", (ct, start)).lastrowid
    con.commit()
    assert db.book_session(con, sid, a)[0] == "booked"
    assert db.book_session(con, sid, b)[0] == "booked"
    assert db.book_session(con, sid, c)[0] == "waitlist"
    assert db.book_session(con, sid, a)[0] == "error"
    assert db.cancel_booking(con, sid, a) == c
    assert one_row(con, "SELECT status FROM bookings WHERE session_id=? AND member_id=?", (sid, c))["status"] == "booked"


def test_cannot_book_past_class(con):
    a = make_member(con, 1)
    ct = con.execute("INSERT INTO class_types(name,duration,capacity) VALUES('P',45,5)").lastrowid
    sid = con.execute("INSERT INTO sessions(class_type_id,start,capacity) VALUES(?,?,5)", (ct, "2020-01-01T10:00")).lastrowid
    con.commit()
    assert db.book_session(con, sid, a)[0] == "error"


def test_partial_payment_flow(con):
    mid = make_member(con, 1)
    inv = db.create_invoice(con, mid, "Locker", 100)
    assert db.record_payment(con, inv, 40) == (True, "partial")
    assert not db.record_payment(con, inv, 70)[0]
    assert db.record_payment(con, inv, 60) == (True, "paid")
    assert db.member_balance(con, mid) == 0


def test_renew_extends_from_end_date(con):
    mid = make_member(con, 1)
    end1 = one_row(con, "SELECT end_date FROM members WHERE id=?", (mid,))["end_date"]
    db.assign_plan(con, mid, 1)
    end2 = one_row(con, "SELECT end_date FROM members WHERE id=?", (mid,))["end_date"]
    assert date.fromisoformat(end2) - date.fromisoformat(end1) == timedelta(days=30)


def test_trainer_payroll(con):
    pay = db.trainer_payroll(con, db.today()[:7])
    assert len(pay) >= 5 and all(p["pay"] >= 0 for p in pay)


def test_roles_and_pages():
    cl = gym_app.app.test_client()
    assert cl.get("/members").status_code == 302
    cl.post("/login", data={"email": "desk@ironpulse.gym", "password": "desk123"})
    assert cl.get("/members").status_code == 200
    assert cl.get("/reports").status_code == 403
    assert cl.get("/staff").status_code == 403
    cl2 = gym_app.app.test_client()
    cl2.post("/login", data={"email": "gym", "password": "4321"})
    for p in ["/", "/reports", "/staff", "/trainers", "/leads", "/billing", "/schedule", "/checkin"]:
        assert cl2.get(p).status_code == 200, p


def test_bad_login_and_portal():
    cl = gym_app.app.test_client()
    r = cl.post("/login", data={"email": "gym", "password": "nope"})
    assert b"Wrong username" in r.data
    c = db.connect()
    m = one_row(c, "SELECT code,pin FROM members WHERE status='active' LIMIT 1")
    c.close()
    r = cl.post("/portal", data={"code": m["code"], "pin": m["pin"]}, follow_redirects=True)
    assert b"Book a class" in r.data


def test_kiosk_denies_unknown_code():
    cl = gym_app.app.test_client()
    cl.post("/login", data={"email": "desk@ironpulse.gym", "password": "desk123"})
    assert b"No member" in cl.post("/checkin", data={"code": "ZZZ"}).data


def test_arabic_and_login():
    cl = gym_app.app.test_client()
    r = cl.post("/login", data={"email": "gym", "password": "4321"}, follow_redirects=True)
    assert r.status_code == 200 and b"Dashboard" in r.data
    cl.set_cookie("lang", "ar")
    r = cl.get("/members")
    assert 'dir="rtl"' in r.get_data(as_text=True) and "الأعضاء" in r.get_data(as_text=True)
    cl2 = gym_app.app.test_client()
    cl2.set_cookie("lang", "ar")
    assert "دخول الموظفين" in cl2.get("/login").get_data(as_text=True)


def test_next_class_and_month_visits(con):
    m = db.q(con, "SELECT * FROM members ORDER BY id LIMIT 1")[0]
    s = db.q(con, "SELECT * FROM sessions WHERE start >= ? AND cancelled = 0 ORDER BY start LIMIT 1", (db.now().isoformat(timespec="minutes"),))[0]
    con.execute("INSERT INTO bookings(session_id, member_id, status, created) VALUES (?,?, 'booked', ?)", (s["id"], m["id"], db.now().isoformat(timespec="minutes")))
    con.commit()
    nx = db.next_class(con, m["id"])
    assert nx is not None and nx["id"] == s["id"]
    month = db.today()[:7]
    for hour in ("08:00", "18:00"):
        con.execute("INSERT INTO checkins(member_id, ts, method, result) VALUES (?,?, 'desk', 'ok')", (m["id"], db.today() + "T" + hour))
    con.commit()
    rows = db.month_visits(con, m["id"], month)
    assert sum(r["n"] for r in rows) >= 2
    assert all(r["d"].startswith(month) for r in rows)
