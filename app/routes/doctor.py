from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.services.db import get_db
from app.models.cnn import load_model, predict
from app.models.gradcam import generate_heatmap
from app.utils.helpers import save_uploaded_file, generate_exam_id, calculate_tumor_size
from app.utils.pdf_generator import generate_result_pdf
from datetime import datetime
from bson import ObjectId
import os

doctor_bp = Blueprint('doctor', __name__)

def doctor_required(f):
    """Decorator to check if user is doctor"""
    from functools import wraps
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_doctor():
            flash("Access denied. Doctor privileges required.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@doctor_bp.route('/dashboard')
@doctor_required
def dashboard():
    """Doctor dashboard showing all patients and recent exams"""
    db = get_db()
    
    # Get all patients
    patients = list(db.users.find({"role": "patient"}).sort("created_at", -1))
    
    # Get recent exams
    recent_exams = list(db.exams.find().sort("timestamp", -1).limit(10))
    
    # Enrich exams with patient names
    for exam in recent_exams:
        patient = db.users.find_one({"patient_id": exam.get('patient_id')})
        exam['patient_name'] = patient.get('name', 'Unknown') if patient else 'Unknown'
    
    return render_template("doctor_dashboard.html", 
                         patients=patients, 
                         recent_exams=recent_exams)

@doctor_bp.route('/patients')
@doctor_required
def patients():
    """View all patients"""
    db = get_db()
    all_patients = list(db.users.find({"role": "patient"}).sort("created_at", -1))
    return render_template("patients_list.html", patients=all_patients)

@doctor_bp.route('/patient/<patient_id>')
@doctor_required
def patient_detail(patient_id):
    """View patient details and exam history"""
    db = get_db()
    
    patient = db.users.find_one({"patient_id": patient_id, "role": "patient"})
    if not patient:
        flash("Patient not found", "danger")
        return redirect(url_for('doctor.patients'))
    
    # Get patient's exam history
    exams = list(db.exams.find({"patient_id": patient_id}).sort("timestamp", -1))
    
    return render_template("patient_detail.html", patient=patient, exams=exams)

@doctor_bp.route('/upload', methods=['GET', 'POST'])
@doctor_required
def upload():
    """Upload MRI image for analysis"""
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        mri_file = request.files.get('mri_image')
        
        if not patient_id or not mri_file:
            flash("Please select a patient and upload an image", "danger")
            return redirect(url_for('doctor.upload'))
        
        db = get_db()
        
        # Verify patient exists
        patient = db.users.find_one({"patient_id": patient_id, "role": "patient"})
        if not patient:
            flash("Patient not found", "danger")
            return redirect(url_for('doctor.upload'))
        
        # Save uploaded image
        image_path, error_msg = save_uploaded_file(mri_file, 'images')
        if not image_path:
            flash(error_msg or "Invalid file type. Please upload PNG, JPG, or JPEG", "danger")
            return redirect(url_for('doctor.upload'))
        
        try:
            # Load model and make prediction
            device = 'cpu'  # Use 'cuda' if GPU available
            model = load_model(current_app.config['MODEL_PATH'], device)
            pred_class, confidence, class_name, all_probs = predict(model, image_path, device)
            
            # Calculate tumor size
            tumor_size = calculate_tumor_size(confidence, class_name)
            
            # Generate Grad-CAM heatmap
            heatmap_filename = f"heatmap_{os.path.basename(image_path)}"
            heatmap_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'heatmaps', heatmap_filename)
            os.makedirs(os.path.dirname(heatmap_path), exist_ok=True)
            generate_heatmap(model, image_path, pred_class, heatmap_path, device, class_name)
            
            # Create exam record
            exam_id = generate_exam_id()
            exam_doc = {
                "exam_id": exam_id,
                "patient_id": patient_id,
                "doctor_id": current_user.email,
                "timestamp": datetime.utcnow(),
                "tumor_type": class_name,
                "confidence": round(confidence * 100, 2),
                "tumor_size": tumor_size,
                "image_path": image_path,
                "heatmap_path": heatmap_path,
                "all_probabilities": all_probs,
                "doctor_notes": "",
                "status": "completed"
            }
            
            db.exams.insert_one(exam_doc)
            
            flash("Analysis completed successfully!", "success")
            return redirect(url_for('doctor.result', exam_id=exam_id))
            
        except Exception as e:
            flash(f"Error during analysis: {str(e)}", "danger")
            return redirect(url_for('doctor.upload'))
    
    # GET request - show upload form
    db = get_db()
    patients = list(db.users.find({"role": "patient"}).sort("name", 1))
    return render_template("upload.html", patients=patients)

@doctor_bp.route('/result/<exam_id>')
@doctor_required
def result(exam_id):
    """View exam result"""
    db = get_db()
    exam = db.exams.find_one({"exam_id": exam_id})
    
    if not exam:
        flash("Exam not found", "danger")
        return redirect(url_for('doctor.dashboard'))
    
    patient = db.users.find_one({"patient_id": exam['patient_id']})
    
    return render_template("result.html", exam=exam, patient=patient, is_doctor=True)

@doctor_bp.route('/add-notes/<exam_id>', methods=['POST'])
@doctor_required
def add_notes(exam_id):
    """Add doctor's notes to exam"""
    notes = request.form.get('doctor_notes')
    
    db = get_db()
    db.exams.update_one(
        {"exam_id": exam_id},
        {"$set": {"doctor_notes": notes, "status": "reviewed"}}
    )
    
    flash("Notes added successfully", "success")
    return redirect(url_for('doctor.result', exam_id=exam_id))

@doctor_bp.route('/download-pdf/<exam_id>')
@doctor_required
def download_pdf(exam_id):
    """Generate and download PDF report"""
    db = get_db()
    exam = db.exams.find_one({"exam_id": exam_id})
    
    if not exam:
        flash("Exam not found", "danger")
        return redirect(url_for('doctor.dashboard'))
    
    patient = db.users.find_one({"patient_id": exam['patient_id']})
    
    # Generate PDF
    pdf_filename = f"report_{exam_id}.pdf"
    pdf_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'reports', pdf_filename)
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    generate_result_pdf(exam, patient, pdf_path, current_app.config)
    
    return send_file(pdf_path, as_attachment=True, download_name=pdf_filename)

@doctor_bp.route('/profile', methods=['GET', 'POST'])
@doctor_required
def profile():
    """View and edit doctor profile"""
    db = get_db()
    doctor = db.users.find_one({"email": current_user.email, "role": "doctor"})
    
    if not doctor:
        flash("Doctor profile not found", "danger")
        return redirect(url_for('doctor.dashboard'))
    
    if request.method == 'POST':
        # Update profile fields
        update_data = {
            "name": request.form.get('name'),
            "gender": request.form.get('gender'),
            "age": request.form.get('age'),
            "dob": request.form.get('dob'),
            "medical_registration_number": request.form.get('medical_registration_number'),
            "specialization": request.form.get('specialization'),
            "years_of_experience": request.form.get('years_of_experience'),
            "qualifications": request.form.get('qualifications'),
            "profile_picture": request.form.get('profile_picture', '')
        }
        
        db.users.update_one(
            {"email": current_user.email, "role": "doctor"},
            {"$set": update_data}
        )
        
        flash("Profile updated successfully!", "success")
        return redirect(url_for('doctor.profile'))
    
    # Get statistics
    total_patients = db.users.count_documents({"role": "patient"})
    total_exams = db.exams.count_documents({})
    pending_exams = db.exams.count_documents({"status": "awaiting_review"})
    reviewed_exams = db.exams.count_documents({"status": "reviewed"})
    
    return render_template("doctor_profile.html", 
                         doctor=doctor,
                         total_patients=total_patients,
                         total_exams=total_exams,
                         pending_exams=pending_exams,
                         reviewed_exams=reviewed_exams)

@doctor_bp.route('/delete-exam/<exam_id>', methods=['POST'])
@doctor_required
def delete_exam(exam_id):
    """Delete an examination"""
    try:
        db = get_db()
        result = db.exams.delete_one({"exam_id": exam_id})
        
        if result.deleted_count > 0:
            return jsonify({"success": True, "message": "Examination deleted successfully"})
        else:
            return jsonify({"success": False, "message": "Examination not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@doctor_bp.route('/delete-patient/<patient_id>', methods=['POST'])
@doctor_required
def delete_patient(patient_id):
    """Delete a patient and all their examinations"""
    try:
        db = get_db()
        
        # Delete all examinations for this patient
        db.exams.delete_many({"patient_id": patient_id})
        
        # Delete the patient
        result = db.users.delete_one({"patient_id": patient_id, "role": "patient"})
        
        if result.deleted_count > 0:
            return jsonify({"success": True, "message": "Patient deleted successfully"})
        else:
            return jsonify({"success": False, "message": "Patient not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
