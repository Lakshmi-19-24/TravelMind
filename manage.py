"""Admin helper:  python manage.py list | delete-user someone@gmail.com | test-email you@gmail.com"""
import sys, db
db.init()
with db.conn() as c:
    if sys.argv[1:2] == ["list"]:
        for r in c.execute("SELECT id, name, email FROM users"): print(r["id"], r["name"], r["email"])
    elif sys.argv[1:2] == ["delete-user"] and len(sys.argv) > 2:
        u = c.execute("SELECT id FROM users WHERE email=?", (sys.argv[2].lower(),)).fetchone()
        if not u: print("No such user.")
        else:
            for t in ("expenses", "bookings", "trips", "sessions"): c.execute(f"DELETE FROM {t} WHERE user_id=?", (u["id"],))
            c.execute("DELETE FROM users WHERE id=?", (u["id"],)); print("Deleted", sys.argv[2])
    elif sys.argv[1:2] == ["test-email"] and len(sys.argv) > 2:
        import validate; validate.os.environ["SMTP_DEBUG"] = "1"
        print("SMTP_USER set:", bool(validate.os.getenv("SMTP_USER")), "| SMTP_PASS set:", bool(validate.os.getenv("SMTP_PASS")))
        try: validate.send_otp(sys.argv[2], "123456", "Test"); print("SENT OK. Check the inbox (and spam) of", sys.argv[2])
        except validate.smtplib.SMTPAuthenticationError: print("FAILED: Gmail rejected the login. SMTP_PASS must be a 16-letter Gmail App Password (not your normal password), and SMTP_USER must be the same account.")
        except Exception as e: print("FAILED:", type(e).__name__, "-", e)
    else: print(__doc__)
