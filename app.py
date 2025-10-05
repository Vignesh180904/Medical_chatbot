# app.py (FULL UPDATED VERSION)

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
from data.mock_data import (
    users,
    add_user,
    check_password,
    get_user,
    medicine_info,
    get_all_locations,
    get_hospitals_in_location,
    get_all_hospitals,
    add_location,
    add_hospital_to_location,
    update_medicine_stock,
    get_stock_for_hospital,
    medicine_stock_by_hospital
)

app = Flask(__name__)
app.secret_key = os.urandom(24)

# -------------------------
# Routes
# -------------------------

@app.route('/')
def index():
    if 'hospital' in session:
        return redirect(url_for('user_dashboard'))
    if 'selected_location' in session:
        return redirect(url_for('login'))
    return redirect(url_for('select_location'))

@app.route('/select_location')
def select_location():
    return render_template('select_location.html', locations=get_all_locations())

@app.route('/set_location', methods=['POST'])
def set_location():
    location = request.form.get('location')
    if location and location in get_all_locations():
        session['selected_location'] = location
        return redirect(url_for('login'))
    return render_template('select_location.html', locations=get_all_locations(), error="Invalid location.")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        
        # Admin login
        if email == "admin@hospital.com" and check_password(email, password):
            session['email'] = email
            session['is_admin'] = True
            return redirect(url_for('admin_dashboard'))
        
        # Regular user: must match location AND hospital
        user = get_user(email)
        if user and not user['is_admin']:
            if check_password(email, password):
                session['email'] = email
                session['is_admin'] = False
                session['location'] = user['location']
                return redirect(url_for('select_hospital'))
        
        return render_template('login.html', error="Invalid credentials.")
    
    return render_template('login.html')

@app.route('/select_hospital')
def select_hospital():
    if 'email' not in session or session.get('is_admin'):
        return redirect(url_for('login'))
    location = session.get('selected_location')
    hospitals = get_hospitals_in_location(location)
    return render_template('select_hospital.html', hospitals=hospitals, location=location)

@app.route('/set_hospital', methods=['POST'])
def set_hospital():
    if 'email' not in session or session.get('is_admin'):
        return redirect(url_for('login'))
    hospital = request.form.get('hospital')
    location = session.get('selected_location')
    allowed_hospitals = get_hospitals_in_location(location)
    
    if hospital and hospital in allowed_hospitals:
        session['hospital'] = hospital
        # Update user's hospital permanently
        users[session['email']]['hospital'] = hospital
        return redirect(url_for('user_dashboard'))
    
    return redirect(url_for('select_hospital'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    location = session.get('selected_location')
    if not location:
        return redirect(url_for('select_location'))
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        
        if email in users:
            return render_template('register.html', location=location, error="Email already registered.")
        if len(password) < 6:
            return render_template('register.html', location=location, error="Password too short.")
        
        # Hospital will be chosen after login
        add_user(name, email, password, location, hospital=None)
        return redirect(url_for('login'))
    
    return render_template('register.html', location=location)

@app.route('/user')
def user_dashboard():
    if 'hospital' not in session or session.get('is_admin'):
        return redirect(url_for('login'))
    return render_template('user_dashboard.html', hospital=session['hospital'])

# ====== Admin Routes ======

@app.route('/admin')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html', 
                         locations=get_all_locations(),
                         all_hospitals=get_all_hospitals(),
                         medicine_info=medicine_info,
                         stock=medicine_stock_by_hospital)

@app.route('/admin/add_location', methods=['POST'])
def admin_add_location():
    if not session.get('is_admin'):
        return redirect(url_for('login'))
    name = request.form.get('location_name', '').strip()
    if name:
        add_location(name)
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add_hospital', methods=['POST'])
def admin_add_hospital():
    if not session.get('is_admin'):
        return redirect(url_for('login'))
    location = request.form.get('location', '').strip()
    hospital = request.form.get('hospital_name', '').strip()
    if location in get_all_locations() and hospital:
        add_hospital_to_location(location, hospital)
    return redirect(url_for('admin_dashboard'))

@app.route('/update_stock', methods=['POST'])
def update_stock():
    if not session.get('is_admin'):
        return redirect(url_for('login'))
    hospital = request.form['hospital']
    medicine = request.form['medicine'].strip()
    quantity = request.form['quantity']
    if hospital in get_all_hospitals() and medicine in medicine_info and quantity.isdigit():
        update_medicine_stock(hospital, medicine, quantity)
    return redirect(url_for('admin_dashboard'))

# ====== Chatbot ======

@app.route('/chatbot', methods=['POST'])
def chatbot():
    if 'hospital' not in session or session.get('is_admin'):
        return jsonify({'reply': 'Please select a hospital to use the chatbot.'})
    
    data = request.get_json()
    user_message = data.get('message', '').strip()
    hospital = session['hospital']
    
    if not user_message:
        return jsonify({'reply': 'Please type a message.'})
    
    user_message_lower = user_message.lower()
    found_med = None
    for med in medicine_info:
        if med.lower() in user_message_lower:
            found_med = med
            break
    
    if found_med:
        stock = get_stock_for_hospital(hospital).get(found_med, 0)
        desc = medicine_info[found_med]["description"]
        uses = medicine_info[found_med]["uses"]
        
        if stock > 0:
            reply = (
                f"✅ <strong>{found_med}</strong> is available at {hospital}!<br>"
                f"<em>What it's for:</em> {desc}<br>"
                f"<em>Common uses:</em> {uses}<br>"
                f"<strong>Stock:</strong> {stock} units"
            )
        else:
            reply = (
                f"❌ <strong>{found_med}</strong> is out of stock at {hospital}.<br>"
                f"<em>What it's for:</em> {desc}<br>"
                f"<em>Common uses:</em> {uses}"
            )
    else:
        reply = (
            "Ask me about medicine availability! 😊<br>"
            "Examples:<br>"
            "• \"Do you have Paracetamol?\"<br>"
            "• \"What is Insulin used for?\""
        )
    
    return jsonify({'reply': reply})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('select_location'))

if __name__ == '__main__':
    app.run(debug=True)