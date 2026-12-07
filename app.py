from flask import Flask, render_template_string, request, redirect, session
import sqlite3
app = Flask(__name__)
app.secret_key = "masud_rx_10_secret"
def init_db():
    con = sqlite3.connect("users.db")
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, balance INTEGER DEFAULT 100, points INTEGER DEFAULT 0)")
    con.commit(); con.close()
init_db()
def get_user():
    if "user" not in session: return None
    con = sqlite3.connect("users.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM users WHERE username=?", (session["user"],))
    u = cur.fetchone(); con.close()
    return u
BASE = """
<style>
body{background:#000;color:#fff;font-family:sans-serif;margin:0;padding:15px}
.card{background:#111;border:1px solid #ff0000;border-radius:15px;padding:15px;margin-bottom:15px}
.btn{display:block;background:#ff0000;color:#fff;text-align:center;padding:14px;border-radius:12px;margin:8px 0;text-decoration:none;font-weight:bold}
.btn2{background:#1a1a1a;border:1px solid #ff0000}
input{width:95%;padding:12px;margin:8px 0;background:#111;color:#fff;border:1px solid red;border-radius:10px}
h1{color:#ff0000;text-align:center}
</style>
"""
@app.route("/")
def home():
    return redirect("/login")
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        u=request.form["username"]; p=request.form["password"]
        try:
            con=sqlite3.connect("users.db"); cur=con.cursor()
            cur.execute("INSERT INTO users (username,password) VALUES (?,?)",(u,p))
            con.commit(); con.close()
            return redirect("/login")
        except: return "এই নামে অ্যাকাউন্ট আছে!"
    return BASE + "<h1>HACK RX 10</h1><div class=card><h2>Create Account</h2><form method=POST><input name=username placeholder='Username' required><input name=password type=password placeholder='Password' required><input type=submit value='REGISTER' style='background:red;color:white;border:none;padding:13px;border-radius:10px;width:100%'></form><a class=btn href='/login'>Login</a></div>"
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["username"]; p=request.form["password"]
        con=sqlite3.connect("users.db"); cur=con.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
        r=cur.fetchone(); con.close()
        if r:
            session["user"]=u
            return redirect("/dashboard")
        return "ভুল পাসওয়ার্ড!"
    return BASE + "<h1>HACK RX 10</h1><p style='text-align:center'>PREMIUM GAMING CONTROL PANEL</p><div class=card><h2>Login</h2><form method=POST><input name=username placeholder='Username' required><input name=password type=password placeholder='Password' required><input type=submit value='LOGIN' style='background:red;color:white;border:none;padding:13px;border-radius:10px;width:100%'></form><a class=btn href='/register'>Create Account</a></div>"
@app.route("/dashboard")
def dashboard():
    u=get_user()
    if not u: return redirect("/login")
    return BASE + f"<div class=card><h2>Welcome {u['username']}!</h2><p>ID: {u['id']} | Level: VIP</p><h1>{u['balance']} Coins</h1><p>Points: {u['points']}</p><a class=btn href='/bonus'>DAILY BONUS</a></div><div class=card><b>NOTICE:</b> Notun update chole asche!</div><a class=btn href='/profile'>PROFILE</a><a class=btn btn2 href='/wallet'>WALLET</a><a class=btn btn2 href='/leaderboard'>LEADERBOARD</a><a class=btn btn2 href='/refer'>REFER & EARN</a><a class=btn btn2 href='/history'>HISTORY</a><a class=btn btn2 href='/notifications'>NOTIFICATION</a><a class=btn btn2 href='/settings'>SETTINGS</a><a class=btn btn2 href='/support'>SUPPORT</a><p style='text-align:center;color:#888'>Version 1.0</p>"
@app.route("/bonus")
def bonus():
    u=get_user()
    if not u: return redirect("/login")
    con=sqlite3.connect("users.db"); cur=con.cursor()
    cur.execute("UPDATE users SET balance=balance+50, points=points+10 WHERE username=?",(u['username'],))
    con.commit(); con.close()
    return BASE + "<div class=card><h2>Bonus Paicho!</h2><p>Tumi 50 Coins paicho!</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/profile")
def profile():
    u=get_user()
    if not u: return redirect("/login")
    return BASE + f"<div class=card><h2>PROFILE</h2><p>Naam: {u['username']}</p><p>ID: {u['id']}</p><p>Balance: {u['balance']}</p><p>Points: {u['points']}</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/wallet")
def wallet():
    u=get_user()
    if not u: return redirect("/login")
    return BASE + f"<div class=card><h2>WALLET</h2><h1>{u['balance']} Coins</h1><p>Points: {u['points']}</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/leaderboard")
def leaderboard():
    con=sqlite3.connect("users.db"); con.row_factory=sqlite3.Row
    cur=con.cursor(); cur.execute("SELECT username,balance FROM users ORDER BY balance DESC LIMIT 10")
    rows=cur.fetchall(); con.close()
    html="".join([f"<p>{r['username']} - {r['balance']} Coins</p>" for r in rows])
    return BASE + f"<div class=card><h2>LEADERBOARD</h2>{html}<a class=btn href='/dashboard'>Back</a></div>"
@app.route("/refer")
def refer():
    u=get_user()
    if not u: return redirect("/login")
    return BASE + f"<div class=card><h2>REFER & EARN</h2><p>Tomar Code:</p><h2 style='color:red'>{u['username']}_RX10</h2><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/history")
def history():
    return BASE + "<div class=card><h2>HISTORY</h2><p>Daily Bonus +50</p><p>Login Bonus +10</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/notifications")
def notifications():
    return BASE + "<div class=card><h2>NOTIFICATION</h2><p>Notun update asche</p><p>Daily Bonus nin</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/settings")
def settings():
    return BASE + "<div class=card><h2>SETTINGS</h2><p>Dark Mode: ON</p><p>Version: 1.0</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/support")
def support():
    return BASE + "<div class=card><h2>SUPPORT</h2><p>Problem hole message koro</p><p>Masud RX</p><a class=btn href='/dashboard'>Back</a></div>"
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
