"""SQLite database: users, sessions, trips, expenses."""
import sqlite3, hashlib, os, json, secrets, time
from collections import Counter
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "travelmind.db")

def conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init():
    with conn() as c:
        c.executescript("""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, salt TEXT, pw TEXT, created REAL);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS trips(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, req TEXT, result TEXT, created REAL);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, trip_id INTEGER, user_id INTEGER, category TEXT, amount REAL, note TEXT, created REAL);
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, trip_id INTEGER, user_id INTEGER, kind TEXT, title TEXT, detail TEXT, amount REAL, created REAL);
CREATE TABLE IF NOT EXISTS otps(email TEXT PRIMARY KEY, code TEXT, name TEXT, salt TEXT, pw TEXT, expires REAL, tries INTEGER);""")
        for q in ["ALTER TABLE expenses ADD COLUMN booking_id INTEGER", "ALTER TABLE expenses ADD COLUMN paid_by TEXT", "ALTER TABLE trips ADD COLUMN share_token TEXT"]:
            try: c.execute(q)
            except sqlite3.OperationalError: pass

def hash_pw(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 120000).hex()

def admin_stats():
    with conn() as c:
        one = lambda q: c.execute(q).fetchone()[0]
        top = Counter(json.loads(r[0])["destination"] for r in c.execute("SELECT result FROM trips"))
        return {"users": one("SELECT COUNT(*) FROM users"), "trips": one("SELECT COUNT(*) FROM trips"), "bookings": one("SELECT COUNT(*) FROM bookings"),
                "value": one("SELECT COALESCE(SUM(amount),0) FROM bookings"), "top": top.most_common(6),
                "kinds": [dict(r) for r in c.execute("SELECT kind, COUNT(*) AS count, SUM(amount) AS value FROM bookings GROUP BY kind")],
                "daily": [[r[0], r[1]] for r in c.execute("SELECT date(created,'unixepoch'), COUNT(*) FROM trips GROUP BY 1 ORDER BY 1 DESC LIMIT 7")],
                "recent": [dict(r) for r in c.execute("SELECT u.name, u.email, u.created, (SELECT COUNT(*) FROM trips t WHERE t.user_id=u.id) AS trips FROM users u ORDER BY u.created DESC LIMIT 10")]}

def cancel_booking(uid, bid):
    with conn() as c:
        if not c.execute("SELECT 1 FROM bookings WHERE id=? AND user_id=?", (bid, uid)).fetchone(): return False
        c.execute("DELETE FROM expenses WHERE booking_id=? AND user_id=?", (bid, uid)); c.execute("DELETE FROM bookings WHERE id=?", (bid,)); return True

def make_share(uid, tid):
    with conn() as c:
        r = c.execute("SELECT share_token FROM trips WHERE id=? AND user_id=?", (tid, uid)).fetchone()
        if not r: return None
        tok = r[0] or secrets.token_urlsafe(9)
        c.execute("UPDATE trips SET share_token=? WHERE id=?", (tok, tid)); return tok

def shared(tok):
    with conn() as c:
        r = c.execute("SELECT t.req, t.result, u.name FROM trips t JOIN users u ON u.id=t.user_id WHERE t.share_token=?", (tok,)).fetchone()
    return {"req": json.loads(r[0]), "result": json.loads(r[1]), "owner": r[2]} if r else None

def save_otp(email, name, salt, pw, code):
    with conn() as c: c.execute("INSERT OR REPLACE INTO otps VALUES(?,?,?,?,?,?,0)", (email, code, name, salt, pw, time.time() + 600))

def pop_otp(email, code):
    with conn() as c:
        r = c.execute("SELECT * FROM otps WHERE email=?", (email,)).fetchone()
        if not r or r["expires"] < time.time() or r["tries"] >= 5: return None
        if r["code"] != code:
            c.execute("UPDATE otps SET tries=tries+1 WHERE email=?", (email,)); return None
        c.execute("DELETE FROM otps WHERE email=?", (email,)); return dict(r)
