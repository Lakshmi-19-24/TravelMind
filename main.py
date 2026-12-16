import json, time, secrets, sqlite3, os, smtplib
from typing import List
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from agents import run, parse_text, assist
from data import CITIES, ORIGINS
import db, validate
from datetime import date

db.init()
app = FastAPI(title="Travel Mind")

def me(authorization: str = Header(default="")):
    with db.conn() as c:
        r = c.execute("SELECT u.id, u.name FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=?", (authorization.replace("Bearer ", ""),)).fetchone()
    if not r: raise HTTPException(401, "Please log in again.")
    return dict(r)

class Reg(BaseModel):
    name: str = ""
    email: str
    password: str = Field(min_length=6)
class Login(BaseModel):
    email: str
    password: str
class Trip(BaseModel):
    origin: str
    destination: str
    start_date: str
    days: int = Field(ge=2, le=10)
    travellers: int = Field(ge=1, le=10)
    budget: int = Field(ge=3000)
    interests: List[str] = []
    mode_pref: str = "any"
    stay_pref: str = "any"
class Save(BaseModel):
    title: str
    req: dict
    result: dict
class Exp(BaseModel):
    category: str
    amount: float = Field(gt=0)
    note: str = ""
    paid_by: str = "Me"
class Book(BaseModel):
    kind: str
    title: str
    detail: str = ""
    amount: float = Field(gt=0)
class Chat(BaseModel):
    message: str
    result: dict | None = None
    req: dict | None = None
class Q(BaseModel): text: str

def session(c, uid):
    t = secrets.token_urlsafe(32); c.execute("INSERT INTO sessions VALUES(?,?,?)", (t, uid, time.time())); return t

def new_user(c, name, email, salt, pw):
    cur = c.execute("INSERT INTO users(name,email,salt,pw,created) VALUES(?,?,?,?,?)", (name, email, salt, pw, time.time()))
    return {"token": session(c, cur.lastrowid), "name": name}

class Verify(BaseModel):
    email: str
    code: str

@app.post("/api/register")
def register(r: Reg):
    email = r.email.lower().strip(); name = r.name.strip() or email.split("@")[0]
    err = validate.check_email(email)
    if err: raise HTTPException(400, err)
    with db.conn() as c:
        if c.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone(): raise HTTPException(400, "This email is already registered. Please log in.")
    salt = secrets.token_hex(16); pw = db.hash_pw(r.password, salt)
    if validate.smtp_ready():  # real inbox verification
        code = f"{secrets.randbelow(10**6):06d}"; db.save_otp(email, name, salt, pw, code)
        try: validate.send_otp(email, code, name)
        except smtplib.SMTPRecipientsRefused: raise HTTPException(400, "This email address does not exist. Please use your real email.")
        except smtplib.SMTPAuthenticationError: raise HTTPException(400, "The server's email login failed. Check SMTP_USER and SMTP_PASS in the .env file (use a Gmail App Password).")
        except Exception as ex:
            print("EMAIL ERROR:", repr(ex))
            raise HTTPException(400, f"Could not send the verification email ({type(ex).__name__}: {str(ex)[:120]}). Check your internet connection and that the sender Gmail settings in .env are correct.")
        return {"otp": True}
    if os.getenv("ALLOW_UNVERIFIED") == "1":  # testing only
        with db.conn() as c: return new_user(c, name, email, salt, pw)
    raise HTTPException(400, "Email verification is not set up on this server, so new accounts cannot be created yet. Add SMTP_USER and SMTP_PASS to the .env file and restart.")

class Forgot(BaseModel):
    email: str
class Reset(BaseModel):
    email: str
    code: str
    password: str = Field(min_length=6)

@app.post("/api/forgot")
def forgot(f: Forgot):
    email = f.email.lower().strip()
    if not validate.smtp_ready(): raise HTTPException(400, "Email service is not set up on this server, so passwords cannot be reset by email yet.")
    with db.conn() as c: u = c.execute("SELECT name FROM users WHERE email=?", (email,)).fetchone()
    if u:  # same reply whether or not the email exists, so nobody can probe which emails are registered
        code = f"{secrets.randbelow(10**6):06d}"; db.save_otp(email, u["name"], "", "", code)
        try: validate.send_otp(email, code, u["name"], reset=True)
        except Exception as ex:
            print("EMAIL ERROR:", repr(ex)); raise HTTPException(400, "Could not send the reset email. Please try again in a moment.")
    return {"ok": True}

@app.post("/api/reset")
def reset(r: Reset):
    email = r.email.lower().strip(); row = db.pop_otp(email, r.code.strip())
    if not row or row["pw"]: raise HTTPException(400, "Wrong or expired code. Please try again.")
    salt = secrets.token_hex(16)
    with db.conn() as c:
        c.execute("UPDATE users SET salt=?, pw=? WHERE email=?", (salt, db.hash_pw(r.password, salt), email))
        c.execute("DELETE FROM sessions WHERE user_id=(SELECT id FROM users WHERE email=?)", (email,))
    return {"ok": True}

@app.post("/api/verify")
def verify(v: Verify):
    row = db.pop_otp(v.email.lower().strip(), v.code.strip())
    if not row or not row["pw"]: raise HTTPException(400, "Wrong or expired code. Please try again.")
    with db.conn() as c: return new_user(c, row["name"], row["email"], row["salt"], row["pw"])

@app.post("/api/login")
def login(r: Login):
    with db.conn() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (r.email.lower().strip(),)).fetchone()
        if not u or db.hash_pw(r.password, u["salt"]) != u["pw"]: raise HTTPException(400, "Wrong email or password.")
        return {"token": session(c, u["id"]), "name": u["name"]}

@app.get("/api/options")
def options(): return {"destinations": [c["name"] for c in CITIES.values()], "origins": [o.title() for o in ORIGINS]}

@app.post("/api/plan")
def plan(t: Trip, u=Depends(me)):
    try: sd = date.fromisoformat(t.start_date)
    except ValueError: raise HTTPException(400, "Please enter a valid start date.")
    if sd < date.today(): raise HTTPException(400, "That start date is in the past. Please choose today or a future date.")
    try: return run(t.model_dump())
    except ValueError as e: raise HTTPException(400, str(e))

@app.post("/api/parse")
def parse(q: Q, u=Depends(me)): return parse_text(q.text)

@app.post("/api/trips")
def save_trip(s: Save, u=Depends(me)):
    with db.conn() as c:
        cur = c.execute("INSERT INTO trips(user_id,title,req,result,created) VALUES(?,?,?,?,?)", (u["id"], s.title, json.dumps(s.req), json.dumps(s.result), time.time()))
        return {"id": cur.lastrowid}

@app.get("/api/trips")
def list_trips(u=Depends(me)):
    with db.conn() as c:
        rows = c.execute("SELECT t.*, COALESCE((SELECT SUM(amount) FROM expenses e WHERE e.trip_id=t.id),0) AS spent FROM trips t WHERE user_id=? ORDER BY created DESC", (u["id"],)).fetchall()
    out = []
    for r in rows:
        res, req = json.loads(r["result"]), json.loads(r["req"])
        first = next((i["name"] for d in res["days"] for i in d["items"]), res["destination"])
        out.append({"id": r["id"], "title": r["title"], "destination": res["destination"], "first": first, "start_date": req.get("start_date", ""), "days": req["days"], "travellers": req["travellers"], "total": res["total"], "budget": res["budget"], "spent": r["spent"]})
    return out

@app.get("/api/trips/{tid}")
def get_trip(tid: int, u=Depends(me)):
    with db.conn() as c:
        r = c.execute("SELECT * FROM trips WHERE id=? AND user_id=?", (tid, u["id"])).fetchone()
        if not r: raise HTTPException(404, "Trip not found.")
        ex = [dict(e) for e in c.execute("SELECT id,category,amount,note,paid_by FROM expenses WHERE trip_id=? ORDER BY created DESC", (tid,))]
        bk = [dict(b) for b in c.execute("SELECT id,kind,title,detail,amount FROM bookings WHERE trip_id=? ORDER BY created DESC", (tid,))]
    return {"id": tid, "req": json.loads(r["req"]), "result": json.loads(r["result"]), "expenses": ex, "bookings": bk}

@app.delete("/api/trips/{tid}")
def del_trip(tid: int, u=Depends(me)):
    with db.conn() as c:
        c.execute("DELETE FROM expenses WHERE trip_id=? AND user_id=?", (tid, u["id"])); c.execute("DELETE FROM bookings WHERE trip_id=? AND user_id=?", (tid, u["id"])); c.execute("DELETE FROM trips WHERE id=? AND user_id=?", (tid, u["id"]))
    return {"ok": True}

@app.post("/api/trips/{tid}/expenses")
def add_exp(tid: int, e: Exp, u=Depends(me)):
    with db.conn() as c:
        if not c.execute("SELECT 1 FROM trips WHERE id=? AND user_id=?", (tid, u["id"])).fetchone(): raise HTTPException(404, "Trip not found.")
        c.execute("INSERT INTO expenses(trip_id,user_id,category,amount,note,created,paid_by) VALUES(?,?,?,?,?,?,?)", (tid, u["id"], e.category, e.amount, e.note, time.time(), e.paid_by or "Me"))
    return {"ok": True}

@app.post("/api/trips/{tid}/book")
def book(tid: int, b: Book, u=Depends(me)):
    with db.conn() as c:
        if not c.execute("SELECT 1 FROM trips WHERE id=? AND user_id=?", (tid, u["id"])).fetchone(): raise HTTPException(404, "Trip not found.")
        cur = c.execute("INSERT INTO bookings(trip_id,user_id,kind,title,detail,amount,created) VALUES(?,?,?,?,?,?,?)", (tid, u["id"], b.kind, b.title, b.detail, b.amount, time.time()))
        c.execute("INSERT INTO expenses(trip_id,user_id,category,amount,note,created,booking_id) VALUES(?,?,?,?,?,?,?)", (tid, u["id"], "Stay" if b.kind == "stay" else "Food", b.amount, b.title, time.time(), cur.lastrowid))
        return {"id": cur.lastrowid}

@app.delete("/api/expenses/{eid}")
def del_exp(eid: int, u=Depends(me)):
    with db.conn() as c: c.execute("DELETE FROM expenses WHERE id=? AND user_id=?", (eid, u["id"]))
    return {"ok": True}

@app.get("/api/me")
def whoami(u=Depends(me)): return {"name": u["name"], "admin": u["id"] == 1}

@app.get("/api/admin/stats")
def stats(u=Depends(me)):
    if u["id"] != 1: raise HTTPException(403, "Admin only.")
    return db.admin_stats()

@app.delete("/api/bookings/{bid}")
def cancel(bid: int, u=Depends(me)):
    if not db.cancel_booking(u["id"], bid): raise HTTPException(404, "Booking not found.")
    return {"ok": True}

@app.post("/api/trips/{tid}/share")
def share(tid: int, u=Depends(me)):
    tok = db.make_share(u["id"], tid)
    if not tok: raise HTTPException(404, "Trip not found.")
    return {"token": tok}

@app.get("/api/shared/{tok}")
def shared(tok: str):
    r = db.shared(tok)
    if not r: raise HTTPException(404, "This link is not valid.")
    return r

@app.post("/api/chat")
def chat(c: Chat, u=Depends(me)): return {"reply": assist(c.message, c.result, c.req)}

@app.get("/share/{tok}")
def share_page(tok: str): return FileResponse("static/share.html")

@app.get("/")
def home(): return FileResponse("static/login.html")
@app.get("/app")
def appp(): return FileResponse("static/index.html")
app.mount("/static", StaticFiles(directory="static"), name="static")
