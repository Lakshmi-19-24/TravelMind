"""Email validation (format, dummy/disposable, live MX check) and optional SMTP one-time codes."""
import re, json, os, ssl, socket, smtplib, urllib.request, urllib.parse, urllib.error
from email.message import EmailMessage
RE = re.compile(r"^[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}$")
FAKE = {"example.com", "example.org", "example.net", "test.com", "abc.com", "xyz.com", "asdf.com", "dummy.com", "fake.com", "mailinator.com", "tempmail.com",
        "temp-mail.org", "10minutemail.com", "guerrillamail.com", "yopmail.com", "trashmail.com", "sharklasers.com", "dispostable.com", "fakeinbox.com",
        "throwaway.email", "getnada.com", "maildrop.cc", "mailnesia.com", "mintemail.com", "emailondeck.com"}
DUMMY = {"test", "testing", "abc", "abcd", "abcde", "asdf", "asdfg", "qwerty", "dummy", "fake", "xyz", "user", "demo", "sample", "random", "name", "email", "mail", "none", "null"}

def _dns(name, typ):
    return json.load(urllib.request.urlopen("https://dns.google/resolve?name=" + urllib.parse.quote(name) + "&type=" + typ, timeout=4))

def check_email(e):
    """Returns an error message, or None if the address looks real."""
    e = e.strip().lower()
    if not RE.match(e) or ".." in e: return "Please enter a valid email address."
    local, dom = e.rsplit("@", 1)
    if len(local) < 3 or not re.search("[a-z]", local) or local in DUMMY or re.fullmatch(r"(.)\1+\d*", local):
        return "This looks like a dummy email. Please use your real email address."
    if dom in FAKE or dom.startswith("example."): return "Dummy or disposable email addresses are not allowed. Please use your real email."
    try:  # live DNS check: does the domain exist and accept mail?
        d = _dns(dom, "MX")
        if d.get("Status") == 3: return "This email domain does not exist. Please use your real email address."
        if not d.get("Answer") and not _dns(dom, "A").get("Answer"): return "This email domain cannot receive mail. Please use your real email address."
    except Exception: pass  # offline: format and dummy checks still apply
    return None

def load_env():
    """Read KEY=VALUE lines from the .env file next to this script (no extra package needed)."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, val = ln.split("=", 1); os.environ.setdefault(k.strip(), val.strip().strip('"').strip("'"))
load_env()

def smtp_ready(): return bool(os.getenv("SMTP_USER") and (os.getenv("SMTP_PASS") or os.getenv("BREVO_API_KEY")))

def send_otp(to, code, name, reset=False):
    """Send the code. Tries Gmail on port 587 (STARTTLS), then port 465 (SSL) if the first connection fails."""
    m = EmailMessage(); m["Subject"] = "Your Travel Mind password reset code" if reset else "Your Travel Mind verification code"; m["From"] = os.environ["SMTP_USER"]; m["To"] = to
    m.set_content(f"Hi {name},\n\nYour Travel Mind {'password reset' if reset else 'verification'} code is {code}. It expires in 10 minutes.\n\nIf you did not {'request this' if reset else 'sign up'}, ignore this email.")
    if os.getenv("BREVO_API_KEY"):  # Plan B: send over HTTPS (port 443), which college/hostel networks rarely block
        body = json.dumps({"sender": {"name": "Travel Mind", "email": os.environ["SMTP_USER"].strip()}, "to": [{"email": to}], "subject": m["Subject"],
                           "textContent": m.get_content()}).encode()
        req = urllib.request.Request(os.getenv("BREVO_URL", "https://api.brevo.com/v3/smtp/email"), data=body,
                                     headers={"api-key": os.environ["BREVO_API_KEY"].strip(), "Content-Type": "application/json", "accept": "application/json"})
        try: urllib.request.urlopen(req, timeout=15); return
        except urllib.error.HTTPError as e: raise RuntimeError("Brevo rejected the email: " + e.read().decode()[:150])
    host, user, pw = os.getenv("SMTP_HOST", "smtp.gmail.com"), os.environ["SMTP_USER"].strip(), os.environ["SMTP_PASS"].replace(" ", "")
    errs, orig = [], socket.getaddrinfo
    for port, mode, v4 in [(587, "starttls", True), (465, "ssl", True), (587, "starttls", False), (465, "ssl", False)]:
        if v4: socket.getaddrinfo = lambda *a, **k: [r for r in orig(*a, **k) if r[0] == socket.AF_INET]  # force IPv4: fixes many Windows setups
        try:
            ctx = ssl.create_default_context()
            if mode == "ssl": s = smtplib.SMTP_SSL(host, port, context=ctx, timeout=15)
            else: s = smtplib.SMTP(host, port, timeout=15)
            with s:
                if os.getenv("SMTP_DEBUG"): s.set_debuglevel(1)
                if mode == "starttls": s.starttls(context=ctx)
                s.set_debuglevel(0)  # never print the login lines (they contain the password)
                s.ehlo(); s.esmtp_features["auth"] = "PLAIN"  # one login method only, so a wrong password gives a clear error
                s.login(user, pw); s.send_message(m)
            return
        except (smtplib.SMTPAuthenticationError, smtplib.SMTPRecipientsRefused): raise
        except Exception as e: errs.append(f"port {port}{' IPv4' if v4 else ''}: {type(e).__name__}")
        finally: socket.getaddrinfo = orig
    raise RuntimeError("all connection attempts failed (" + "; ".join(errs) + ")")
