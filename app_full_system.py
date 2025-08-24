# app_full_system.py (Final, Complete Version)
import os
import csv
import time
from datetime import datetime
import numpy as np
from sklearn.ensemble import IsolationForest
from flask import Flask, request, render_template, send_file, abort, redirect, url_for
from werkzeug.utils import secure_filename
from azure.storage.blob import BlobServiceClient
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from crypto_utils import generate_key, encrypt_file, decrypt_file

# --- Basic Flask App Setup ---
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
DOWNLOAD_FOLDER = 'downloads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# --- Database Configuration ---
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'a-super-secret-key-that-you-should-change'
db = SQLAlchemy(app)

# --- Login Manager Configuration ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- In-Memory File Database ---
FILE_DB = {}

# --- Azure Blob Storage Connection ---
try:
    AZURE_CONNECTION_STRING = "DefaultEndpointsProtocol=https;AccountName=csprojectarnav22;AccountKey=IMpo3NfahusETuiPlTCDKik4ep3Vtnc+bacbct11ppVaabGR1snAQ5Rwu6TvGy5jmO0XnfXktuPx+AStCpjLxA==;EndpointSuffix=core.windows.net"
    CONTAINER_NAME = "encrypted-files" # Or whatever you named your container
    blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONNECTION_STRING)
    container_client = blob_service_client.get_container_client(CONTAINER_NAME)
    print("✅ Successfully connected to Azure Blob Storage.")
except Exception as e:
    print(f"❌ Failed to connect to Azure. Check your connection string. Error: {e}")
    blob_service_client = None

# --- LOAD HE-FRIENDLY ANOMALY DETECTION MODELS ---
import joblib

print("🚀 Loading HE-Friendly anomaly detection models...")
anomaly_models = {}
ROLES = ['guest', 'patient', 'doctor', 'admin']

for role in ROLES:
    filename = f"model_{role}.joblib"
    try:
        # Load the pre-trained model from the file
        anomaly_models[role] = joblib.load(filename)
        print(f"✅ Model for role '{role}' loaded successfully from '{filename}'.")
    except FileNotFoundError:
        print(f"❌ ERROR: Model file '{filename}' not found. Please run train_models.py first.")
        anomaly_models[role] = None # Set to None if model is missing

# --- Database Model Definition ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(80), nullable=False, default='guest')
    alpha = db.Column(db.Float, default=1.0)
    beta = db.Column(db.Float, default=1.0)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# --- Trust Calculation & Logging ---
TRUST_THRESHOLD = 0.7
def calculate_trust(alpha, beta):
    return alpha / (alpha + beta)

LOG_FILE = 'results.csv'
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'username', 'role', 'filename', 'decision', 'reason', 'trust_score', 'latency_ms'])

def log_request(log_data):
    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            log_data.get('timestamp'), log_data.get('username'), log_data.get('role'),
            log_data.get('filename'), log_data.get('decision'), log_data.get('reason'),
            f"{log_data.get('trust_score', 0):.4f}", f"{log_data.get('latency_ms'):.2f}"
        ])

# --- Web Routes ---
@app.route('/')
def index():
    file_list = [{"name": name, "role": data["required_role"]} for name, data in FILE_DB.items()]
    return render_template('index.html', files=file_list)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        file = request.files['file']
        required_role = request.form['role']
        security_level = request.form['security']
        if file and file.filename != '':
            original_filename = secure_filename(file.filename)
            original_filepath = os.path.join(UPLOAD_FOLDER, original_filename)
            file.save(original_filepath)
            secret_key = generate_key()
            encrypted_filename = original_filename + ".encrypted"
            encrypted_filepath = os.path.join(UPLOAD_FOLDER, encrypted_filename)
            encrypt_file(secret_key, original_filepath, encrypted_filepath)
            if container_client:
                blob_client = container_client.get_blob_client(encrypted_filename)
                with open(encrypted_filepath, "rb") as data:
                    blob_client.upload_blob(data, overwrite=True)
            FILE_DB[original_filename] = {
                "secret_key": secret_key,
                "required_role": required_role,
                "security_level": security_level,
                "azure_blob_name": encrypted_filename
            }
            os.remove(original_filepath)
            os.remove(encrypted_filepath)
            return f"<h1>Upload Successful!</h1><p>File '{original_filename}' uploaded by {current_user.username}. Access requires role: '{required_role}'.</p><a href='/'>Go Home</a>"
    return render_template('upload_full_system.html')

@app.route('/download/<filename>')
@login_required
def download(filename):
    start_time = time.time()
    user = current_user
    file_info = FILE_DB.get(filename)
    
    def make_log_entry(decision, reason, score):
        latency = (time.time() - start_time) * 1000
        log_request({
            'timestamp': datetime.now().isoformat(), 'username': user.username, 'role': user.role,
            'filename': filename, 'decision': decision, 'reason': reason,
            'trust_score': score, 'latency_ms': latency
        })

    if not file_info:
        return abort(404, "File not found.")

    required_role = file_info["required_role"]
    trust_score = calculate_trust(user.alpha, user.beta) # Calculate score after getting file info
    
    # 1. ROLE-BASED ANOMALY CHECK (using HE-Friendly Logistic Regression)
    current_hour = datetime.now().hour
    request_features = np.array([[current_hour, datetime.now().weekday(), np.random.randint(1, 1500)]])
    
    # Select the correct model based on the user's role
    user_anomaly_model = anomaly_models.get(user.role)
    
    # Get the probability of the request being an anomaly (a value between 0 and 1)
    if user_anomaly_model:
        anomaly_probability = user_anomaly_model.predict_proba(request_features)[0][1]
    else:
        anomaly_probability = 0 # If model is missing, assume it's not an anomaly

    # Check if the probability of being an anomaly is high (e.g., > 50%)
    if anomaly_probability > 0.5:
        user.beta += 5.0
        db.session.commit()
        make_log_entry('DENIED', 'ANOMALY_DETECTED', trust_score)
        return abort(403, "Access Denied: Your request was flagged as anomalous.")
    
    # Select the correct model based on the user's role
    user_anomaly_model = anomaly_models.get(user.role)
    
    if user_anomaly_model and user_anomaly_model.predict(request_features)[0] == -1:
        user.beta += 5.0
        db.session.commit()
        make_log_entry('DENIED', 'ANOMALY_DETECTED', trust_score)
        return abort(403, "Access Denied: Your request was flagged as anomalous.")

    # 2. RBAC Check
    if user.role != required_role:
        user.beta += 1.0
        db.session.commit()
        make_log_entry('DENIED', 'ROLE_MISMATCH', trust_score) # Log with current trust score
        return abort(403, "Access Denied: Role mismatch.")
    
    # 3. Trust Score Check
    security_level = file_info.get("security_level", "high")
    required_trust = 0.4 if security_level == "low" else 0.7

    if trust_score < required_trust:
        user.beta += 0.5
        db.session.commit()
        make_log_entry('DENIED', 'LOW_TRUST', trust_score) # Log with current trust score
        return abort(403, f"Access Denied: Trust score {trust_score:.2f} is too low.")

    # Access Granted
    user.alpha += 1.0
    db.session.commit()
    make_log_entry('GRANTED', 'SUCCESS', trust_score) 
    
    from crypto_utils import decrypt_file
    encrypted_blob_name = file_info["azure_blob_name"]
    encrypted_filepath = os.path.join(DOWNLOAD_FOLDER, encrypted_blob_name)
    if container_client:
        blob_client = container_client.get_blob_client(encrypted_blob_name)
        with open(encrypted_filepath, "wb") as download_file:
            download_file.write(blob_client.download_blob().readall())
    secret_key = file_info["secret_key"]
    decrypted_filepath = os.path.join(DOWNLOAD_FOLDER, filename)
    decrypt_file(secret_key, encrypted_filepath, decrypted_filepath)
    return send_file(decrypted_filepath, as_attachment=True)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        user = User.query.filter_by(username=username).first()
        if user:
            return 'Username already exists!'
        new_user = User(username=username, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        return '<h1>User created successfully!</h1><p><a href="/login">Please login.</a></p>'
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('index'))
        return '<h1>Invalid username or password</h1>'
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/trust_score')
@login_required
def trust_score_route():
    user = current_user
    score = calculate_trust(user.alpha, user.beta)
    return {
        "username": user.username,
        "alpha": user.alpha,
        "beta": user.beta,
        "trust_score": f"{score:.2f}"
    }

@app.cli.command("init-db")
def init_db_command():
    """Creates the database tables."""
    db.create_all()
    print("✅ Initialized the database.")