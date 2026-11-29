from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = 'medicare_secret_key'

USERS = {
    "admin":    {"password": "admin123",   "role": "admin",   "name": "Dr. Admin",   "email": "admin@medicare.com"},
    "patient1": {"password": "patient123", "role": "patient", "name": "John Smith",  "email": "john@email.com"},
    "patient2": {"password": "pass123",    "role": "patient", "name": "Emma Wilson", "email": "emma@email.com"},
}

DOCTORS = [
    {"id": 1, "name": "Dr. Sarah Johnson",  "specialty": "Cardiology",       "experience": "12 years", "available": True,  "rating": 4.9, "img": "👩‍⚕️", "fee": 250, "facility": "Main Campus",    "slots": ["09:00 AM","10:00 AM","11:00 AM","02:00 PM","03:00 PM"]},
    {"id": 2, "name": "Dr. Michael Chen",   "specialty": "Neurology",         "experience": "8 years",  "available": True,  "rating": 4.8, "img": "👨‍⚕️", "fee": 300, "facility": "North Wing",     "slots": ["09:30 AM","11:00 AM","01:00 PM","03:30 PM"]},
    {"id": 3, "name": "Dr. Emily Davis",    "specialty": "Orthopedics",       "experience": "15 years", "available": False, "rating": 4.7, "img": "👩‍⚕️", "fee": 280, "facility": "South Clinic",   "slots": []},
    {"id": 4, "name": "Dr. James Wilson",   "specialty": "Pediatrics",        "experience": "10 years", "available": True,  "rating": 4.9, "img": "👨‍⚕️", "fee": 180, "facility": "Children Ward",  "slots": ["08:00 AM","09:00 AM","10:30 AM","02:00 PM","04:00 PM"]},
    {"id": 5, "name": "Dr. Lisa Martinez",  "specialty": "Dermatology",       "experience": "6 years",  "available": True,  "rating": 4.6, "img": "👩‍⚕️", "fee": 200, "facility": "East Pavilion",  "slots": ["10:00 AM","11:30 AM","02:30 PM","04:00 PM"]},
    {"id": 6, "name": "Dr. Robert Brown",   "specialty": "General Medicine",  "experience": "20 years", "available": True,  "rating": 4.8, "img": "👨‍⚕️", "fee": 150, "facility": "Main Campus",    "slots": ["08:30 AM","09:30 AM","11:00 AM","01:30 PM","03:00 PM","04:30 PM"]},
]

APPOINTMENTS = [
    {"id": 1, "patient": "John Smith",   "doctor": "Dr. Sarah Johnson", "doctor_id": 1, "date": "2024-06-15", "time": "09:00 AM", "status": "Confirmed", "type": "Consultation", "notes": "Chest pain follow-up"},
    {"id": 2, "patient": "Emma Wilson",  "doctor": "Dr. Michael Chen",  "doctor_id": 2, "date": "2024-06-15", "time": "10:30 AM", "status": "Pending",   "type": "Follow-up",    "notes": "Migraine treatment"},
    {"id": 3, "patient": "Robert Davis", "doctor": "Dr. James Wilson",  "doctor_id": 4, "date": "2024-06-16", "time": "02:00 PM", "status": "Confirmed", "type": "Check-up",     "notes": "Annual pediatric check"},
    {"id": 4, "patient": "John Smith",   "doctor": "Dr. Lisa Martinez", "doctor_id": 5, "date": "2024-06-18", "time": "10:00 AM", "status": "Pending",   "type": "Consultation", "notes": "Skin rash evaluation"},
]

INVOICES = [
    {"id": "INV-001", "patient": "John Smith",   "doctor": "Dr. Sarah Johnson", "date": "2024-06-10", "amount": 250.00, "status": "Paid",    "type": "Consultation", "appt_id": 1},
    {"id": "INV-002", "patient": "Emma Wilson",  "doctor": "Dr. Michael Chen",  "date": "2024-06-12", "amount": 180.00, "status": "Pending", "type": "Follow-up",    "appt_id": 2},
    {"id": "INV-003", "patient": "Robert Davis", "doctor": "Dr. James Wilson",  "date": "2024-06-13", "amount": 120.00, "status": "Paid",    "type": "Check-up",     "appt_id": 3},
]

MEDICAL_RECORDS = [
    {"id": "MR-001", "patient": "John Smith",   "doctor": "Dr. Sarah Johnson", "date": "2024-05-20", "diagnosis": "Hypertension Stage 1",    "prescription": "Lisinopril 10mg", "notes": "Monitor BP weekly"},
    {"id": "MR-002", "patient": "John Smith",   "doctor": "Dr. Robert Brown",  "date": "2024-04-10", "diagnosis": "Seasonal Allergies",       "prescription": "Cetirizine 10mg", "notes": "Avoid outdoor allergens"},
    {"id": "MR-003", "patient": "Emma Wilson",  "doctor": "Dr. Michael Chen",  "date": "2024-05-28", "diagnosis": "Chronic Migraine",         "prescription": "Sumatriptan 50mg","notes": "Reduce screen time"},
]

NOTIFICATIONS = [
    {"id": 1, "type": "appointment", "message": "Appointment with Dr. Sarah Johnson tomorrow at 09:00 AM", "time": "2 hours ago",  "read": False},
    {"id": 2, "type": "billing",     "message": "Invoice INV-002 of $180.00 is pending payment",           "time": "5 hours ago",  "read": False},
    {"id": 3, "type": "system",      "message": "All microservices are running normally",                   "time": "1 day ago",    "read": True},
    {"id": 4, "type": "appointment", "message": "Appointment with Dr. Lisa Martinez confirmed for June 18", "time": "1 day ago",   "read": True},
]

SERVICES = [
    {"name": "Doctor Service",      "port": 8081, "status": "UP",   "instances": 2, "endpoint": "/api/doctors"},
    {"name": "Appointment Service", "port": 8082, "status": "UP",   "instances": 3, "endpoint": "/api/appointments"},
    {"name": "Billing Service",     "port": 8083, "status": "UP",   "instances": 2, "endpoint": "/api/billing"},
    {"name": "API Gateway",         "port": 8080, "status": "UP",   "instances": 1, "endpoint": "/gateway"},
    {"name": "Eureka Discovery",    "port": 8761, "status": "UP",   "instances": 1, "endpoint": "/eureka"},
    {"name": "Auth Service (JWT)",  "port": 9000, "status": "UP",   "instances": 1, "endpoint": "/auth"},
]

FEE_MAP = {"Consultation": 250, "Follow-up": 150, "Check-up": 120, "Emergency": 400}

def get_booked_slots(doctor_id, date):
    return [a["time"] for a in APPOINTMENTS if a["doctor_id"] == doctor_id and a["date"] == date]

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in USERS and USERS[username]['password'] == password:
            session['user'] = username
            session['role'] = USERS[username]['role']
            session['name'] = USERS[username]['name']
            return redirect(url_for('dashboard'))
        error = "Invalid credentials. Please try again."
    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    unread = sum(1 for n in NOTIFICATIONS if not n['read'])
    total_revenue = sum(i['amount'] for i in INVOICES if i['status'] == 'Paid')
    pending_amount = sum(i['amount'] for i in INVOICES if i['status'] == 'Pending')
    return render_template('dashboard.html',
        name=session['name'], role=session['role'],
        doctors=DOCTORS, appointments=APPOINTMENTS,
        invoices=INVOICES, notifications=NOTIFICATIONS,
        unread=unread, services=SERVICES,
        total_revenue=total_revenue, pending_amount=pending_amount)

@app.route('/doctors')
def doctors():
    if 'user' not in session:
        return redirect(url_for('login'))
    specialty_filter = request.args.get('specialty', '')
    filtered = [d for d in DOCTORS if specialty_filter.lower() in d['specialty'].lower()] if specialty_filter else DOCTORS
    specialties = sorted(set(d['specialty'] for d in DOCTORS))
    return render_template('doctors.html', doctors=filtered, role=session['role'],
                           specialties=specialties, selected=specialty_filter)

@app.route('/appointments', methods=['GET', 'POST'])
def appointments():
    if 'user' not in session:
        return redirect(url_for('login'))
    conflict = None
    success = None
    if request.method == 'POST':
        doctor_id = int(request.form.get('doctor_id', 0))
        date = request.form.get('date', '')
        time = request.form.get('time', '')
        booked = get_booked_slots(doctor_id, date)
        if time in booked:
            conflict = f"⚠️ Conflict detected! {time} on {date} is already booked for this doctor."
        else:
            doc = next((d for d in DOCTORS if d['id'] == doctor_id), None)
            appt_type = request.form.get('type', 'Consultation')
            new_appt = {
                "id": len(APPOINTMENTS) + 1,
                "patient": request.form.get('patient', session['name']),
                "doctor": doc['name'] if doc else '',
                "doctor_id": doctor_id,
                "date": date,
                "time": time,
                "status": "Pending",
                "type": appt_type,
                "notes": request.form.get('notes', '')
            }
            APPOINTMENTS.append(new_appt)
            # Auto-generate invoice
            fee = FEE_MAP.get(appt_type, 150)
            if doc:
                fee = doc['fee']
            new_inv = {
                "id": f"INV-{str(len(INVOICES)+1).zfill(3)}",
                "patient": new_appt['patient'],
                "doctor": new_appt['doctor'],
                "date": date,
                "amount": float(fee),
                "status": "Pending",
                "type": appt_type,
                "appt_id": new_appt['id']
            }
            INVOICES.append(new_inv)
            success = f"✅ Appointment booked! Invoice {new_inv['id']} auto-generated for ${fee:.2f}"
    return render_template('appointments.html',
        appointments=APPOINTMENTS, doctors=DOCTORS,
        role=session['role'], conflict=conflict, success=success)

@app.route('/billing')
def billing():
    if 'user' not in session:
        return redirect(url_for('login'))
    total = sum(i['amount'] for i in INVOICES)
    paid = sum(i['amount'] for i in INVOICES if i['status'] == 'Paid')
    pending = sum(i['amount'] for i in INVOICES if i['status'] == 'Pending')
    return render_template('billing.html', invoices=INVOICES, role=session['role'],
                           total=total, paid=paid, pending=pending)

@app.route('/records')
def records():
    if 'user' not in session:
        return redirect(url_for('login'))
    if session['role'] == 'patient':
        patient_records = [r for r in MEDICAL_RECORDS if r['patient'] == session['name']]
    else:
        patient_records = MEDICAL_RECORDS
    return render_template('records.html', records=patient_records, role=session['role'], name=session['name'])

@app.route('/services')
def services():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('services.html', services=SERVICES, role=session['role'], name=session['name'])

@app.route('/api/slots')
def api_slots():
    doctor_id = int(request.args.get('doctor_id', 0))
    date = request.args.get('date', '')
    doc = next((d for d in DOCTORS if d['id'] == doctor_id), None)
    if not doc:
        return jsonify({"slots": []})
    booked = get_booked_slots(doctor_id, date)
    slots = [{"time": s, "available": s not in booked} for s in doc['slots']]
    return jsonify({"slots": slots, "fee": doc['fee']})

@app.route('/api/services/health')
def api_health():
    return jsonify({"services": SERVICES, "timestamp": datetime.now().isoformat()})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
