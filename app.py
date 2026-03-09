from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from risk_prediction import predict_risk, allocate_room
from forecast_model import train_and_predict
from chatbot import analyze_message

app = Flask(__name__)
app.secret_key = "super_secret_key_for_medassist"

# In-memory hospital resource state
resources = {
    "icu_beds": 10,
    "normal_beds": 50,
    "wheelchairs": 20,
    "emergency_rooms": 5,
    "surge_alerts": []
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/patient")
def patient():
    return render_template("patient.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin123":
            session["admin_logged_in"] = True
            return redirect(url_for("dashboard"))
        else:
            return render_template("admin.html", error="Invalid credentials")
    return render_template("admin.html")

@app.route("/dashboard")
def dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))
    
    forecast_data = train_and_predict()
    return render_template("dashboard.html", resources=resources, forecast=forecast_data)

@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("index"))

@app.route("/appointment")
def appointment():
    if 'chat_state' not in session:
        session['chat_state'] = {"step": "initial"}
    return render_template("appointment.html")

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.json
    message = data.get("message", "")
    state = session.get('chat_state', {"step": "initial"})
    
    response, new_state, is_emergency = analyze_message(message, state)
    session['chat_state'] = new_state
    
    return jsonify({
        "response": response,
        "is_emergency": is_emergency
    })

@app.route("/emergency", methods=["GET", "POST"])
def emergency():
    if request.method == "POST":
        name = request.form.get("name")
        age = request.form.get("age")
        hr = request.form.get("heart_rate")
        sys_bp = request.form.get("systolic_bp")
        dia_bp = request.form.get("diastolic_bp")
        severity = request.form.get("severity")
        symptoms = request.form.get("symptoms")
        
        risk = predict_risk(hr, sys_bp, dia_bp, severity, symptoms)
        alloc, bed_num, wheelchair, alert, updated_res = allocate_room(risk, resources)
        
        for k, v in updated_res.items():
            if k != "surge_alerts":
                resources[k] = v
        
        if alert:
            resources["surge_alerts"].append(alert)
            
        return render_template("result.html", 
                               risk=risk, 
                               allocated=alloc, 
                               bed_number=bed_num, 
                               wheelchair=wheelchair)
        
    return render_template("emergency.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
