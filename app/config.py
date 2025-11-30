import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/brainscan_db')
    UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads'))
    MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads', 'models', 'model.pth'))
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    # Email settings for OTP (configure for production)
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SMTP_FROM_EMAIL = os.getenv('SMTP_FROM_EMAIL', 'noreply@brainscan.com')
    
    # Clinic information
    CLINIC_NAME = "NeuroScan Diagnostic Center"
    CLINIC_ADDRESS = "123 Medical Plaza, Healthcare District, City 12345"
    CLINIC_PHONE = "+1 (555) 123-4567"
    CLINIC_EMAIL = "contact@neuroscan.com"
    CLINIC_HOURS = "Mon-Fri: 8:00 AM - 6:00 PM | Sat: 9:00 AM - 2:00 PM"
