# data/mock_data.py

from werkzeug.security import generate_password_hash

ADMIN_PASSWORD_HASH = generate_password_hash("admin123")

users = {
    "admin@hospital.com": {
        "name": "Hospital Admin",
        "password_hash": ADMIN_PASSWORD_HASH,
        "location": "All",
        "hospital": "All",
        "is_admin": True
    }
}

# Hierarchical: location → list of hospitals
locations = {
    "New York": ["NY General Hospital", "Manhattan Clinic"],
    "Mumbai": ["Apollo Hospital", "Kokilaben Hospital"],
    "London": ["St. Mary's Hospital", "Royal London Hospital"]
}

# Medicine stock by HOSPITAL NAME (must be unique across system)
medicine_stock_by_hospital = {
    "NY General Hospital": {
        "Paracetamol": 150,
        "Amoxicillin": 75,
        "Ibuprofen": 200
    },
    "Manhattan Clinic": {
        "Paracetamol": 80,
        "Amoxicillin": 0,
        "Vitamin C": 200
    },
    "Apollo Hospital": {
        "Paracetamol": 200,
        "Insulin": 30,
        "Antihistamine": 70
    },
    "Kokilaben Hospital": {
        "Paracetamol": 120,
        "Amoxicillin": 40,
        "Bandages": 300
    },
    "St. Mary's Hospital": {
        "Paracetamol": 100,
        "Aspirin": 60,
        "Cough Syrup": 90
    },
    "Royal London Hospital": {
        "Paracetamol": 180,
        "Ibuprofen": 110,
        "Insulin": 20
    }
}

# Medicine info (global)
medicine_info = {
    "Paracetamol": {
        "description": "A common pain reliever and fever reducer.",
        "uses": "Headache, fever, muscle aches, cold symptoms."
    },
    "Amoxicillin": {
        "description": "An antibiotic used to treat bacterial infections.",
        "uses": "Ear infections, strep throat, pneumonia, UTIs."
    },
    "Ibuprofen": {
        "description": "A nonsteroidal anti-inflammatory drug (NSAID).",
        "uses": "Pain, inflammation, fever, menstrual cramps."
    },
    "Insulin": {
        "description": "A hormone used to control blood sugar in diabetes.",
        "uses": "Type 1 and Type 2 diabetes management."
    },
    "Aspirin": {
        "description": "Used to reduce pain, fever, or inflammation.",
        "uses": "Heart attack prevention, pain relief."
    },
    "Vitamin C": {
        "description": "An essential vitamin that supports immune function.",
        "uses": "Immune support, antioxidant, skin health."
    },
    "Cough Syrup": {
        "description": "Relieves cough and cold symptoms.",
        "uses": "Dry or productive cough, throat irritation."
    },
    "Antihistamine": {
        "description": "Used to treat allergic reactions.",
        "uses": "Hay fever, hives, itching, runny nose."
    },
    "Bandages": {
        "description": "Sterile dressings for wound care.",
        "uses": "Cuts, scrapes, minor injuries."
    }
}

# ====== Helper Functions ======

def get_all_locations():
    return list(locations.keys())

def get_hospitals_in_location(location):
    return locations.get(location, [])

def get_all_hospitals():
    all_hosp = []
    for hosp_list in locations.values():
        all_hosp.extend(hosp_list)
    return all_hosp

def add_location(location_name):
    if location_name and location_name not in locations:
        locations[location_name] = []

def add_hospital_to_location(location, hospital_name):
    if location in locations and hospital_name and hospital_name not in get_all_hospitals():
        locations[location].append(hospital_name)
        medicine_stock_by_hospital[hospital_name] = {med: 0 for med in medicine_info}

def update_medicine_stock(hospital, medicine, quantity):
    if hospital in medicine_stock_by_hospital and medicine in medicine_info:
        medicine_stock_by_hospital[hospital][medicine] = max(0, int(quantity))

def get_stock_for_hospital(hospital):
    return medicine_stock_by_hospital.get(hospital, {})

# ====== User Functions ======

def add_user(name, email, password, location, hospital):
    from werkzeug.security import generate_password_hash
    users[email] = {
        "name": name,
        "password_hash": generate_password_hash(password),
        "location": location,
        "hospital": hospital,
        "is_admin": False
    }

def check_password(email, password):
    from werkzeug.security import check_password_hash
    if email in users:
        return check_password_hash(users[email]["password_hash"], password)
    return False

def get_user(email):
    return users.get(email)