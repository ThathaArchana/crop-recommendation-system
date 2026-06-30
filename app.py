from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import numpy as np

app = Flask(__name__)
app.secret_key = "crop_secret_key"

model = joblib.load("models/crop_model.pkl")

TEXT = {
    "en": {
        "welcome": "Welcome",
        "login": "Login",
        "register": "Register",
        "dashboard": "Dashboard",
        "crop_recommendation": "Crop Recommendation",
        "prediction_history": "Prediction History",
        "soil_ph": "How to Check Soil pH",
        "logout": "Logout",
        "predict_crop": "Predict Crop",
        "recommended_crop": "Recommended Crop",
        "crop_details": "Crop Details",
        "soil_health": "Soil Health Analysis",
        "ph_analysis": "Soil pH Analysis",
        "fertilizer": "Fertilizer Recommendation",
        "try_again": "Try Again",
        "back_dashboard": "Back to Dashboard",
        "nitrogen": "Nitrogen",
        "phosphorus": "Phosphorus",
        "potassium": "Potassium",
        "advice": "Advice",
        "season": "Season",
        "water": "Water Requirement",
        "harvest": "Harvest Time",
        "soil": "Suitable Soil",
        "status": "Status",
        "crop_specific": "Crop Specific Recommendation"
    },
    "te": {
        "welcome": "స్వాగతం",
        "login": "లాగిన్",
        "register": "రిజిస్టర్",
        "dashboard": "డాష్‌బోర్డ్",
        "crop_recommendation": "పంట సిఫార్సు",
        "prediction_history": "అంచనాల చరిత్ర",
        "soil_ph": "నేల pH ఎలా కొలవాలి",
        "logout": "లాగ్ అవుట్",
        "predict_crop": "పంటను అంచనా వేయండి",
        "recommended_crop": "సిఫార్సు చేసిన పంట",
        "crop_details": "పంట వివరాలు",
        "soil_health": "నేల ఆరోగ్య విశ్లేషణ",
        "ph_analysis": "నేల pH విశ్లేషణ",
        "fertilizer": "ఎరువుల సిఫార్సు",
        "try_again": "మళ్లీ ప్రయత్నించండి",
        "back_dashboard": "డాష్‌బోర్డ్‌కు వెళ్ళండి",
        "nitrogen": "నైట్రోజన్",
        "phosphorus": "ఫాస్ఫరస్",
        "potassium": "పొటాషియం",
        "advice": "సలహా",
        "season": "సీజన్",
        "water": "నీటి అవసరం",
        "harvest": "పంట కాలం",
        "soil": "అనుకూల నేల",
        "status": "స్థితి",
        "crop_specific": "పంటకు అవసరమైన ఎరువులు"
    }
}


def get_text():
    lang = session.get("language", "en")
    return TEXT.get(lang, TEXT["en"])


def init_db():
    con = sqlite3.connect("users.db")
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            crop TEXT,
            nitrogen REAL,
            phosphorus REAL,
            potassium REAL,
            temperature REAL,
            humidity REAL,
            ph REAL,
            rainfall REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    con.commit()
    con.close()


init_db()


@app.route("/")
def welcome():
    return render_template("welcome.html")


@app.route("/language")
def language():
    return render_template("language.html")


@app.route("/set_language/<lang>")
def set_language(lang):
    session["language"] = lang
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    text = get_text()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            con = sqlite3.connect("users.db")
            cur = con.cursor()
            cur.execute(
                "INSERT INTO users(name, email, password) VALUES(?, ?, ?)",
                (name, email, password)
            )
            con.commit()
            con.close()
            return redirect("/login")
        except:
            return "Email already exists. Please login."

    return render_template("register.html", text=text)


@app.route("/login", methods=["GET", "POST"])
def login():
    text = get_text()

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        con = sqlite3.connect("users.db")
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )
        user = cur.fetchone()
        con.close()

        if user:
            session["user"] = user[1]
            return redirect("/dashboard")
        else:
            return "Invalid email or password"

    return render_template("login.html", text=text)


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session["user"],
        text=get_text()
    )


@app.route("/recommend")
def recommend():
    if "user" not in session:
        return redirect("/login")

    return render_template("recommend.html", text=get_text())


@app.route("/predict", methods=["POST"])
def predict():
    if "user" not in session:
        return redirect("/login")

    text = get_text()
    lang = session.get("language", "en")

    N = float(request.form["N"])
    P = float(request.form["P"])
    K = float(request.form["K"])
    temperature = float(request.form["temperature"])
    humidity = float(request.form["humidity"])
    ph = float(request.form["ph"])
    rainfall = float(request.form["rainfall"])

    data = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
    prediction = model.predict(data)[0]

    crop_details = {
        "rice": {"season": "Kharif", "water": "High", "harvest": "120 Days", "soil": "Clay Soil"},
        "maize": {"season": "Kharif", "water": "Medium", "harvest": "90 Days", "soil": "Loamy Soil"},
        "cotton": {"season": "Kharif", "water": "Medium", "harvest": "180 Days", "soil": "Black Soil"},
        "mango": {"season": "All Seasons", "water": "Medium", "harvest": "4-5 Years", "soil": "Well Drained Soil"},
        "mothbeans": {"season": "Kharif", "water": "Low", "harvest": "75 Days", "soil": "Sandy Loam Soil"}
    }

    details = crop_details.get(prediction, {
        "season": "General",
        "water": "Medium",
        "harvest": "Depends on crop variety",
        "soil": "Well Drained Soil"
    })

    image = prediction + ".jpg"
    if prediction not in ["rice", "maize", "cotton", "mango", "mothbeans"]:
        image = "default.jpg"

    if N < 50:
        nitrogen_status = "Low" if lang == "en" else "తక్కువ"
        nitrogen_advice = "Add Urea or Organic Compost" if lang == "en" else "యూరియా లేదా ఆర్గానిక్ కంపోస్ట్ వేయండి"
    elif N <= 100:
        nitrogen_status = "Medium" if lang == "en" else "మధ్యస్థం"
        nitrogen_advice = "Nitrogen level is suitable" if lang == "en" else "నైట్రోజన్ స్థాయి సరిపోతుంది"
    else:
        nitrogen_status = "High" if lang == "en" else "ఎక్కువ"
        nitrogen_advice = "Avoid extra Urea" if lang == "en" else "అదనపు యూరియా వేయకండి"

    if P < 40:
        phosphorus_status = "Low" if lang == "en" else "తక్కువ"
        phosphorus_advice = "Add DAP or Bone Meal" if lang == "en" else "DAP లేదా బోన్ మీల్ వేయండి"
    elif P <= 80:
        phosphorus_status = "Medium" if lang == "en" else "మధ్యస్థం"
        phosphorus_advice = "Phosphorus level is suitable" if lang == "en" else "ఫాస్ఫరస్ స్థాయి సరిపోతుంది"
    else:
        phosphorus_status = "High" if lang == "en" else "ఎక్కువ"
        phosphorus_advice = "Avoid extra phosphate fertilizer" if lang == "en" else "అదనపు ఫాస్ఫేట్ ఎరువు వేయకండి"

    if K < 40:
        potassium_status = "Low" if lang == "en" else "తక్కువ"
        potassium_advice = "Add Potash or Wood Ash" if lang == "en" else "పొటాష్ లేదా చెక్క బూడిద వేయండి"
    elif K <= 80:
        potassium_status = "Medium" if lang == "en" else "మధ్యస్థం"
        potassium_advice = "Potassium level is suitable" if lang == "en" else "పొటాషియం స్థాయి సరిపోతుంది"
    else:
        potassium_status = "High" if lang == "en" else "ఎక్కువ"
        potassium_advice = "Avoid extra potash" if lang == "en" else "అదనపు పొటాష్ వేయకండి"

    if ph < 6.5:
        ph_status = "Acidic Soil" if lang == "en" else "ఆమ్ల నేల"
        ph_advice = "Add Agricultural Lime and Organic Compost" if lang == "en" else "అగ్రికల్చర్ లైమ్ మరియు ఆర్గానిక్ కంపోస్ట్ వేయండి"
    elif ph <= 7.5:
        ph_status = "Neutral Soil" if lang == "en" else "సాధారణ నేల"
        ph_advice = "Suitable for most crops" if lang == "en" else "చాలా పంటలకు అనుకూలం"
    else:
        ph_status = "Alkaline Soil" if lang == "en" else "క్షార నేల"
        ph_advice = "Add Organic Matter and Gypsum" if lang == "en" else "ఆర్గానిక్ పదార్థం మరియు జిప్సం వేయండి"

    fertilizer = "Organic Compost, NPK Fertilizer" if lang == "en" else "ఆర్గానిక్ కంపోస్ట్, NPK ఎరువు"

    con = sqlite3.connect("users.db")
    cur = con.cursor()
    cur.execute("""
        INSERT INTO history(
            username, crop, nitrogen, phosphorus, potassium,
            temperature, humidity, ph, rainfall
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session["user"], prediction, N, P, K,
        temperature, humidity, ph, rainfall
    ))
    con.commit()
    con.close()

    return render_template(
        "result.html",
        text=text,
        crop=prediction,
        image=image,
        season=details["season"],
        water=details["water"],
        harvest=details["harvest"],
        soil=details["soil"],
        nitrogen_status=nitrogen_status,
        phosphorus_status=phosphorus_status,
        potassium_status=potassium_status,
        nitrogen_advice=nitrogen_advice,
        phosphorus_advice=phosphorus_advice,
        potassium_advice=potassium_advice,
        ph_status=ph_status,
        ph_advice=ph_advice,
        fertilizer=fertilizer
    )


@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    con = sqlite3.connect("users.db")
    cur = con.cursor()
    cur.execute("""
        SELECT crop, nitrogen, phosphorus, potassium,
               temperature, humidity, ph, rainfall, created_at
        FROM history
        WHERE username=?
        ORDER BY id DESC
    """, (session["user"],))

    records = cur.fetchall()
    con.close()

    return render_template("history.html", records=records, text=get_text())


@app.route("/soilph")
def soilph():
    if "user" not in session:
        return redirect("/login")

    return render_template(
        "soilph.html",
        text=get_text(),
        lang=session.get("language", "en")
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)