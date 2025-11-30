import os
from flask import Flask, redirect, send_from_directory
from .config import Config
from .extensions import login_manager
from .services.db import init_app as init_db_service
from .routes import auth_bp, doctor_bp, patient_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Create necessary directories
    os.makedirs(os.path.join(app.root_path, '..', 'uploads', 'images'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, '..', 'uploads', 'heatmaps'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, '..', 'uploads', 'reports'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, '..', 'uploads', 'models'), exist_ok=True)

    login_manager.init_app(app)
    init_db_service(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(doctor_bp, url_prefix='/doctor')
    app.register_blueprint(patient_bp, url_prefix='/patient')

    @app.route('/')
    def home():
        return redirect('/login')
    
    # Serve uploaded files
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        upload_folder = os.path.join(app.root_path, '..', 'uploads')
        return send_from_directory(upload_folder, filename)
    
    # Context processor for clinic info
    @app.context_processor
    def inject_clinic_info():
        return {
            'clinic_name': app.config['CLINIC_NAME'],
            'clinic_address': app.config['CLINIC_ADDRESS'],
            'clinic_phone': app.config['CLINIC_PHONE'],
            'clinic_email': app.config['CLINIC_EMAIL'],
            'clinic_hours': app.config['CLINIC_HOURS']
        }

    return app
