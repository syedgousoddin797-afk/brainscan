from app import create_app
from app.services.db import get_db
from werkzeug.security import generate_password_hash
from datetime import datetime

app = create_app()
with app.app_context():
    db = get_db()
    
    print("Initializing BrainScan Database...")
    
    # Create indexes for performance
    db.users.create_index("email", unique=True)
    db.users.create_index("patient_id")
    db.exams.create_index("exam_id", unique=True)
    db.exams.create_index("patient_id")
    db.exams.create_index("timestamp")
    
    # Create admin doctor if doesn't exist
    if not db.users.find_one({"email": "doctor@clinic.com"}):
        db.users.insert_one({
            "email": "doctor@clinic.com",
            "password_hash": generate_password_hash("doctor123"),
            "role": "doctor",
            "name": "Dr. Admin",
            "gender": "Male",
            "age": 45,
            "dob": "1980-01-15",
            "medical_registration_number": "MED-2025-001",
            "specialization": "Neurology",
            "years_of_experience": 20,
            "qualifications": "MD, MBBS, Board Certified Neurologist",
            "profile_picture": "",
            "created_at": datetime.utcnow(),
            "last_login": None,
            "otp": None,
            "otp_expiry": None
        })
        print("✓ Admin doctor created")
        print("  Email: doctor@clinic.com")
        print("  Password: doctor123")
    else:
        print("✓ Admin doctor already exists")
    
    # Create sample patient for testing
    if not db.users.find_one({"email": "patient@test.com"}):
        db.users.insert_one({
            "email": "patient@test.com",
            "password_hash": generate_password_hash("patient123"),
            "role": "patient",
            "patient_id": "PAT-TEST001",
            "name": "John Doe",
            "age": 35,
            "sex": "Male",
            "dob": "1989-05-15",
            "contact": "+1-555-0100",
            "appointment_date": "2025-12-01",
            "created_at": datetime.utcnow(),
            "last_login": None,
            "otp": None,
            "otp_expiry": None
        })
        print("✓ Sample patient created")
        print("  Email: patient@test.com")
        print("  Patient ID: PAT-TEST001")
        print("  Password: patient123")
    else:
        print("✓ Sample patient already exists")
    
    print("\n" + "="*50)
    print("Database initialization complete!")
    print("="*50)
    print("\nYou can now run: python run.py")
