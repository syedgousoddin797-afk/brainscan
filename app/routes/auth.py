from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import login_user, logout_user, login_required
from app.services.db import get_db
from app.extensions import User
from app.utils.email_utils import generate_otp, send_otp_email, get_otp_expiry, is_otp_valid
from app.utils.helpers import generate_patient_id
from datetime import datetime
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form.get("role", "patient")
        identifier = request.form.get("identifier")  # email or patient_id
        password = request.form.get("password")
        
        db = get_db()
        
        # Find user by email or patient_id based on role
        if role == "doctor":
            user = db.users.find_one({"email": identifier, "role": "doctor"})
        else:
            # Patient can login with email or patient_id
            user = db.users.find_one({
                "$or": [
                    {"email": identifier, "role": "patient"},
                    {"patient_id": identifier, "role": "patient"}
                ]
            })
        
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid credentials", "danger")
            return redirect(url_for("auth.login"))
        
        # Update last login time
        db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        # Create User object and login
        user_obj = User(user)
        login_user(user_obj)
        
        # Save to session as well
        session["user_id"] = str(user["_id"])
        session["role"] = user["role"]
        
        flash(f"Welcome, {user.get('name', 'User')}!", "success")
        
        if user["role"] == "doctor":
            return redirect(url_for("doctor.dashboard"))
        else:
            return redirect(url_for("patient.dashboard"))
    
    return render_template("login.html")

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Patient registration"""
    if request.method == 'POST':
        db = get_db()
        
        # Get form data
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        age = request.form.get('age')
        sex = request.form.get('sex')
        dob = request.form.get('dob')
        contact = request.form.get('contact')
        appointment_date = request.form.get('appointment_date')
        
        # Check if email already exists
        if db.users.find_one({"email": email}):
            flash("Email already registered", "danger")
            return redirect(url_for('auth.register'))
        
        # Generate unique patient ID
        patient_id = generate_patient_id()
        
        # Create patient record
        patient_doc = {
            "email": email,
            "password_hash": generate_password_hash(password),
            "role": "patient",
            "patient_id": patient_id,
            "name": name,
            "age": int(age) if age else None,
            "sex": sex,
            "dob": dob,
            "contact": contact,
            "appointment_date": appointment_date,
            "created_at": datetime.utcnow(),
            "last_login": None,
            "otp": None,
            "otp_expiry": None
        }
        
        db.users.insert_one(patient_doc)
        
        flash(f"Registration successful! Your Patient ID is: {patient_id}. Please save it for future login.", "success")
        return redirect(url_for('auth.login'))
    
    return render_template("register.html")

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Step 1: Request OTP"""
    if request.method == 'POST':
        identifier = request.form.get('identifier')  # email or patient_id
        role = request.form.get('role', 'patient')
        
        db = get_db()
        
        # Find user
        if role == 'doctor':
            user = db.users.find_one({"email": identifier, "role": "doctor"})
        else:
            user = db.users.find_one({
                "$or": [
                    {"email": identifier, "role": "patient"},
                    {"patient_id": identifier, "role": "patient"}
                ]
            })
        
        if not user:
            flash("User not found", "danger")
            return redirect(url_for('auth.forgot_password'))
        
        # Generate and send OTP
        otp = generate_otp()
        otp_expiry = get_otp_expiry()
        
        db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {"otp": otp, "otp_expiry": otp_expiry}}
        )
        
        if send_otp_email(user['email'], otp):
            session['reset_user_id'] = str(user['_id'])
            flash("OTP sent to your email", "success")
            return redirect(url_for('auth.verify_otp'))
        else:
            flash("Error sending OTP. Please try again.", "danger")
    
    return render_template("forgot_password.html")

@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    """Step 2: Verify OTP"""
    if 'reset_user_id' not in session:
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        
        db = get_db()
        from bson import ObjectId
        user = db.users.find_one({"_id": ObjectId(session['reset_user_id'])})
        
        if not user:
            flash("Session expired", "danger")
            return redirect(url_for('auth.forgot_password'))
        
        if not is_otp_valid(user.get('otp_expiry')):
            flash("OTP expired. Please request a new one.", "danger")
            return redirect(url_for('auth.forgot_password'))
        
        if entered_otp == user.get('otp'):
            session['otp_verified'] = True
            return redirect(url_for('auth.reset_password'))
        else:
            flash("Invalid OTP", "danger")
    
    return render_template("otp.html")

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Step 3: Reset password"""
    if 'reset_user_id' not in session or not session.get('otp_verified'):
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash("Passwords do not match", "danger")
            return redirect(url_for('auth.reset_password'))
        
        db = get_db()
        from bson import ObjectId
        
        db.users.update_one(
            {"_id": ObjectId(session['reset_user_id'])},
            {"$set": {
                "password_hash": generate_password_hash(new_password),
                "otp": None,
                "otp_expiry": None
            }}
        )
        
        session.pop('reset_user_id', None)
        session.pop('otp_verified', None)
        
        flash("Password reset successful! Please login.", "success")
        return redirect(url_for('auth.login'))
    
    return render_template("reset_password.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    flash("Logged out successfully", "info")
    return redirect(url_for("auth.login"))


