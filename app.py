"""IronPulse Gym System. Run:  python app.py   - it opens in its own window."""
from __future__ import annotations

import os
import sys
import sqlite3
from datetime import date, datetime, timedelta
from functools import wraps
from typing import Any, Callable, Optional

from flask import Flask, Response, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

import db
import seed
import i18n

ROLES = {
    "owner": {"*"},
    "manager": {"dashboard", "members", "plans", "schedule", "appointments", "checkin", "billing", "leads", "trainers",
                "expenses", "reports", "equipment", "announcements"},
    "frontdesk": {"dashboard", "members", "schedule", "appointments", "checkin", "billing", "leads", "equipment", "announcements"},
    "coach": {"dashboard", "members", "schedule", "appointments", "checkin", "announcements"},
}
NAV = [("dashboard", "Dashboard", "/"), ("members", "Members", "/members"), ("schedule", "Classes", "/schedule"),
       ("appointments", "Personal training", "/appointments"), ("checkin", "Check-in desk", "/checkin"),
       ("billing", "Billing", "/billing"), ("leads", "Leads", "/leads"), ("plans", "Plans", "/plans"),
       ("trainers", "Trainers and payroll", "/trainers"), ("expenses", "Expenses", "/expenses"),
       ("reports", "Reports", "/reports"), ("equipment", "Equipment", "/equipment"),
       ("announcements", "News", "/announcements"), ("staff", "Staff", "/staff")]
STAGES = [("new", "New"), ("contacted", "Contacted"), ("trial", "Trial booked"), ("won", "Joined"), ("lost", "Lost")]

if getattr(sys, "frozen", False):
    # Packaged exe (PyInstaller): templates and static files live in its temp folder.
    app = Flask(__name__, template_folder=os.path.join(getattr(sys, "_MEIPASS"), "templates"),
                static_folder=os.path.join(getattr(sys, "_MEIPASS"), "static"))
else:
    app = Flask(__name__)
app.secret_key = os.environ.get("GYM_SECRET", "ironpulse-demo-secret")


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = db.connect()
    return g.db


@app.teardown_appcontext
def close_db(_e: Optional[BaseException]) -> None:
    con = g.pop("db", None)
    if con is not None:
        con.close()


def allowed(role: str, page: str) -> bool:
    perms = ROLES.get(role, set())
    return "*" in perms or page in perms


def need(page: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def deco(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def wrapper(*a: Any, **kw: Any) -> Any:
            if "staff_id" not in session:
                return redirect(url_for("login", next=request.path))
            if not allowed(session.get("role", ""), page):
                return render_template("denied.html"), 403
            return fn(*a, **kw)
        return wrapper
    return deco


@app.template_filter("money")
def money(v: Any) -> str:
    return f"{float(v or 0):,.0f} EGP" if float(v or 0) == int(float(v or 0)) else f"{float(v or 0):,.2f} EGP"


@app.template_filter("dt")
def fmt_dt(v: Optional[str]) -> str:
    if not v:
        return ""
    try:
        return datetime.fromisoformat(v).strftime("%a %d %b, %H:%M") if "T" in v else date.fromisoformat(v).strftime("%d %b %Y")
    except ValueError:
        return v


@app.template_filter("hm")
def fmt_hm(v: str) -> str:
    return v[11:16]


@app.context_processor
def inject() -> dict[str, Any]:
    role = session.get("role", "")
    return {"nav": [n for n in NAV if allowed(role, n[0]) or (n[0] == "staff" and role == "owner")],
            "me": session.get("name"), "role": role, "today": db.today(), "STAGES": STAGES}


@app.route("/lang/<code>")
def set_lang(code: str) -> Any:
    resp = redirect(request.referrer or url_for("login"))
    resp.set_cookie("lang", "ar" if code == "ar" else "en", max_age=60 * 60 * 24 * 365)
    return resp


SWITCH = ('<div class="langsw noprint"><a href="/lang/en">English</a><a href="/lang/ar">العربية</a></div>')


@app.after_request
def translate(resp: Response) -> Response:
    if resp.mimetype != "text/html" or resp.direct_passthrough:
        return resp
    html = resp.get_data(as_text=True).replace("</body>", SWITCH + "</body>", 1)
    if request.cookies.get("lang") == "ar":
        html = i18n.translate_html(html)
    resp.set_data(html)
    return resp


@app.before_request
def sweep() -> None:
    if request.endpoint not in ("static",) and request.method == "GET" and request.path == "/":
        db.expire_sweep(get_db())


def init_app() -> None:
    con = db.connect()
    db.init_db(con)
    seed.seed(con)
    con.close()


# ---------------------------------------------------------------- auth
@app.route("/login", methods=["GET", "POST"])
def login() -> Any:
    if request.method == "POST":
        con = get_db()
        s = db.one(con, "SELECT * FROM staff WHERE email=?", (request.form.get("email", "").strip().lower(),))
        if s is not None and check_password_hash(s["password_hash"], request.form.get("password", "")):
            session.clear()
            session.update(staff_id=s["id"], name=s["name"], role=s["role"], trainer_id=s["trainer_id"])
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Wrong username or password", "bad")
    return render_template("login.html")


@app.route("/logout")
def logout() -> Any:
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------- dashboard
def month_start(offset: int = 0) -> date:
    d = date.today().replace(day=1)
    for _ in range(abs(offset)):
        d = (d - timedelta(days=1)).replace(day=1) if offset < 0 else (d + timedelta(days=32)).replace(day=1)
    return d


@app.route("/")
@need("dashboard")
def dashboard() -> Any:
    con = get_db()
    t = db.today()
    ms = month_start().isoformat()
    k: dict[str, Any] = {}
    r = db.one(con, "SELECT COUNT(*) c FROM members WHERE status='active' AND (end_date>=? OR end_date IS NULL)", (t,))
    k["active"] = r["c"] if r else 0
    r = db.one(con, "SELECT COUNT(*) c FROM checkins WHERE result='ok' AND substr(ts,1,10)=?", (t,))
    k["today"] = r["c"] if r else 0
    r = db.one(con, "SELECT COALESCE(SUM(amount),0) s FROM payments WHERE substr(ts,1,10)>=?", (ms,))
    k["revenue"] = r["s"] if r else 0
    r = db.one(con, "SELECT COALESCE(SUM(amount-paid),0) s, COUNT(*) c FROM invoices WHERE status IN ('open','partial','overdue')")
    k["due"], k["due_n"] = (r["s"], r["c"]) if r else (0, 0)
    r = db.one(con, "SELECT COUNT(*) c FROM members WHERE substr(joined,1,10)>=?", (ms,))
    k["new"] = r["c"] if r else 0
    expiring = db.q(con, "SELECT * FROM members WHERE status='active' AND end_date BETWEEN ? AND ? ORDER BY end_date LIMIT 8",
                    (t, (date.today() + timedelta(days=7)).isoformat()))
    classes = db.q(con, """SELECT s.*, c.name cname, c.color, tr.name tname FROM sessions s JOIN class_types c ON c.id=s.class_type_id
                           LEFT JOIN trainers tr ON tr.id=s.trainer_id WHERE substr(s.start,1,10)=? AND s.cancelled=0 ORDER BY s.start""", (t,))
    classes_x = [{"s": s, "n": db.booked_count(con, s["id"])} for s in classes]
    act = db.q(con, "SELECT * FROM activity ORDER BY id DESC LIMIT 9")
    days = []
    for off in range(-13, 1):
        day = (date.today() + timedelta(days=off)).isoformat()
        c = db.one(con, "SELECT COUNT(*) c FROM checkins WHERE result='ok' AND substr(ts,1,10)=?", (day,))
        days.append((day[8:], c["c"] if c else 0))
    news = db.q(con, "SELECT * FROM announcements ORDER BY created DESC, id DESC LIMIT 3")
    busy = db.q(con, "SELECT substr(ts,12,2) h, COUNT(*) c FROM checkins WHERE result='ok' AND substr(ts,1,10)=? GROUP BY h", (t,))
    inside = db.one(con, "SELECT COUNT(DISTINCT member_id) c FROM checkins WHERE result='ok' AND ts>=?",
                    ((db.now() - timedelta(minutes=90)).isoformat(timespec="minutes"),))
    return render_template("dashboard.html", k=k, expiring=expiring, classes=classes_x, act=act, days=days, news=news,
                           inside=inside["c"] if inside else 0, busy=busy)


# ---------------------------------------------------------------- members
@app.route("/members")
@need("members")
def members() -> Any:
    con = get_db()
    qs = request.args.get("q", "").strip()
    st = request.args.get("status", "")
    sql = "SELECT m.*, p.name pname, p.color pcolor FROM members m LEFT JOIN plans p ON p.id=m.plan_id WHERE 1=1"
    args: list[Any] = []
    if qs:
        sql += " AND (m.name LIKE ? OR m.code LIKE ? OR m.phone LIKE ? OR m.email LIKE ?)"
        args += [f"%{qs}%"] * 4
    if st == "active":
        sql += " AND m.status='active' AND (m.frozen_until IS NULL OR m.frozen_until<?)"
        args.append(db.today())
    elif st == "frozen":
        sql += " AND m.frozen_until>=?"
        args.append(db.today())
    elif st in ("expired", "banned"):
        sql += " AND m.status=?"
        args.append(st)
    elif st == "expiring":
        sql += " AND m.status='active' AND m.end_date BETWEEN ? AND ?"
        args += [db.today(), (date.today() + timedelta(days=14)).isoformat()]
    rows = db.q(con, sql + " ORDER BY m.name", tuple(args))
    data = [{"m": m, "bal": db.member_balance(con, m["id"])} for m in rows]
    return render_template("members.html", rows=data, qs=qs, st=st, plans=db.q(con, "SELECT * FROM plans WHERE active=1"))


@app.route("/members/new", methods=["GET", "POST"])
@need("members")
def member_new() -> Any:
    con = get_db()
    plans = db.q(con, "SELECT * FROM plans WHERE active=1")
    if request.method == "POST":
        f = request.form
        name = f.get("name", "").strip()
        if not name:
            flash("Name is required", "bad")
            return render_template("member_form.html", plans=plans, m=None)
        code = db.next_code(con)
        cur = con.execute("""INSERT INTO members(code,name,email,phone,gender,dob,joined,status,pin,emergency,notes,waiver_signed)
                             VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                          (code, name, f.get("email"), f.get("phone"), f.get("gender"), f.get("dob"), db.today(), "active",
                           str(1000 + int(code[2:]) * 7 % 9000), f.get("emergency"), f.get("notes"),
                           db.today() if f.get("waiver") else None))
        mid = int(cur.lastrowid or 0)
        con.commit()
        if f.get("plan_id"):
            db.assign_plan(con, mid, int(f["plan_id"]), pay_now=bool(f.get("paid")), method=f.get("method", "cash"))
        flash(f"Member {name} created ({code})", "ok")
        return redirect(url_for("member", mid=mid))
    return render_template("member_form.html", plans=plans, m=None)


@app.route("/members/<int:mid>", methods=["GET", "POST"])
@need("members")
def member(mid: int) -> Any:
    con = get_db()
    m = db.one(con, "SELECT m.*, p.name pname, p.kind pkind, p.color pcolor FROM members m LEFT JOIN plans p ON p.id=m.plan_id WHERE m.id=?", (mid,))
    if m is None:
        abort(404)
    if request.method == "POST":
        act = request.form.get("action")
        if act == "renew" and request.form.get("plan_id"):
            db.assign_plan(con, mid, int(request.form["plan_id"]), pay_now=bool(request.form.get("paid")), method=request.form.get("method", "cash"))
            flash("Plan updated and invoice created", "ok")
        elif act == "freeze":
            until = db.freeze(con, mid, max(1, min(90, int(request.form.get("days", "14") or 14))))
            flash("Membership frozen until " + until, "ok")
        elif act == "unfreeze":
            con.execute("UPDATE members SET frozen_until=NULL WHERE id=?", (mid,))
            con.commit()
            flash("Membership unfrozen", "ok")
        elif act == "ban":
            con.execute("UPDATE members SET status='banned' WHERE id=?", (mid,))
            con.commit()
            flash("Member suspended", "bad")
        elif act == "reinstate":
            con.execute("UPDATE members SET status='active' WHERE id=?", (mid,))
            con.commit()
            flash("Member reinstated", "ok")
        elif act == "waiver":
            con.execute("UPDATE members SET waiver_signed=? WHERE id=?", (db.today(), mid))
            con.commit()
            flash("Waiver signed and stored", "ok")
        elif act == "measure":
            try:
                con.execute("INSERT INTO measurements(member_id,date,weight,body_fat,chest,waist) VALUES(?,?,?,?,?,?)",
                            (mid, db.today(), float(request.form["weight"]), float(request.form.get("body_fat") or 0),
                             float(request.form.get("chest") or 0), float(request.form.get("waist") or 0)))
                con.commit()
                flash("Measurements saved", "ok")
            except (ValueError, KeyError):
                flash("Enter a valid weight", "bad")
        elif act == "note":
            con.execute("UPDATE members SET notes=? WHERE id=?", (request.form.get("notes", ""), mid))
            con.commit()
            flash("Notes saved", "ok")
        return redirect(url_for("member", mid=mid))
    ok, reason = db.membership_state(m)
    ctx = dict(
        m=m, ok=ok, reason=reason, plans=db.q(con, "SELECT * FROM plans WHERE active=1"),
        checkins=db.q(con, "SELECT * FROM checkins WHERE member_id=? ORDER BY ts DESC LIMIT 12", (mid,)),
        bookings=db.q(con, """SELECT b.status, s.id sid, s.start, c.name cname, c.color FROM bookings b JOIN sessions s ON s.id=b.session_id
                              JOIN class_types c ON c.id=s.class_type_id WHERE b.member_id=? ORDER BY s.start DESC LIMIT 10""", (mid,)),
        invoices=db.q(con, "SELECT * FROM invoices WHERE member_id=? ORDER BY issued DESC, id DESC", (mid,)),
        meas=db.q(con, "SELECT * FROM measurements WHERE member_id=? ORDER BY date", (mid,)),
        bal=db.member_balance(con, mid),
        visits30=db.one(con, "SELECT COUNT(*) c FROM checkins WHERE member_id=? AND result='ok' AND ts>=?",
                        (mid, (date.today() - timedelta(days=30)).isoformat())),
        appts=db.q(con, "SELECT a.*, t.name tname FROM appointments a JOIN trainers t ON t.id=a.trainer_id WHERE a.member_id=? ORDER BY a.start DESC LIMIT 5", (mid,)),
    )
    return render_template("member.html", **ctx)


@app.route("/members/<int:mid>/card")
@need("members")
def member_card(mid: int) -> Any:
    m = db.one(get_db(), "SELECT m.*, p.name pname FROM members m LEFT JOIN plans p ON p.id=m.plan_id WHERE m.id=?", (mid,))
    if m is None:
        abort(404)
    return render_template("card.html", m=m)


# ---------------------------------------------------------------- plans
@app.route("/plans", methods=["GET", "POST"])
@need("plans")
def plans() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        try:
            con.execute("INSERT INTO plans(name,kind,price,duration_days,visits,description,color) VALUES(?,?,?,?,?,?,?)",
                        (f["name"], f["kind"], float(f["price"]), int(f["duration"]), int(f["visits"]) if f.get("visits") else None,
                         f.get("description", ""), "#facc15"))
            con.commit()
            flash("Plan added", "ok")
        except (ValueError, KeyError):
            flash("Check the plan fields", "bad")
        return redirect(url_for("plans"))
    rows = db.q(con, """SELECT p.*, (SELECT COUNT(*) FROM members m WHERE m.plan_id=p.id AND m.status='active') n FROM plans p ORDER BY p.price""")
    return render_template("plans.html", rows=rows)


@app.route("/plans/<int:pid>/toggle", methods=["POST"])
@need("plans")
def plan_toggle(pid: int) -> Any:
    con = get_db()
    con.execute("UPDATE plans SET active=1-active WHERE id=?", (pid,))
    con.commit()
    return redirect(url_for("plans"))


# ---------------------------------------------------------------- schedule
@app.route("/schedule")
@need("schedule")
def schedule() -> Any:
    con = get_db()
    try:
        base = date.fromisoformat(request.args.get("week", ""))
    except ValueError:
        base = date.today()
    monday = base - timedelta(days=base.weekday())
    days = []
    tid = session.get("trainer_id") if request.args.get("mine") and session.get("trainer_id") else None
    for i in range(7):
        day = monday + timedelta(days=i)
        rows = db.q(con, """SELECT s.*, c.name cname, c.color, c.level, tr.name tname FROM sessions s JOIN class_types c ON c.id=s.class_type_id
                            LEFT JOIN trainers tr ON tr.id=s.trainer_id WHERE substr(s.start,1,10)=? ORDER BY s.start""", (day.isoformat(),))
        items = [{"s": s, "n": db.booked_count(con, s["id"])} for s in rows if tid is None or s["trainer_id"] == tid]
        days.append((day, items))
    return render_template("schedule.html", days=days, monday=monday, prev=(monday - timedelta(days=7)).isoformat(),
                           nxt=(monday + timedelta(days=7)).isoformat(), ctypes=db.q(con, "SELECT * FROM class_types"),
                           trainers=db.q(con, "SELECT * FROM trainers"), mine=bool(tid))


@app.route("/sessions/new", methods=["POST"])
@need("schedule")
def session_new() -> Any:
    con = get_db()
    f = request.form
    ct = db.one(con, "SELECT * FROM class_types WHERE id=?", (f.get("class_type_id"),))
    if ct is None or not f.get("date") or not f.get("time"):
        flash("Pick a class, date and time", "bad")
        return redirect(url_for("schedule"))
    repeat = max(1, min(12, int(f.get("repeat") or 1)))
    for i in range(repeat):
        day = date.fromisoformat(f["date"]) + timedelta(days=7 * i)
        con.execute("INSERT INTO sessions(class_type_id,trainer_id,start,capacity,room) VALUES(?,?,?,?,?)",
                    (ct["id"], f.get("trainer_id") or None, f"{day.isoformat()}T{f['time']}", int(f.get("capacity") or ct["capacity"]), f.get("room") or "Studio A"))
    con.commit()
    flash(f"{repeat} session(s) scheduled", "ok")
    return redirect(url_for("schedule", week=f["date"]))


@app.route("/sessions/<int:sid>", methods=["GET", "POST"])
@need("schedule")
def session_view(sid: int) -> Any:
    con = get_db()
    s = db.one(con, """SELECT s.*, c.name cname, c.color, c.description, tr.name tname FROM sessions s JOIN class_types c ON c.id=s.class_type_id
                       LEFT JOIN trainers tr ON tr.id=s.trainer_id WHERE s.id=?""", (sid,))
    if s is None:
        abort(404)
    if request.method == "POST":
        act = request.form.get("action")
        mid = int(request.form.get("member_id") or 0)
        if act == "book":
            st, msg = db.book_session(con, sid, mid)
            flash(msg, "bad" if st == "error" else "ok")
        elif act == "cancel_booking":
            p = db.cancel_booking(con, sid, mid)
            flash("Booking cancelled" + (" and the first person on the waitlist got the spot" if p else ""), "ok")
        elif act == "attend":
            con.execute("UPDATE bookings SET status='attended' WHERE session_id=? AND member_id=?", (sid, mid))
            con.commit()
        elif act == "noshow":
            con.execute("UPDATE bookings SET status='noshow' WHERE session_id=? AND member_id=?", (sid, mid))
            con.commit()
        elif act == "cancel_class":
            con.execute("UPDATE sessions SET cancelled=1 WHERE id=?", (sid,))
            db.log(con, f"Class {s['cname']} on {s['start'][:10]} cancelled", "booking")
            con.commit()
            flash("Class cancelled. Booked members will see it in their portal.", "ok")
        return redirect(url_for("session_view", sid=sid))
    roster = db.q(con, "SELECT b.*, m.name, m.code FROM bookings b JOIN members m ON m.id=b.member_id WHERE b.session_id=? AND b.status!='cancelled' ORDER BY b.status, b.created", (sid,))
    eligible = db.q(con, "SELECT id,name,code FROM members WHERE status='active' ORDER BY name")
    return render_template("session.html", s=s, roster=roster, eligible=eligible, n=db.booked_count(con, sid),
                           past=datetime.fromisoformat(s["start"]) < db.now())


# ---------------------------------------------------------------- appointments
@app.route("/appointments", methods=["GET", "POST"])
@need("appointments")
def appointments() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        act = f.get("action", "book")
        if act == "book":
            tr = db.one(con, "SELECT * FROM trainers WHERE id=?", (f.get("trainer_id"),))
            start = f"{f.get('date', '')}T{f.get('time', '')}"
            try:
                datetime.fromisoformat(start)
            except ValueError:
                flash("Pick a valid date and time", "bad")
                return redirect(url_for("appointments"))
            clash = db.one(con, "SELECT id FROM appointments WHERE trainer_id=? AND start=? AND status='booked'", (f.get("trainer_id"), start))
            if tr is None or not f.get("member_id"):
                flash("Pick a member and a trainer", "bad")
            elif clash is not None:
                flash("That coach already has a session at this time", "bad")
            else:
                con.execute("INSERT INTO appointments(member_id,trainer_id,start,duration,status,notes,price) VALUES(?,?,?,?,?,?,?)",
                            (f["member_id"], tr["id"], start, int(f.get("duration") or 60), "booked", f.get("notes", ""), tr["pt_rate"]))
                con.commit()
                flash("Personal training session booked", "ok")
        elif act in ("done", "cancelled", "noshow"):
            con.execute("UPDATE appointments SET status=? WHERE id=?", (act, f.get("id")))
            con.commit()
        return redirect(url_for("appointments"))
    rows = db.q(con, """SELECT a.*, m.name mname, t.name tname, t.color FROM appointments a JOIN members m ON m.id=a.member_id
                        JOIN trainers t ON t.id=a.trainer_id WHERE a.start>=? ORDER BY a.start""", ((date.today() - timedelta(days=2)).isoformat(),))
    return render_template("appointments.html", rows=rows, members=db.q(con, "SELECT id,name,code FROM members WHERE status='active' ORDER BY name"),
                           trainers=db.q(con, "SELECT * FROM trainers"), now=db.now().isoformat(timespec="minutes"))


# ---------------------------------------------------------------- check-in
@app.route("/checkin", methods=["GET", "POST"])
@need("checkin")
def checkin() -> Any:
    con = get_db()
    result: Optional[dict[str, Any]] = None
    if request.method == "POST":
        code = request.form.get("code", "").strip()
        m = db.one(con, "SELECT * FROM members WHERE upper(code)=upper(?) OR pin=?", (code, code)) if code else None
        if m is None:
            result = {"ok": False, "reason": "No member with that code or PIN", "m": None}
        else:
            ok, reason = db.check_in(con, m["id"], "qr" if code.upper().startswith("GM") else "pin")
            m = db.one(con, "SELECT m.*, p.name pname FROM members m LEFT JOIN plans p ON p.id=m.plan_id WHERE m.id=?", (m["id"],))
            result = {"ok": ok, "reason": reason, "m": m, "bal": db.member_balance(con, m["id"] if m else 0)}
    recent = db.q(con, "SELECT c.*, m.name, m.code FROM checkins c JOIN members m ON m.id=c.member_id ORDER BY c.ts DESC, c.id DESC LIMIT 14")
    return render_template("checkin.html", result=result, recent=recent)


# ---------------------------------------------------------------- billing
@app.route("/billing", methods=["GET", "POST"])
@need("billing")
def billing() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        act = f.get("action")
        try:
            if act == "pay":
                ok, msg = db.record_payment(con, int(f["invoice_id"]), float(f["amount"]), f.get("method", "cash"))
                flash("Payment recorded" if ok else msg, "ok" if ok else "bad")
            elif act == "invoice":
                amt = float(f["amount"])
                if amt <= 0:
                    raise ValueError
                db.create_invoice(con, int(f["member_id"]), f.get("description") or "Services", amt)
                flash("Invoice created", "ok")
        except (ValueError, KeyError):
            flash("Check the amount and member", "bad")
        return redirect(url_for("billing", status=request.args.get("status", "")))
    st = request.args.get("status", "")
    sql = "SELECT i.*, m.name mname, m.code FROM invoices i JOIN members m ON m.id=i.member_id"
    args: tuple[Any, ...] = ()
    if st in ("open", "partial", "paid", "overdue"):
        sql += " WHERE i.status=?"
        args = (st,)
    rows = db.q(con, sql + " ORDER BY i.issued DESC, i.id DESC LIMIT 150", args)
    tot = db.one(con, "SELECT COALESCE(SUM(amount),0) a, COALESCE(SUM(paid),0) p FROM invoices")
    pays = db.q(con, "SELECT p.*, m.name FROM payments p JOIN members m ON m.id=p.member_id ORDER BY p.ts DESC LIMIT 8")
    return render_template("billing.html", rows=rows, st=st, tot=tot, pays=pays,
                           members=db.q(con, "SELECT id,name,code FROM members ORDER BY name"))


@app.route("/invoice/<int:iid>")
@need("billing")
def invoice(iid: int) -> Any:
    con = get_db()
    i = db.one(con, "SELECT i.*, m.name mname, m.code, m.email, m.phone FROM invoices i JOIN members m ON m.id=i.member_id WHERE i.id=?", (iid,))
    if i is None:
        abort(404)
    return render_template("invoice.html", i=i, pays=db.q(con, "SELECT * FROM payments WHERE invoice_id=? ORDER BY ts", (iid,)))


# ---------------------------------------------------------------- leads
@app.route("/leads", methods=["GET", "POST"])
@need("leads")
def leads() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        act = f.get("action")
        if act == "add" and f.get("name", "").strip():
            con.execute("INSERT INTO leads(name,phone,email,source,stage,assigned,created,note) VALUES(?,?,?,?,?,?,?,?)",
                        (f["name"].strip(), f.get("phone"), f.get("email"), f.get("source", "Walk-in"), "new", session.get("name"), db.today(), f.get("note")))
            flash("Lead added", "ok")
        elif act == "move" and f.get("stage") in dict(STAGES):
            con.execute("UPDATE leads SET stage=? WHERE id=?", (f["stage"], f.get("id")))
        elif act == "convert":
            ld = db.one(con, "SELECT * FROM leads WHERE id=?", (f.get("id"),))
            if ld is not None and ld["member_id"] is None:
                code = db.next_code(con)
                cur = con.execute("INSERT INTO members(code,name,email,phone,joined,status,pin) VALUES(?,?,?,?,?,?,?)",
                                  (code, ld["name"], ld["email"], ld["phone"], db.today(), "active", str(1000 + int(code[2:]) * 7 % 9000)))
                mid = int(cur.lastrowid or 0)
                con.execute("UPDATE leads SET stage='won', member_id=? WHERE id=?", (mid, ld["id"]))
                con.commit()
                trial = db.one(con, "SELECT id FROM plans WHERE kind='trial'")
                if trial is not None:
                    db.assign_plan(con, mid, int(trial["id"]))
                flash(f"{ld['name']} is now a member ({code}) on the free trial", "ok")
                return redirect(url_for("member", mid=mid))
        con.commit()
        return redirect(url_for("leads"))
    rows = db.q(con, "SELECT * FROM leads ORDER BY created DESC, id DESC")
    cols = {k: [r for r in rows if r["stage"] == k] for k, _ in STAGES}
    src = db.q(con, "SELECT source, COUNT(*) c, SUM(stage='won') w FROM leads GROUP BY source ORDER BY c DESC")
    return render_template("leads.html", cols=cols, src=src, total=len(rows))


# ---------------------------------------------------------------- trainers, expenses
@app.route("/trainers")
@need("trainers")
def trainers() -> Any:
    con = get_db()
    month = request.args.get("month", db.today()[:7])
    pay = db.trainer_payroll(con, month)
    return render_template("trainers.html", pay=pay, month=month, total=sum(p["pay"] for p in pay))


@app.route("/expenses", methods=["GET", "POST"])
@need("expenses")
def expenses() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        try:
            con.execute("INSERT INTO expenses(category,amount,date,note) VALUES(?,?,?,?)",
                        (f["category"], float(f["amount"]), f.get("date") or db.today(), f.get("note", "")))
            con.commit()
            flash("Expense recorded", "ok")
        except (ValueError, KeyError):
            flash("Enter a valid amount", "bad")
        return redirect(url_for("expenses"))
    rows = db.q(con, "SELECT * FROM expenses ORDER BY date DESC, id DESC LIMIT 60")
    by_cat = db.q(con, "SELECT category, SUM(amount) s FROM expenses WHERE date>=? GROUP BY category ORDER BY s DESC", (month_start().isoformat(),))
    return render_template("expenses.html", rows=rows, by_cat=by_cat)


# ---------------------------------------------------------------- reports
@app.route("/reports")
@need("reports")
def reports() -> Any:
    con = get_db()
    months = [month_start(-i) for i in range(5, -1, -1)]
    rev, exp, newm = [], [], []
    for ms in months:
        nxt = (ms + timedelta(days=32)).replace(day=1)
        a, b = ms.isoformat(), nxt.isoformat()
        r = db.one(con, "SELECT COALESCE(SUM(amount),0) s FROM payments WHERE substr(ts,1,10)>=? AND substr(ts,1,10)<?", (a, b))
        e = db.one(con, "SELECT COALESCE(SUM(amount),0) s FROM expenses WHERE date>=? AND date<?", (a, b))
        n = db.one(con, "SELECT COUNT(*) c FROM members WHERE joined>=? AND joined<?", (a, b))
        rev.append(float(r["s"]) if r else 0.0)
        exp.append(float(e["s"]) if e else 0.0)
        newm.append(int(n["c"]) if n else 0)
    labels = [m.strftime("%b") for m in months]
    heat = [[0] * 17 for _ in range(7)]
    for r in db.q(con, "SELECT ts FROM checkins WHERE result='ok' AND ts>=?", ((date.today() - timedelta(days=89)).isoformat(),)):
        t = datetime.fromisoformat(r["ts"])
        if 6 <= t.hour <= 22:
            heat[t.weekday()][t.hour - 6] += 1
    hmax = max(max(row) for row in heat) or 1
    mix = db.q(con, "SELECT p.name, p.color, COUNT(*) c FROM members m JOIN plans p ON p.id=m.plan_id WHERE m.status='active' GROUP BY p.id ORDER BY c DESC")
    top = db.q(con, """SELECT c.name, c.color, COUNT(*) c FROM bookings b JOIN sessions s ON s.id=b.session_id JOIN class_types c ON c.id=s.class_type_id
                       WHERE b.status='attended' GROUP BY c.id ORDER BY c DESC""")
    st = db.one(con, "SELECT SUM(status='active') a, SUM(status='expired') e, COUNT(*) t FROM members")
    funnel = db.q(con, "SELECT stage, COUNT(*) c FROM leads GROUP BY stage")
    noshow = db.one(con, "SELECT SUM(status='noshow') n, COUNT(*) t FROM bookings WHERE status IN ('attended','noshow')")
    return render_template("reports.html", labels=labels, rev=rev, exp=exp, newm=newm, heat=heat, hmax=hmax, mix=mix, top=top, st=st,
                           funnel={r["stage"]: r["c"] for r in funnel}, noshow=noshow)


# ---------------------------------------------------------------- equipment, news, staff
@app.route("/equipment", methods=["GET", "POST"])
@need("equipment")
def equipment() -> Any:
    con = get_db()
    if request.method == "POST":
        f = request.form
        if f.get("status") in ("ok", "service", "repair"):
            con.execute("UPDATE equipment SET status=?, last_service=CASE WHEN ?='ok' THEN ? ELSE last_service END, next_service=CASE WHEN ?='ok' THEN ? ELSE next_service END WHERE id=?",
                        (f["status"], f["status"], db.today(), f["status"], (date.today() + timedelta(days=90)).isoformat(), f.get("id")))
            con.commit()
            flash("Equipment updated", "ok")
        return redirect(url_for("equipment"))
    return render_template("equipment.html", rows=db.q(con, "SELECT * FROM equipment ORDER BY category, name"))


@app.route("/announcements", methods=["GET", "POST"])
@need("announcements")
def announcements() -> Any:
    con = get_db()
    if request.method == "POST":
        if session.get("role") in ("owner", "manager") and request.form.get("title"):
            con.execute("INSERT INTO announcements(title,body,created,author) VALUES(?,?,?,?)",
                        (request.form["title"], request.form.get("body", ""), db.today(), session.get("name")))
            con.commit()
            flash("Announcement posted to the member portal", "ok")
        return redirect(url_for("announcements"))
    return render_template("announcements.html", rows=db.q(con, "SELECT * FROM announcements ORDER BY created DESC, id DESC"))


@app.route("/staff")
@need("staff")
def staff() -> Any:
    return render_template("staff.html", rows=db.q(get_db(), "SELECT * FROM staff ORDER BY id"))


# ---------------------------------------------------------------- member portal
@app.route("/portal", methods=["GET", "POST"])
def portal_login() -> Any:
    if request.method == "POST":
        code, pin = request.form.get("code", "").strip().upper(), request.form.get("pin", "").strip()
        m = db.one(get_db(), "SELECT * FROM members WHERE upper(code)=? AND pin=?", (code, pin))
        if m is None:
            flash("Wrong member code or PIN", "bad")
        else:
            session["portal_id"] = m["id"]
            return redirect(url_for("portal"))
    sample = db.q(get_db(), "SELECT code, pin, name FROM members WHERE status='active' ORDER BY id LIMIT 3")
    return render_template("portal_login.html", sample=sample)


@app.route("/portal/home", methods=["GET", "POST"])
def portal() -> Any:
    mid = session.get("portal_id")
    if not mid:
        return redirect(url_for("portal_login"))
    con = get_db()
    if request.method == "POST":
        sid = int(request.form.get("session_id") or 0)
        if request.form.get("action") == "book":
            st, msg = db.book_session(con, sid, mid)
            flash(msg, "bad" if st == "error" else "ok")
        else:
            db.cancel_booking(con, sid, mid)
            flash("Booking cancelled", "ok")
        return redirect(url_for("portal"))
    m = db.one(con, "SELECT m.*, p.name pname FROM members m LEFT JOIN plans p ON p.id=m.plan_id WHERE m.id=?", (mid,))
    if m is None:
        session.pop("portal_id", None)
        return redirect(url_for("portal_login"))
    ok, reason = db.membership_state(m)
    upcoming = db.q(con, """SELECT s.*, c.name cname, c.color, tr.name tname FROM sessions s JOIN class_types c ON c.id=s.class_type_id
                            LEFT JOIN trainers tr ON tr.id=s.trainer_id WHERE s.start>=? AND s.start<? AND s.cancelled=0 ORDER BY s.start""",
                    (db.now().isoformat(timespec="minutes"), (db.now() + timedelta(days=7)).isoformat(timespec="minutes")))
    mine = {b["session_id"]: b["status"] for b in db.q(con, "SELECT * FROM bookings WHERE member_id=? AND status IN ('booked','waitlist')", (mid,))}
    items = [{"s": s, "n": db.booked_count(con, s["id"]), "mine": mine.get(s["id"])} for s in upcoming]
    return render_template("portal.html", m=m, ok=ok, reason=reason, items=items, bal=db.member_balance(con, mid),
                           invoices=db.q(con, "SELECT * FROM invoices WHERE member_id=? ORDER BY issued DESC LIMIT 6", (mid,)),
                           news=db.q(con, "SELECT * FROM announcements ORDER BY created DESC, id DESC LIMIT 3"),
                           visits=db.q(con, "SELECT * FROM checkins WHERE member_id=? AND result='ok' ORDER BY ts DESC LIMIT 6", (mid,)))


@app.route("/portal/logout")
def portal_logout() -> Any:
    session.pop("portal_id", None)
    return redirect(url_for("portal_login"))


@app.route("/health")
def health() -> Response:
    return Response("ok", mimetype="text/plain")


init_app()

if __name__ == "__main__":
    from werkzeug.serving import make_server as make_wsgi_server
    import desktop
    raise SystemExit(desktop.run("IronPulse", lambda port: make_wsgi_server("127.0.0.1", port, app, threaded=True)))
