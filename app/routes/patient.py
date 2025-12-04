from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from app.services.db import get_db
from app.models.cnn import load_model, predict
from app.models.gradcam import generate_heatmap
from app.utils.helpers import save_uploaded_file, generate_exam_id, calculate_tumor_size
from app.utils.pdf_generator import generate_result_pdf
from datetime import datetime
import os

patient_bp = Blueprint('patient', __name__)

def patient_required(f):
    """Decorator to check if user is patient"""
    from functools import wraps
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_patient():
            flash("Access denied. Patient account required.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@patient_bp.route('/dashboard')
@patient_required
def dashboard():
    """Patient dashboard showing their exam history"""
    db = get_db()
    
    # Get patient's recent exams
    exams = list(db.exams.find({"patient_id": current_user.patient_id}).sort("timestamp", -1).limit(5))
    
    # Get patient info
    patient = db.users.find_one({"patient_id": current_user.patient_id})
    
    return render_template("patient_dashboard.html", exams=exams, patient=patient)

@patient_bp.route('/profile')
@patient_required
def profile():
    """View patient profile"""
    db = get_db()
    patient = db.users.find_one({"patient_id": current_user.patient_id})
    
    # Get total scans count
    total_scans = db.exams.count_documents({"patient_id": current_user.patient_id})
    
    # Add total_scans to patient data
    if patient:
        patient['total_scans'] = total_scans
    
    # Clinic information
    clinic_info = {
        'clinic_name': 'BrainScan AI Diagnostics Center',
        'clinic_address': '123 Medical Plaza, Healthcare District',
        'clinic_phone': '+1 (555) 123-4567',
        'clinic_email': 'info@brainscan-ai.com'
    }
    
    return render_template("profile.html", 
                         patient=patient,
                         clinic_name=clinic_info['clinic_name'],
                         clinic_address=clinic_info['clinic_address'],
                         clinic_phone=clinic_info['clinic_phone'],
                         clinic_email=clinic_info['clinic_email'])

@patient_bp.route('/history')
@patient_required
def history():
    """View all exam history"""
    db = get_db()
    exams = list(db.exams.find({"patient_id": current_user.patient_id}).sort("timestamp", -1))
    
    return render_template("history.html", exams=exams)

@patient_bp.route('/upload', methods=['GET', 'POST'])
@patient_required
def upload():
    """Upload MRI image for self-analysis"""
    if request.method == 'POST':
        mri_file = request.files.get('mri_image')
        
        if not mri_file:
            flash("Please upload an image", "danger")
            return redirect(url_for('patient.upload'))
        
        # Save uploaded image
        image_path, error_msg = save_uploaded_file(mri_file, 'images')
        if not image_path:
            flash(error_msg or "Invalid file type. Please upload PNG, JPG, or JPEG", "danger")
            return redirect(url_for('patient.upload'))
        
        try:
            # Load model and make prediction
            device = 'cpu'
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
            db = get_db()
            exam_doc = {
                "exam_id": exam_id,
                "patient_id": current_user.patient_id,
                "doctor_id": None,  # Self-uploaded
                "timestamp": datetime.utcnow(),
                "tumor_type": class_name,
                "confidence": round(confidence * 100, 2),
                "tumor_size": tumor_size,
                "image_path": image_path,
                "heatmap_path": heatmap_path,
                "all_probabilities": all_probs,
                "doctor_notes": "",
                "status": "awaiting_review"
            }
            
            db.exams.insert_one(exam_doc)
            
            flash("Analysis completed! Please consult with a doctor for proper diagnosis.", "success")
            return redirect(url_for('patient.result', exam_id=exam_id))
            
        except Exception as e:
            flash(f"Error during analysis: {str(e)}", "danger")
            return redirect(url_for('patient.upload'))
    
    return render_template("upload.html", is_patient=True)

@patient_bp.route('/result/<exam_id>')
@patient_required
def result(exam_id):
    """View exam result"""
    db = get_db()
    exam = db.exams.find_one({"exam_id": exam_id, "patient_id": current_user.patient_id})
    
    if not exam:
        flash("Exam not found or access denied", "danger")
        return redirect(url_for('patient.dashboard'))
    
    patient = db.users.find_one({"patient_id": current_user.patient_id})
    
    return render_template("result.html", exam=exam, patient=patient, is_doctor=False)

@patient_bp.route('/download-pdf/<exam_id>')
@patient_required
def download_pdf(exam_id):
    """Generate and download PDF report"""
    db = get_db()
    exam = db.exams.find_one({"exam_id": exam_id, "patient_id": current_user.patient_id})
    
    if not exam:
        flash("Exam not found or access denied", "danger")
        return redirect(url_for('patient.dashboard'))
    
    patient = db.users.find_one({"patient_id": current_user.patient_id})
    
    # Generate PDF
    pdf_filename = f"report_{exam_id}.pdf"
    pdf_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'reports', pdf_filename)
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    generate_result_pdf(exam, patient, pdf_path, current_app.config)
    
    return send_file(pdf_path, as_attachment=True, download_name=pdf_filename)

@patient_bp.route('/delete-exam/<exam_id>', methods=['POST'])
@patient_required
def delete_exam(exam_id):
    """Delete exam record from database"""
    db = get_db()
    exam = db.exams.find_one({"exam_id": exam_id, "patient_id": current_user.patient_id})
    
    if not exam:
        flash("Exam not found or access denied", "danger")
        return redirect(url_for('patient.history'))
    
    try:
        # Delete associated files if they exist
        if exam.get('image_path') and os.path.exists(exam['image_path']):
            try:
                os.remove(exam['image_path'])
            except:
                pass
        
        if exam.get('heatmap_path') and os.path.exists(exam['heatmap_path']):
            try:
                os.remove(exam['heatmap_path'])
            except:
                pass
        
        # Delete from database
        db.exams.delete_one({"exam_id": exam_id, "patient_id": current_user.patient_id})
        
        flash("Exam record deleted successfully", "success")
    except Exception as e:
        flash(f"Error deleting exam: {str(e)}", "danger")
    
    return redirect(url_for('patient.history'))
