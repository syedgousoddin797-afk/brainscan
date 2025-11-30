from flask_login import LoginManager, UserMixin
from bson.objectid import ObjectId
from .services.db import get_db

login_manager = LoginManager()
login_manager.login_view = 'auth.login'

class User(UserMixin):
    def __init__(self, doc):
        self.id = str(doc['_id'])
        self.email = doc.get('email')
        self.role = doc.get('role')
        self.name = doc.get('name', '')
        self.patient_id = doc.get('patient_id', '')
        
        # Patient-specific fields
        if self.role == 'patient':
            self.age = doc.get('age')
            self.sex = doc.get('sex')
            self.dob = doc.get('dob')
            self.contact = doc.get('contact')
            self.appointment_date = doc.get('appointment_date')
    
    def is_doctor(self):
        return self.role == 'doctor'
    
    def is_patient(self):
        return self.role == 'patient'

@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    user = db.users.find_one({'_id': ObjectId(user_id)})
    return User(user) if user else None
