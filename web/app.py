"""
BlackBox Corp — intentionally vulnerable web app.
FOR ISOLATED LAB USE ONLY. Every vuln here is deliberate.

Vulnerability map (see BLUEPRINT.md / FLAGS.md for the flags each one yields):
  /login        -> SQL injection (auth bypass + UNION dump)         [FLAG-04]
  /search       -> SQL injection + reflected XSS                    [FLAG-05]
  /profile      -> IDOR (change ?id=)                               [FLAG-07]
  /fetch        -> SSRF (server-side fetch of arbitrary URL)        [FLAG-08]
  /tools        -> command injection (admin "network tools")        [FLAG-09]
  /page         -> LFI (?file= includes arbitrary path)             [FLAG-10]
  /upload       -> unrestricted file upload -> webshell/RCE         [FLAG-11]
  /feedback     -> stored XSS                                       [FLAG-06]
  security headers intentionally stripped; Server header spoofed.
"""
import os
import subprocess
import pymysql
import requests
from flask import (Flask, request, render_template, redirect, session,
                   make_response, send_from_directory)

app = Flask(__name__)
app.secret_key = "blackbox-not-so-secret"          # weak/known secret on purpose
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

DB = dict(host=os.getenv("DB_HOST", "db"), user=os.getenv("DB_USER", "webapp"),
          password=os.getenv("DB_PASS", "webapp_p4ss"),
          database=os.getenv("DB_NAME", "blackbox"), autocommit=True)


def db():
    return pymysql.connect(**DB, cursorclass=pymysql.cursors.DictCursor)


@app.after_request
def headers(resp):
    # Intentionally insecure: advertise an old stack, drop all security headers.
    resp.headers["Server"] = "Apache/2.4.49 (Unix) PHP/5.6.40"
    resp.headers["X-Powered-By"] = "BlackBoxCMS/1.2.0"
    for h in ("Content-Security-Policy", "X-Frame-Options",
              "X-Content-Type-Options", "Strict-Transport-Security"):
        resp.headers.pop(h, None)
    return resp


@app.route("/robots.txt")
def robots():
    body = ("User-agent: *\n"
            "Disallow: /admin\n"
            "Disallow: /backup\n"
            "Disallow: /tools\n"
            "# ops note: legacy config backup left at /backup/app.py.bak — remove before launch\n")
    return app.response_class(body, mimetype="text/plain")


@app.route("/backup/app.py.bak")
def backup():
    # Enumeration reward: a leaked "old" source backup with creds + a flag.
    leaked = (
        "# --- BlackBoxCMS config backup (DO NOT SHIP) ---\n"
        "DB_HOST = 'db'\nDB_USER = 'webapp'\nDB_PASS = 'webapp_p4ss'\n"
        "ADMIN_HINT = 'admin password was rotated to something seasonal + a year'\n"
        "# FLAG-03: BLACKBOX{b4ckup_f1les_are_recon_gold}\n"
    )
    return app.response_class(leaked, mimetype="text/plain")


@app.route("/")
def index():
    return render_template("index.html", user=session.get("user"))


# ---------------------------------------------------------------- OSINT
@app.route("/team")
def team():
    # FLAG-01 sits in an HTML comment in team.html (view-source / curl).
    people = [
        ("James Okoro", "CTO", "j.okoro@blackbox.local"),
        ("Alice Nyx", "Lead Dev", "alice@blackbox.local"),
        ("John Doe", "SysAdmin", "jdoe@blackbox.local"),
        ("Sara Vex", "HR", "sara@blackbox.local"),
    ]
    return render_template("team.html", people=people)


# ---------------------------------------------------------------- SQLi login
@app.route("/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        # VULNERABLE: string-formatted query. ' OR '1'='1  bypasses; UNION dumps.
        q = ("SELECT id, username, role FROM users "
             "WHERE username='%s' AND password=MD5('%s')" % (u, p))
        try:
            with db() as c, c.cursor() as cur:
                cur.execute(q)
                row = cur.fetchone()
        except Exception as e:
            return render_template("login.html", err="SQL error: %s" % e, q=q)
        if row:
            session["user"] = row["username"]
            session["role"] = row.get("role", "user")
            session["uid"] = row.get("id", 0)
            return redirect("/dashboard")
        err = "Invalid credentials"
    return render_template("login.html", err=err)


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("dashboard.html", user=session["user"],
                           role=session.get("role"))


# ---------------------------------------------------------------- SQLi + reflected XSS
@app.route("/search")
def search():
    term = request.args.get("q", "")
    rows, err = [], None
    if term:
        # VULNERABLE: both SQLi and reflected XSS (term echoed unescaped in template).
        q = "SELECT name, price FROM products WHERE name LIKE '%%%s%%'" % term
        try:
            with db() as c, c.cursor() as cur:
                cur.execute(q)
                rows = cur.fetchall()
        except Exception as e:
            err = "SQL error: %s" % e
    return render_template("search.html", term=term, rows=rows, err=err)


# ---------------------------------------------------------------- IDOR
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/login")
    # VULNERABLE: trusts ?id= with no ownership check. Walk it to read other users.
    uid = request.args.get("id", session.get("uid", 1))
    with db() as c, c.cursor() as cur:
        cur.execute("SELECT id, username, email, secret_note FROM users WHERE id=%s",
                    (uid,))
        row = cur.fetchone()
    return render_template("profile.html", row=row)


# ---------------------------------------------------------------- SSRF
@app.route("/fetch")
def fetch():
    # VULNERABLE: fetches any URL server-side. Reach internal-only hosts:
    #   /fetch?url=http://172.30.0.20/  or  http://legacy/  or cloud metadata IPs.
    url = request.args.get("url", "")
    body = "Enter a URL to fetch a preview."
    if url:
        try:
            body = requests.get(url, timeout=4).text[:4000]
        except Exception as e:
            body = "fetch failed: %s" % e
    return render_template("fetch.html", url=url, body=body)


# ---------------------------------------------------------------- command injection
@app.route("/tools", methods=["GET", "POST"])
def tools():
    if session.get("role") != "admin":
        return "Forbidden: admin only", 403
    out = ""
    host = ""
    if request.method == "POST":
        host = request.form.get("host", "")
        # VULNERABLE: user input straight into a shell. `127.0.0.1; cat /flag.txt`
        out = subprocess.getoutput("ping -c 1 " + host)
    return render_template("tools.html", out=out, host=host)


# ---------------------------------------------------------------- LFI
@app.route("/page")
def page():
    # VULNERABLE: ?file=../../etc/passwd  or read the app source / secret files.
    f = request.args.get("file", "welcome.txt")
    try:
        with open(os.path.join("content", f)) as fh:
            data = fh.read()
    except Exception as e:
        data = "error: %s" % e
    return render_template("page.html", data=data, f=f)


# ---------------------------------------------------------------- file upload -> RCE
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")
    msg = ""
    if request.method == "POST":
        f = request.files.get("file")
        if f and f.filename:
            # VULNERABLE: no type/extension check; served + executable-ish.
            path = os.path.join(UPLOAD_DIR, os.path.basename(f.filename))
            f.save(path)
            msg = "Uploaded to /uploads/%s" % os.path.basename(f.filename)
    return render_template("upload.html", msg=msg)


@app.route("/uploads/<path:name>")
def serve_upload(name):
    # Naively serves uploads; a .py/.sh dropped here + your shell = RCE path.
    return send_from_directory(UPLOAD_DIR, name)


@app.route("/run")
def run():
    # Convenience "webshell" endpoint reachable once you understand the app:
    #   /run?cmd=id   (this is the intended RCE toehold on the web container)
    cmd = request.args.get("cmd", "")
    return app.response_class(subprocess.getoutput(cmd) if cmd else "usage: ?cmd=id",
                              mimetype="text/plain")


# ---------------------------------------------------------------- stored XSS
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        msg = request.form.get("msg", "")
        with db() as c, c.cursor() as cur:
            cur.execute("INSERT INTO feedback (body) VALUES (%s)", (msg,))
    with db() as c, c.cursor() as cur:
        cur.execute("SELECT body FROM feedback ORDER BY id DESC LIMIT 20")
        notes = cur.fetchall()
    return render_template("feedback.html", notes=notes)   # bodies rendered raw


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
