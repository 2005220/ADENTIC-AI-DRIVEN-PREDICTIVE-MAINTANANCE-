from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for
import pandas as pd
import io
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from controller import SystemController

app = Flask(__name__)
app.secret_key = 'titanium_ai_secure_nexus_key' # In production, use env variable
controller = SystemController()

USER_DB = 'memory/users.json'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def load_users():
    if os.path.exists(USER_DB):
        with open(USER_DB, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    os.makedirs('memory', exist_ok=True)
    with open(USER_DB, 'w') as f:
        json.dump(users, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = request.args.get('msg')
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        users = load_users()
        
        user = users.get(username)
        if user and check_password_hash(user['password'], password):
            session['user'] = username
            return redirect(url_for('dashboard'))
        return render_template('login.html', error="AUTHENTICATION_FAILED: Invalid credentials")
    return render_template('login.html', msg=msg)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        users = load_users()
        
        if username in users:
            return render_template('signup.html', error="REGISTRATION_FAILED: Operator ID already exists")
        
        users[username] = {'password': generate_password_hash(password)}
        save_users(users)
        # Redirect to login instead of automatic session set
        return redirect(url_for('login', msg="REGISTRATION_SUCCESSFUL: Account created. Please login."))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/reports')
@login_required
def reports():
    logs = controller.get_history()
    return render_template('report.html', logs=logs[::-1])

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    try:
        data = request.json
        if not data or 'sample_index' not in data:
            import numpy as np
            sensor_data = {
                'temperature': float(np.random.normal(75, 12)),
                'vibration': float(np.random.normal(0.6, 0.3)),
                'pressure': float(np.random.normal(110, 20)),
                'hours': float(np.random.uniform(2000, 4800))
            }
        elif data['sample_index'] == -1:
            sensor_data = {
                'temperature': float(data.get('temperature', 75)),
                'vibration': float(data.get('vibration', 0.6)),
                'pressure': float(data.get('pressure', 110)),
                'hours': float(data.get('hours', 2500))
            }
        else:
            df_csv = pd.read_csv('data/sample_sensor_data.csv')
            idx = int(data['sample_index']) % len(df_csv)
            row = df_csv.iloc[idx]
            sensor_data = {
                'temperature': float(row['temperature']),
                'vibration': float(row['vibration']),
                'pressure': float(row['pressure']),
                'hours': float(row['hours'])
            }
            
        result = controller.run_prediction_pipeline(sensor_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/report/<int:log_id>')
@login_required
def download_report(log_id):
    history = controller.get_history()
    record = next((r for r in history if r['id'] == log_id), None)
    if record:
        buffer = io.BytesIO()
        buffer.write(record['report_content'].encode())
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"maintenance_report_{log_id}.txt",
            mimetype='text/plain'
        )
    return "Report not found", 404

@app.route('/download/pdf/<int:log_id>')
@login_required
def download_pdf(log_id):
    from fpdf import FPDF
    from flask import send_file
    import io

    history = controller.get_history()
    record = next((r for r in history if r['id'] == log_id), None)

    if not record:
        return "Report not found", 404

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Times", "B", 24)
    pdf.cell(0, 20, "TITANIUM AI // MAINTENANCE REPORT", ln=True, align="C")

    pdf.set_font("Times", "B", 12)
    pdf.cell(0, 10, f"Report ID: {log_id} | Timestamp: {record['timestamp']}", ln=True, align="C")

    pdf.ln(10)

    pdf.set_font("Times", "B", 16)
    pdf.cell(0, 10, "1. SENSOR TELEMETRY", ln=True)

    pdf.set_font("Times", "", 12)
    for key, val in record['sensor_data'].items():
        pdf.cell(0, 8, f"- {key.capitalize()}: {val}", ln=True)

    pdf.ln(5)

    pdf.set_font("Times", "B", 16)
    pdf.cell(0, 10, "2. AI PREDICTIONS", ln=True)

    pdf.set_font("Times", "", 12)
    pdf.cell(0, 8, f"- Health Score: {record['predictions']['health_score']:.2f}%", ln=True)
    pdf.cell(0, 8, f"- Failure Probability: {record['predictions']['failure_probability']*100:.2f}%", ln=True)
    pdf.cell(0, 8, f"- Estimated RUL: {record['predictions']['remaining_useful_life']:.0f} hours", ln=True)

    pdf.ln(5)

    pdf.set_font("Times", "B", 16)
    pdf.cell(0, 10, "3. DIAGNOSTIC ANALYSIS", ln=True)

    pdf.set_font("Times", "I", 12)
    pdf.multi_cell(0, 8, record['diagnostic_explanation'])

    pdf.ln(5)

    pdf.set_font("Times", "B", 16)
    pdf.cell(0, 10, "4. AUTONOMOUS AGENT ACTIVITY", ln=True)

    pdf.set_font("Times", "", 10)
    for step in record['agent_steps']:
        pdf.set_font("Times", "B", 10)
        pdf.cell(0, 6, f"[{step['agent']} Agent]", ln=True)

        pdf.set_font("Times", "", 10)
        pdf.multi_cell(0, 5, step['output'])
        pdf.ln(2)

    pdf.set_y(-30)
    pdf.set_font("Times", "I", 8)
    pdf.cell(0, 10, "Generated by TITANIUM AI // INDUSTRIAL_PROTOCOL_v5.0 // SECURE_NODE_01", align="C")

    # Generate PDF as bytes
    pdf_bytes = pdf.output(dest='S')
    if isinstance(pdf_bytes, str):
        pdf_bytes = pdf_bytes.encode('latin-1')

    pdf_buffer = io.BytesIO(pdf_bytes)

    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"TITANIUM_Maintenance_Report_{log_id}.pdf"
    )

@app.route('/api/inquiry', methods=['POST'])
def handle_inquiry():
    try:
        data = request.form
        name = data.get('name')
        email = data.get('email')
        subject = data.get('subject')
        message = data.get('message')
        print(f"NEW INQUIRY: {name} ({email}) - {subject}: {message}")
        return jsonify({'success': True, 'message': 'Inquiry submitted successfully. Our team will contact you shortly.'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
