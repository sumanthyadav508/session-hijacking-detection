from flask import Flask, session, request, redirect, url_for, render_template_string
import uuid
import datetime

import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "super_secret_key_2026")

# Login credentials
VALID_USERNAME = "admin"
VALID_PASSWORD = "secure@2026"

# Store session information
user_sessions = {}

# ---------------- LOGIN PAGE ----------------
login_page = """
<h2>Secure Login</h2>

<p><b>Demo Credentials</b></p>
<p>Username: admin</p>
<p>Password: secure@2026</p>

<form method="post">
Username: <input type="text" name="username"><br><br>
Password: <input type="password" name="password"><br><br>
<button type="submit">Login</button>
</form>

<p style='color:red;'>{{error}}</p>
"""

# ---------------- DASHBOARD ----------------
dashboard_page = """
<h2>Welcome {{user}}</h2>

<p style="color:green;">Your session is secure.</p>

<p><b>Session Information</b></p>
IP Address: {{ip}}<br>
Browser: {{browser}}<br>

<br>
<a href="/logout">Logout</a>
"""

# ---------------- ATTACK ALERT PAGE ----------------
attack_page = """
<h2 style='color:red;'>⚠ Session Hijacking Detected!</h2>

<p style='color:red; font-size:18px;'>
Suspicious login detected from another device or IP address.
</p>

<p>The system has blocked this session for security reasons.</p>

<a href="/">Go back to Login</a>
"""

# ---------------- ATTACK LOG FUNCTION ----------------
def log_attack(username, ip, reason):

    log = f"{datetime.datetime.now()} | User:{username} | IP:{ip} | Reason:{reason}\n"

    with open("attack_log.txt", "a") as f:
        f.write(log)

    # Print in terminal (useful for demo)
    print("⚠ SECURITY ALERT:", log)


# ---------------- LOGIN ROUTE ----------------
@app.route("/", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == VALID_USERNAME and password == VALID_PASSWORD:

            ip = request.remote_addr
            user_agent = request.headers.get("User-Agent")

            # Check if user already logged in from another system
            if username in user_sessions:

                old_ip = user_sessions[username]["ip"]
                old_agent = user_sessions[username]["user_agent"]

                # Detect hijacking - different IP address OR different browser
                if old_ip != ip or old_agent != user_agent:
                    reason = f"Concurrent login. Old IP: {old_ip}, New IP: {ip}"
                    log_attack(username, ip, reason)
                    return render_template_string(attack_page)

            session_id = str(uuid.uuid4())

            session["user"] = username
            session["session_id"] = session_id

            user_sessions[username] = {
                "session_id": session_id,
                "ip": ip,
                "user_agent": user_agent
            }

            return redirect(url_for("dashboard"))

        else:
            error = "Invalid username or password"

    return render_template_string(login_page, error=error)


# ---------------- DASHBOARD ROUTE ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    username = session["user"]
    current_ip = request.remote_addr
    current_agent = request.headers.get("User-Agent")

    stored_session = user_sessions.get(username)

    if stored_session:

        # Session ID mismatch
        if stored_session["session_id"] != session["session_id"]:
            log_attack(username, current_ip, "Session ID mismatch")
            return render_template_string(attack_page)

        # IP address change
        if stored_session["ip"] != current_ip:
            log_attack(username, current_ip, "IP address changed")
            return render_template_string(attack_page)

        # Browser change
        if stored_session["user_agent"] != current_agent:
            log_attack(username, current_ip, "Browser/User-Agent changed")
            return render_template_string(attack_page)

    return render_template_string(
        dashboard_page,
        user=username,
        ip=current_ip,
        browser=current_agent
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)