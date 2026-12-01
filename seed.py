"""Demo data so the app looks alive on first run. Everything is relative to today."""
from __future__ import annotations

import random
import sqlite3
from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

import db

FIRST = ["Omar", "Youssef", "Ahmed", "Mostafa", "Karim", "Ali", "Hassan", "Tarek", "Khaled", "Mahmoud", "Ibrahim", "Adam",
         "Sara", "Nour", "Mariam", "Laila", "Hana", "Salma", "Dina", "Farah", "Yasmin", "Jana", "Rana", "Nada", "Aya",
         "Emma", "Liam", "Noah", "Mia", "Lucas", "Sofia", "Daniel", "Chloe", "Ethan", "Zoe"]
LAST = ["Hassan", "Ibrahim", "Mansour", "Fathy", "Saleh", "Nasser", "Adel", "Farouk", "Gamal", "Kamel", "Said", "Sharaf",
        "Morsy", "Helmy", "Zaki", "Ragab", "Soliman", "Hegazy", "Anwar", "Lotfy"]
SOURCES = ["Instagram", "Walk-in", "Friend referral", "Website form", "Facebook", "Flyer", "Google search"]
RNG = random.Random(2026)


def d(offset: int) -> str:
    return (date.today() + timedelta(days=offset)).isoformat()


def seed(con: sqlite3.Connection) -> None:
    if db.one(con, "SELECT 1 FROM staff LIMIT 1") is not None:
        return
    # ---- staff (demo logins are shown on the login page)
    people = [("Sakr Owner", "gym", "4321", "owner", None),
              ("Mona Manager", "manager@ironpulse.gym", "manager123", "manager", None),
              ("Hady Front Desk", "desk@ironpulse.gym", "desk123", "frontdesk", None),
              ("Coach Karim", "coach@ironpulse.gym", "coach123", "coach", 1)]
    for n, e, p, r, t in people:
        con.execute("INSERT INTO staff(name,email,password_hash,role,trainer_id) VALUES(?,?,?,?,?)",
                    (n, e, generate_password_hash(p), r, t))
    # ---- plans
    plans = [("Monthly Standard", "recurring", 450, 30, None, "Full gym floor access, locker and 2 classes a week.", "#facc15"),
             ("Quarterly Plus", "recurring", 1200, 90, None, "3 months, unlimited classes and 1 free PT session.", "#fb923c"),
             ("Annual Elite", "recurring", 4200, 365, None, "12 months, everything included plus 4 PT sessions.", "#f87171"),
             ("10-Visit Punch Card", "punchcard", 380, 120, 10, "Ten visits, valid for 4 months.", "#a3e635"),
             ("Day Pass", "dropin", 60, 1, 1, "One-off visit for travelers and first-timers.", "#fdba74"),
             ("7-Day Free Trial", "trial", 0, 7, None, "Free week to try the gym.", "#4ade80")]
    for p in plans:
        con.execute("INSERT INTO plans(name,kind,price,duration_days,visits,description,color) VALUES(?,?,?,?,?,?,?)", p)
    # ---- trainers
    trainers = [("Karim Abdel", "Strength and powerlifting", "Ten years coaching strength athletes.", 120, 250, "#facc15"),
                ("Salma Reda", "Yoga and mobility", "RYT-500 yoga teacher.", 110, 220, "#fca5a5"),
                ("Mostafa Elsayed", "HIIT and conditioning", "Former national sprinter.", 120, 240, "#f87171"),
                ("Dina Fouad", "Cycling and cardio", "Spin instructor and nutrition coach.", 100, 200, "#fde047"),
                ("Omar Tawfik", "Boxing and MMA", "Amateur boxing champion.", 130, 260, "#ef4444")]
    for t in trainers:
        con.execute("INSERT INTO trainers(name,specialty,bio,class_rate,pt_rate,color) VALUES(?,?,?,?,?,?)", t)
    # ---- class types
    ctypes = [("Power Lifting", 60, 12, "All levels", "#facc15", "Squat, bench and deadlift technique and programming."),
              ("Vinyasa Yoga", 60, 16, "Beginner", "#fca5a5", "Flowing yoga with breath work."),
              ("HIIT Burn", 45, 20, "Intermediate", "#f87171", "High intensity intervals, 45 minutes."),
              ("Spin Ride", 45, 18, "All levels", "#fde047", "Indoor cycling to music."),
              ("Boxing Basics", 60, 14, "Beginner", "#ef4444", "Pads, bag work and footwork."),
              ("Mobility Flow", 30, 16, "All levels", "#4ade80", "Stretching and recovery.")]
    for c in ctypes:
        con.execute("INSERT INTO class_types(name,duration,capacity,level,color,description) VALUES(?,?,?,?,?,?)", c)
    # ---- members
    n_members = 64
    used: set[str] = set()
    for i in range(n_members):
        while True:
            name = f"{RNG.choice(FIRST)} {RNG.choice(LAST)}"
            if name not in used:
                used.add(name)
                break
        plan_id = RNG.choices([1, 2, 3, 4, 5, 6], weights=[40, 20, 12, 12, 4, 6])[0]
        p = con.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
        age = RNG.randint(3, 700)
        joined = d(-age)
        length = int(p["duration_days"])
        start_off = -RNG.randint(0, length - 1) if i % 9 else -length - RNG.randint(3, 40)
        start = d(start_off)
        end = (date.fromisoformat(start) + timedelta(days=length - 1)).isoformat()
        visits = None if p["visits"] is None else RNG.randint(0, int(p["visits"]))
        status = "active" if end >= db.today() else "expired"
        frozen = d(RNG.randint(3, 12)) if i % 23 == 5 else None
        con.execute("""INSERT INTO members(code,name,email,phone,gender,dob,joined,status,plan_id,start_date,end_date,visits_left,pin,
                       waiver_signed,emergency,notes,frozen_until) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (f"GM{1001 + i}", name, name.lower().replace(" ", ".") + "@mail.test", f"+20 10{RNG.randint(10000000, 99999999)}",
                     RNG.choice(["Male", "Female"]), f"{RNG.randint(1975, 2006)}-{RNG.randint(1, 12):02d}-{RNG.randint(1, 28):02d}",
                     joined, status, plan_id, start, end, visits, f"{RNG.randint(1000, 9999)}",
                     joined if i % 11 else None, "Family contact +20 11" + str(RNG.randint(10000000, 99999999)),
                     RNG.choice(["", "", "Prefers morning sessions.", "Knee injury, avoid heavy squats.", "Wants to lose 8 kg."]), frozen))
    members = db.q(con, "SELECT * FROM members")
    # ---- invoices and payments across last 6 months
    for m in members:
        p = con.execute("SELECT * FROM plans WHERE id=?", (m["plan_id"],)).fetchone()
        if p["price"] <= 0:
            continue
        for k in range(RNG.randint(3, 7)):
            issued = d(-RNG.randint(1, 170) if k else int((date.fromisoformat(m["start_date"]) - date.today()).days))
            inv = db.create_invoice(con, m["id"], f"{p['name']} membership", p["price"], 7, issued)
            roll = RNG.random()
            method = RNG.choice(["cash", "card", "card", "transfer", "wallet"])
            ts = issued + "T" + f"{RNG.randint(9, 20):02d}:{RNG.randint(0, 59):02d}"
            if roll < 0.78:
                db.record_payment(con, inv, p["price"], method, ts)
            elif roll < 0.9:
                db.record_payment(con, inv, round(p["price"] / 2, 2), method, ts)
    # ---- sessions: 5 weeks, from 3 weeks ago to 2 weeks ahead
    weekly = [(0, "18:00", 1, 1), (0, "19:15", 3, 3), (1, "07:00", 4, 2), (1, "18:30", 5, 5), (2, "18:00", 1, 1), (2, "19:00", 2, 2),
              (3, "07:00", 3, 4), (3, "18:30", 4, 4), (4, "17:30", 2, 2), (4, "18:30", 5, 5), (5, "10:00", 3, 3), (5, "11:15", 4, 2),
              (6, "11:00", 2, 2), (6, "17:00", 3, 1)]
    for off in range(-21, 15):
        day = date.today() + timedelta(days=off)
        for dow, hhmm, ct, tr in weekly:
            if day.weekday() != dow:
                continue
            ctrow = con.execute("SELECT * FROM class_types WHERE id=?", (ct,)).fetchone()
            cur = con.execute("INSERT INTO sessions(class_type_id,trainer_id,start,capacity,room) VALUES(?,?,?,?,?)",
                              (ct, tr, f"{day.isoformat()}T{hhmm}", ctrow["capacity"], RNG.choice(["Studio A", "Studio B", "Main floor"])))
            sid = int(cur.lastrowid or 0)
            active = [m for m in members if m["status"] == "active" and not m["frozen_until"]]
            n = RNG.randint(ctrow["capacity"] // 2, ctrow["capacity"] + 3)
            picks = RNG.sample(active, min(n, len(active)))
            past = datetime.fromisoformat(f"{day.isoformat()}T{hhmm}") < datetime.now()
            for j, m in enumerate(picks):
                if j < ctrow["capacity"]:
                    st = ("attended" if RNG.random() < 0.85 else "noshow") if past else "booked"
                else:
                    st = "cancelled" if past else "waitlist"
                con.execute("INSERT INTO bookings(session_id,member_id,status,created) VALUES(?,?,?,?)",
                            (sid, m["id"], st, f"{(day - timedelta(days=2)).isoformat()}T09:00"))
    # ---- personal training appointments
    for k in range(26):
        m = RNG.choice(members)
        off = RNG.randint(-20, 10)
        t = RNG.randint(1, 5)
        tr = con.execute("SELECT * FROM trainers WHERE id=?", (t,)).fetchone()
        stt = f"{d(off)}T{RNG.randint(8, 19):02d}:00"
        status = "done" if off < 0 else "booked"
        con.execute("INSERT INTO appointments(member_id,trainer_id,start,duration,status,notes,price) VALUES(?,?,?,?,?,?,?)",
                    (m["id"], t, stt, 60, status, RNG.choice(["Technique review", "Fat loss plan", "Mobility assessment", "Strength test"]), tr["pt_rate"]))
    # ---- check-ins over 90 days with a peak in the evening
    for off in range(-89, 1):
        day = date.today() + timedelta(days=off)
        n = RNG.randint(22, 48) if day.weekday() not in (4,) else RNG.randint(8, 18)
        for _ in range(n):
            m = RNG.choice(members)
            hour = RNG.choices(range(6, 23), weights=[4, 6, 5, 3, 3, 3, 4, 4, 3, 4, 7, 10, 11, 9, 6, 3, 1])[0]
            ts = f"{day.isoformat()}T{hour:02d}:{RNG.randint(0, 59):02d}"
            if off == 0 and ts > db.now().isoformat(timespec="minutes"):
                continue
            ok = m["status"] == "active"
            con.execute("INSERT INTO checkins(member_id,ts,method,result,reason) VALUES(?,?,?,?,?)",
                        (m["id"], ts, RNG.choice(["qr", "qr", "pin", "desk"]), "ok" if ok else "denied", None if ok else "Plan expired"))
    # ---- measurements
    for m in members[:30]:
        w = RNG.uniform(58, 105)
        for k in range(4):
            con.execute("INSERT INTO measurements(member_id,date,weight,body_fat,chest,waist) VALUES(?,?,?,?,?,?)",
                        (m["id"], d(-90 + k * 30), round(w - k * RNG.uniform(0.2, 1.4), 1), round(RNG.uniform(14, 30) - k * 0.5, 1),
                         round(RNG.uniform(88, 112), 1), round(RNG.uniform(70, 98) - k * 0.6, 1)))
    # ---- leads
    stages = ["new", "contacted", "trial", "won", "lost"]
    for i in range(22):
        name = f"{RNG.choice(FIRST)} {RNG.choice(LAST)}"
        con.execute("INSERT INTO leads(name,phone,email,source,stage,assigned,created,note) VALUES(?,?,?,?,?,?,?,?)",
                    (name, f"+20 12{RNG.randint(10000000, 99999999)}", name.lower().replace(" ", "") + "@mail.test", RNG.choice(SOURCES),
                     RNG.choices(stages, weights=[6, 5, 4, 4, 3])[0], RNG.choice(["Mona", "Hady", "Karim"]), d(-RNG.randint(0, 25)),
                     RNG.choice(["Asked about annual price", "Wants evening classes", "Coming with a friend", "Needs a women-only hour"])))
    # ---- expenses
    cats = [("Rent", 5200), ("Electricity", 900), ("Salaries", 6800), ("Equipment", 1400), ("Cleaning", 600), ("Marketing", 900), ("Maintenance", 700)]
    for mo in range(6):
        for cat, base in cats:
            day = (date.today().replace(day=1) - timedelta(days=30 * mo))
            con.execute("INSERT INTO expenses(category,amount,date,note) VALUES(?,?,?,?)",
                        (cat, round(base * RNG.uniform(0.9, 1.15), 2), day.replace(day=RNG.randint(1, 27)).isoformat(), "Monthly"))
    # ---- equipment
    gear = [("Treadmill T1", "Cardio"), ("Treadmill T2", "Cardio"), ("Treadmill T3", "Cardio"), ("Rowing Machine", "Cardio"), ("Power Rack 1", "Strength"),
            ("Power Rack 2", "Strength"), ("Cable Crossover", "Strength"), ("Leg Press", "Strength"), ("Spin Bike Set", "Studio"),
            ("Dumbbell Rack", "Free weights"), ("Heavy Bag Set", "Boxing"), ("Smith Machine", "Strength")]
    for i, (n, c) in enumerate(gear):
        st = "ok" if i not in (1, 7) else ("repair" if i == 1 else "service")
        con.execute("INSERT INTO equipment(name,category,status,last_service,next_service) VALUES(?,?,?,?,?)",
                    (n, c, st, d(-RNG.randint(20, 120)), d(RNG.randint(-5, 60))))
    # ---- announcements and activity
    for t, b in [("Ramadan opening hours", "Gym opens 9 PM to 3 AM during Ramadan."), ("New Boxing Basics class", "Starts Tuesday 18:30 with Coach Omar."),
                 ("Locker clean-up", "Please empty day lockers by Friday.")]:
        con.execute("INSERT INTO announcements(title,body,created,author) VALUES(?,?,?,?)", (t, b, d(-RNG.randint(0, 10)), "Mona Manager"))
    db.expire_sweep(con)
    db.log(con, "Demo data loaded", "info")
    con.commit()
