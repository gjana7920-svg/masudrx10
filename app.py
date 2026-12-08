from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import secrets
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
KEY_PATH = os.path.join(BASE_DIR, "secret.key")

if os.path.exists(KEY_PATH):
    with open(KEY_PATH, "rb") as f:
        app.secret_key = f.read()
else:
    app.secret_key = secrets.token_bytes(32)
    with open(KEY_PATH, "wb") as f:
        f.write(app.secret_key)

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = connect()
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT,
            balance INTEGER DEFAULT 100,
            points INTEGER DEFAULT 0
        )
    """)
    columns = {row["name"] for row in con.execute("PRAGMA table_info(users)")}
    if "ff_uid" not in columns:
        con.execute("ALTER TABLE users ADD COLUMN ff_uid TEXT DEFAULT ''")
    if "device_info" not in columns:
        con.execute("ALTER TABLE users ADD COLUMN device_info TEXT DEFAULT ''")
    con.commit()
    con.close()

init_db()

def current_user():
    username = session.get("user")
    if not username:
        return None
    con = connect()
    user = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    con.close()
    return user

STYLE = """
<style>
*{box-sizing:border-box}
body{margin:0;padding:14px;background:#080d19;color:#f4f8ff;font-family:Arial,sans-serif}
header{text-align:center;padding:18px 8px}
header h1{margin:5px;color:#29caff;font-size:32px;letter-spacing:1px}
header p,small{color:#a9b9ce}
.card{background:#111c30;border:1px solid #17618a;border-radius:16px;padding:16px;margin:13px 0}
h2{color:#39caff;margin-top:4px}
input,select{width:100%;padding:13px;margin:8px 0;background:#091426;color:white;border:1px solid #27638b;border-radius:10px}
.btn{display:block;width:100%;padding:13px;border:0;border-radius:11px;background:#087fca;color:white;text-align:center;text-decoration:none;font-weight:bold;margin:9px 0;cursor:pointer}
.dark{background:#26364c}
.value{font-size:23px;color:#42d4ff;font-weight:bold}
.muted{color:#a9b9ce}
.row{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid #26364c}
</style>
"""

def page(title, body, **context):
    template = """
    <!doctype html><html lang="bn"><head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>HACK RX 10 - {{ title }}</title>
    """ + STYLE + """
    </head><body>
    <header><h1>HACK RX 10</h1><p>SMART GAMING SENSI SYSTEM</p></header>
    """ + body + """
    </body></html>
    """
    return render_template_string(template, title=title, **context)

@app.route("/")
def home():
    return redirect("/dashboard" if current_user() else "/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 8:
            return "Username ржХржоржкржХрзНрж╖рзЗ рзй ржЕржХрзНрж╖рж░ ржПржмржВ password ржХржоржкржХрзНрж╖рзЗ рзо ржЕржХрзНрж╖рж░рзЗрж░ рж╣рждрзЗ рж╣ржмрзЗред", 400
        con = connect()
        try:
            con.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, generate_password_hash(password))
            )
            con.commit()
        except sqlite3.IntegrityError:
            con.close()
            return "ржПржЗ username ржЖржЧрзЗ ржерзЗржХрзЗржЗ ржЖржЫрзЗред", 409
        con.close()
        return redirect("/login")
    return page("Register", """
    <div class="card"><h2>CREATE ACCOUNT</h2>
    <form method="post">
      <input name="username" placeholder="Username" minlength="3" required>
      <input name="password" type="password" placeholder="Password (minimum 8 characters)" minlength="8" required>
      <button class="btn">CREATE ACCOUNT</button>
    </form>
    <a class="btn dark" href="/login">BACK TO LOGIN</a></div>
    """)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        con = connect()
        user = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        valid = False
        if user:
            stored = user["password"] or ""
            try:
                valid = check_password_hash(stored, password)
            except (ValueError, TypeError):
                valid = False
            # Migrate accounts created by the old app, which stored plain passwords.
            if not valid and secrets.compare_digest(str(stored), str(password)):
                valid = True
                con.execute(
                    "UPDATE users SET password=? WHERE id=?",
                    (generate_password_hash(password), user["id"])
                )
                con.commit()
        con.close()
        if valid:
            session.clear()
            session["user"] = username
            return redirect("/dashboard")
        return "Username ржЕржержмрж╛ password ржнрзБрж▓ред", 401
    return page("Login", """
    <div class="card"><h2>ЁЯФР OFFICIAL LOGIN</h2>
    <form method="post">
      <input name="username" placeholder="Your username" required>
      <input name="password" type="password" placeholder="Your password" required>
      <button class="btn">LOGIN / ENTER</button>
    </form>
    <a class="btn dark" href="/register">CREATE NEW ACCOUNT</a></div>
    """)

@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect("/login")
    # A new display code is generated on each dashboard page load.
    snc = secrets.token_hex(4).upper()
    body = """
    <div class="card">
      <h2>WELCOME, {{ name }}</h2>
      <p>Account ID: {{ user_id }}</p>
      <p>Balance: <b class="value">{{ balance }} Coins</b></p>
      <p>Points: {{ points }}</p>
      <form method="post" action="/save_uid">
        <input name="ff_uid" inputmode="numeric" pattern="[0-9]{5,20}"
          placeholder="Free Fire UID" value="{{ ff_uid }}" required>
        <button class="btn">SAVE FREE FIRE UID</button>
      </form>
    </div>
    <div class="card">
      <h2>ЁЯУ▒ DEVICE INFORMATION</h2>
      <div id="deviceInfo" class="muted">Browser information is being checkedтАж</div>
      <small>Chrome does not expose every hardware detail. Unavailable details are not guessed.</small>
    </div>
    <div class="card">
      <h2>ЁЯОп SMART SENSI SUGGESTION</h2>
      <p>General: <b class="value" id="general">--</b></p>
      <p>Red Dot: <b class="value" id="red">--</b></p>
      <p>2x Scope: <b class="value" id="two">--</b></p>
      <p>4x Scope: <b class="value" id="four">--</b></p>
      <p>Sniper Scope: <b class="value" id="sniper">--</b></p>
      <p>Free Camera: <b class="value" id="camera">--</b></p>
      <p id="sensiNote" class="muted">ржбрж┐ржнрж╛ржЗрж╕рзЗрж░ ржкрж╛ржУрзЯрж╛ рждржерзНржп ржЕржирзБржпрж╛рзЯрзА ржкрзНрж░рж╛ржержорж┐ржХ рж╕рж╛ржЬрзЗрж╢ржи рждрзИрж░рж┐ рж╣ржмрзЗред</p>
      <button class="btn" onclick="generateSensi()">GENERATE AGAIN</button>
      <small>ржПржЧрзБрж▓рзЛ ржкрж░рзАржХрзНрж╖рж╛ржорзВрж▓ржХ рж╕рж╛ржЬрзЗрж╢ржи; ржЧрзЗржорзЗ ржПржХржЗ ржлрж▓ ржмрж╛ lag-free performance ржирж┐рж╢рзНржЪрж┐ржд ржХрж░рзЗ ржирж╛ред Training Ground-ржП ржкрж░рзАржХрзНрж╖рж╛ ржХрж░рзЗ ржирж┐ржЬрзЗрж░ ржирж┐рзЯржирзНрждрзНрж░ржг ржЕржирзБржпрж╛рзЯрзА ржарж┐ржХ ржХрж░рзБржиред</small>
    </div>
    <div class="card">
      <h2>ЁЯФР SESSION SNC</h2>
      <p class="value">{{ snc }}</p>
      <small>ржкрзНрж░рждрж┐ржмрж╛рж░ dashboard ржирждрзБржи ржХрж░рзЗ рж▓рзЛржб рж╣рж▓рзЗ ржирждрзБржи ржХрзЛржб рждрзИрж░рж┐ рж╣рзЯред ржПржЯрж┐ ржирж┐рж░рж╛ржкрждрзНрждрж╛-ржкрзНрж░ржорж╛ржг ржмрж╛ ржЧрзЗржорзЗрж░ ржЕржлрж┐рж╕рж┐рзЯрж╛рж▓ SNC ржирзЯред</small>
    </div>
    <div class="card">
      <h2>ЁЯТО PREMIUM PLANS</h2>
      <div class="row"><span>1 ржжрж┐ржи</span><b>рз│50</b></div>
      <div class="row"><span>3 ржжрж┐ржи</span><b>рз│100</b></div>
      <div class="row"><span>7 ржжрж┐ржи</span><b>рз│120</b></div>
      <div class="row"><span>15 ржжрж┐ржи</span><b>рз│200</b></div>
      <div class="row"><span>30 ржжрж┐ржи</span><b>рз│399</b></div>
      <p class="muted">ржкрзНржпрж╛ржХрзЗржЬрзЗрж░ рждржерзНржп ржУ рж╢рж░рзНржд ржЬрж╛ржирждрзЗ ржЕрзНржпрж╛ржбржорж┐ржирзЗрж░ рж╕ржЩрзНржЧрзЗ ржпрзЛржЧрж╛ржпрзЛржЧ ржХрж░рзБржиред</p>
    </div>
    <div class="card">
      <h2>CONTACT</h2>
      <p>Telegram: @masudrx</p>
      <p>Gmail: masudrx@gmail.com</p>
      <p>YouTube: HACK RX 10</p>
    </div>
    <a class="btn dark" href="/profile">PROFILE</a>
    <a class="btn dark" href="/wallet">WALLET</a>
    <a class="btn dark" href="/leaderboard">LEADERBOARD</a>
    <a class="btn dark" href="/history">HISTORY</a>
    <a class="btn dark" href="/notifications">NOTIFICATIONS</a>
    <a class="btn dark" href="/settings">SETTINGS & PRIVACY</a>
    <a class="btn dark" href="/support">HELP / SUPPORT</a>
    <a class="btn" href="/logout">LOG OUT</a>

    <script>
    let detectedRam = null;
    function detectDevice(){
      const ram = navigator.deviceMemory || null;
      detectedRam = ram;
      const cores = navigator.hardwareConcurrency || "Not available";
      const resolution = screen.width + " ├Ч " + screen.height;
      const dpr = window.devicePixelRatio || "Not available";
      const ua = navigator.userAgent;
      document.getElementById("deviceInfo").innerHTML =
        "<p>RAM estimate: " + (ram ? ram + " GB (browser estimate)" : "Not available") + "</p>" +
        "<p>CPU logical cores: " + cores + "</p>" +
        "<p>Screen resolution: " + resolution + "</p>" +
        "<p>Pixel ratio: " + dpr + "</p>" +
        "<p>Browser/OS: " + ua.replace(/[&<>"]/g, "") + "</p>" +
        "<p>Storage capacity: Not exposed by this browser</p>";
      generateSensi();
    }
    function generateSensi(){
      // RAM is only a rough browser estimate, not a complete measure of game performance.
      let base = detectedRam ? (detectedRam <= 4 ? 165 : detectedRam <= 6 ? 175 : detectedRam <= 8 ? 185 : 190) : 175;
      const jitter = () => Math.floor(Math.random() * 5) - 2;
      const vals = [
        Math.min(200, base + jitter()),
        Math.min(200, base - 12 + jitter()),
        Math.min(200, base - 4 + jitter()),
        Math.min(200, base - 9 + jitter()),
        Math.min(200, base - 30 + jitter()),
        Math.min(200, base + 5 + jitter())
      ];
      ["general","red","two","four","sniper","camera"].forEach((id,i) => {
        document.getElementById(id).textContent = vals[i];
      });
      document.getElementById("sensiNote").textContent =
        detectedRam ? "Browser RAM estimate: " + detectedRam + " GB. ржПржЯрж┐ ржПржХржЯрж┐ ржкрзНрж░рж╛ржержорж┐ржХ SENSI profile." :
        "RAM рждржерзНржп ржкрж╛ржУрзЯрж╛ ржпрж╛рзЯржирж┐; рж╕рж╛ржзрж╛рж░ржг ржкрзНрж░рж╛ржержорж┐ржХ profile ржжрзЗржЦрж╛ржирзЛ рж╣рзЯрзЗржЫрзЗред";
    }
    detectDevice();
    </script>
    """
    return page("Dashboard", body, name=user["username"], user_id=user["id"],
        balance=user["balance"], points=user["points"],
        ff_uid=user["ff_uid"] or "", snc=snc)

@app.route("/save_uid", methods=["POST"])
def save_uid():
    user = current_user()
    if not user:
        return redirect("/login")
    uid = request.form.get("ff_uid", "").strip()
    if not uid.isdigit() or not 5 <= len(uid) <= 20:
        return "рж╕ржарж┐ржХ Free Fire UID ржжрж┐ржиред", 400
    con = connect()
    con.execute("UPDATE users SET ff_uid=? WHERE id=?", (uid, user["id"]))
    con.commit()
    con.close()
    return redirect("/dashboard")

@app.route("/profile")
def profile():
    u = current_user()
    if not u:
        return redirect("/login")
    body = """
    <div class="card"><h2>PROFILE</h2>
    <p>Username: {{name}}</p><p>Account ID: {{id}}</p>
    <p>Free Fire UID: {{ff_uid}}</p>
    <p>Balance: {{balance}} Coins</p><p>Points: {{points}}</p>
    </div><a class="btn dark" href="/dashboard">BACK</a>
    """
    return page("Profile", body, name=u["username"], id=u["id"],
        ff_uid=u["ff_uid"] or "Not set", balance=u["balance"], points=u["points"])

@app.route("/wallet")
def wallet():
    u = current_user()
    if not u:
        return redirect("/login")
    return page("Wallet", f"""
    <div class="card"><h2>WALLET</h2>
    <p class="value">{u['balance']} Coins</p><p>Points: {u['points']}</p></div>
    <a class="btn dark" href="/dashboard">BACK</a>
    """)

@app.route("/leaderboard")
def leaderboard():
    if not current_user():
        return redirect("/login")
    con = connect()
    rows = con.execute("SELECT username,balance FROM users ORDER BY balance DESC LIMIT 10").fetchall()
    con.close()
    items = "".join(f"<p>{r['username']} тАФ {r['balance']} Coins</p>" for r in rows)
    return page("Leaderboard", f'<div class="card"><h2>LEADERBOARD</h2>{items}</div><a class="btn dark" href="/dashboard">BACK</a>')

@app.route("/history")
def history():
    if not current_user():
        return redirect("/login")
    return page("History", '<div class="card"><h2>HISTORY</h2><p>ржПржЦржирзЛ ржХрзЛржирзЛ рж▓рзЗржиржжрзЗржирзЗрж░ ржЗрждрж┐рж╣рж╛рж╕ рж╕ржВрж░ржХрзНрж╖рж┐ржд ржирзЗржЗред</p></div><a class="btn dark" href="/dashboard">BACK</a>')

@app.route("/notifications")
def notifications():
    if not current_user():
        return redirect("/login")
    return page("Notifications", '<div class="card"><h2>NOTIFICATIONS</h2><p>HACK RX 10-ржП рж╕рзНржмрж╛ржЧрждржоред</p></div><a class="btn dark" href="/dashboard">BACK</a>')

@app.route("/settings")
def settings():
    if not current_user():
        return redirect("/login")
    return page("Settings", """
    <div class="card"><h2>SETTINGS & PRIVACY</h2>
    <p>ЁЯМЩ Dark Mode: ржПржЗ рж╕ржВрж╕рзНржХрж░ржгрзЗ ржбрж┐ржлрж▓рзНржЯржнрж╛ржмрзЗ ржЪрж╛рж▓рзБред</p>
    <p>ЁЯМН Language: ржмрж╛ржВрж▓рж╛ / English (ржкрж░ржмрж░рзНрждрзА ржЖржкржбрзЗржЯрзЗ)</p>
    <p>ЁЯФТ Account security: рж╢ржХрзНрждрж┐рж╢рж╛рж▓рзА ржЖрж▓рж╛ржжрж╛ password ржмрзНржпржмрж╣рж╛рж░ ржХрж░рзБржиред</p>
    <p>App Lock: Browser-ржПрж░ ржмрж╛ржЗрж░рзЗ ржЖрж▓рж╛ржжрж╛ APK ржлрж┐ржЪрж╛рж░ ржкрзНрж░рзЯрзЛржЬржиред</p>
    <p>Forgot Password: ржирж┐рж░рж╛ржкржж reset ржмрзНржпржмрж╕рзНржерж╛ рж╕рзЗржЯржЖржк ржирж╛ рж╣ржУрзЯрж╛ ржкрж░рзНржпржирзНржд ржЕрзНржпрж╛ржбржорж┐ржирзЗрж░ рж╕рж╛рж╣рж╛ржпрзНржп ржирж┐ржиред</p>
    </div><a class="btn dark" href="/dashboard">BACK</a>
    <a class="btn" href="/logout">LOG OUT</a>
    """)

@app.route("/support")
def support():
    if not current_user():
        return redirect("/login")
    return page("Support", """
    <div class="card"><h2>HELP & SUPPORT</h2>
    <p>Telegram: @masudrx</p>
    <p>Gmail: masudrx@gmail.com</p>
    <p>YouTube: HACK RX 10</p></div>
    <a class="btn dark" href="/dashboard">BACK</a>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
