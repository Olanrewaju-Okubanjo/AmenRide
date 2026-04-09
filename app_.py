from flask import Flask, render_template, request, redirect, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret"

users = []
messages = []

driver_state = {
    "departure_school": None,
    "departure_home": None,
    "pickup_preferred": None,
    "status": "red"
}

# -------- HELPERS --------
def format_name(name):
    """Capitalize first letter of username."""
    return name.capitalize()

def format_time_12(t):
    """Convert HH:MM to 12-hour format with AM/PM."""
    if not t:
        return ""
    return datetime.strptime(t, "%H:%M").strftime("%I:%M %p")

def get_user(username):
    """Get user dict by username."""
    return next((u for u in users if u["username"] == username), None)

def current_time():
    """Return current datetime."""
    return datetime.now()

# -------- ROUTES --------
@app.route("/")
def home():
    return redirect("/login")

# -------- SIGNUP --------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = format_name(request.form["username"])
        password = request.form["password"]
        role = request.form["role"].lower()
        house = request.form.get("house") if role == "student" else None

        users.append({
            "username": username,
            "password": password,
            "role": role,
            "house": house,
            "mode": None,
            "status": "none",
            "ready_time": None,
            "ptls": None
        })

        return redirect("/login")

    return render_template("signup.html")

# -------- LOGIN --------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = format_name(request.form["username"])
        password = request.form["password"]

        if password == "adminadmin":
            session["admin"] = True
            return redirect("/admin")

        user = get_user(username)
        if not user or user["password"] != password:
            return "Incorrect login"

        session["user"] = user["username"]
        return redirect("/dashboard")

    return render_template("login.html")

# -------- DASHBOARD --------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    user = get_user(session["user"])
    students = [u for u in users if u["role"] == "student"]

    # ✅ REAL DAY OF WEEK FIX
    current_day = datetime.now().strftime("%A")

    return render_template(
        "dashboard.html",
        user=user,
        students=students,
        users=users,
        messages=messages,
        driver_state=driver_state,
        format_time_12=format_time_12,
        current_day=current_day  # ✅ PASS TO HTML
    )

# -------- DRIVER --------
@app.route("/set_departure_school", methods=["POST"])
def set_departure_school():
    driver_state["departure_school"] = request.form["time"]
    return redirect("/dashboard")

@app.route("/set_departure_home", methods=["POST"])
def set_departure_home():
    driver_state["departure_home"] = request.form["time"]
    return redirect("/dashboard")

@app.route("/set_pickup_pref", methods=["POST"])
def set_pickup_pref():
    driver_state["pickup_preferred"] = request.form["time"]
    return redirect("/dashboard")

@app.route("/driver_status/<status>")
def driver_status(status):
    driver_state["status"] = status
    return redirect("/dashboard")

# -------- STUDENT --------
@app.route("/join_school")
def join_school():
    user = get_user(session["user"])
    user["mode"] = "school"
    user["status"] = "red"
    user["ready_time"] = None
    return redirect("/dashboard")

@app.route("/join_home")
def join_home():
    user = get_user(session["user"])
    user["mode"] = "home"
    user["status"] = "red"
    user["ready_time"] = None
    return redirect("/dashboard")

@app.route("/set_status/<status>")
def set_status(status):
    user = get_user(session["user"])
    user["status"] = status
    user["ready_time"] = None if status == "red" else current_time()
    return redirect("/dashboard")

@app.route("/set_ptls", methods=["POST"])
def set_ptls():
    user = get_user(session["user"])
    user["ptls"] = request.form["time"]
    return redirect("/dashboard")

# -------- CHAT --------
@app.route("/send", methods=["POST"])
def send():
    messages.append({
        "user": session["user"],
        "text": request.form["message"]
    })
    return redirect("/dashboard")

# -------- ADMIN --------
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("admin.html", users=users)

@app.route("/delete_user/<username>", methods=["POST"])
def delete_user(username):
    if not session.get("admin"):
        return redirect("/login")
    global users
    users = [u for u in users if u["username"] != username]
    return redirect("/admin")

@app.route("/clear_messages", methods=["POST"])
def clear_messages():
    if not session.get("admin"):
        return redirect("/login")
    global messages
    messages = []
    return redirect("/admin")

@app.route("/clear_all", methods=["POST"])
def clear_all():
    if not session.get("admin"):
        return redirect("/login")
    global users, messages, driver_state
    users = []
    messages = []
    driver_state = {
        "departure_school": None,
        "departure_home": None,
        "pickup_preferred": None,
        "status": "red"
    }
    return redirect("/admin")

# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")