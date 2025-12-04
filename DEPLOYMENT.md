# BrainScan Deployment Guide

## Fixed Issues ✅

### Critical Fixes Applied:
1. ✅ **Status Field Consistency** - Changed pending status check from "pending" to "awaiting_review"
2. ✅ **Confidence Display** - Now stored as percentage (0-100) instead of decimal (0-1)
3. ✅ **Last Login Tracking** - Added automatic last_login field update on user login
4. ✅ **Phone/Contact Field** - Fixed template to use correct 'contact' field
5. ✅ **Deployment Ready** - Updated run.py to support cloud deployment with PORT env variable
6. ✅ **Environment Variables** - Enhanced .env file with all required configurations

## Pre-Deployment Checklist

### 1. Environment Setup
- [ ] Update `.env` file with production MongoDB URI
- [ ] Set strong SECRET_KEY in .env
- [ ] Configure SMTP credentials for OTP emails
- [ ] Set FLASK_DEBUG=False for production

### 2. Database Setup
```bash
# Initialize database with default users
python init_db.py
```

### 3. Model File
- [ ] Ensure model.pth exists in uploads/models/
- [ ] If missing, train model using: `python train.py`
- [ ] For deployment, upload model.pth separately (45MB+)

### 4. Dependencies
```bash
# Install requirements
pip install -r requirements.txt
```

## Render.com Deployment

### Build Command:
```bash
pip install -r requirements.txt
```

### Start Command:
```bash
gunicorn run:app
```

### Environment Variables to Set in Render:
```
MONGO_URI=your-mongodb-atlas-uri
SECRET_KEY=your-secure-random-key
FLASK_DEBUG=False
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@brainscan.com
```

## Default Login Credentials

### Doctor Account:
- Email: `doctor@clinic.com`
- Password: `doctor123`
- **⚠️ CHANGE THIS PASSWORD IMMEDIATELY AFTER FIRST LOGIN**

### Test Patient Account:
- Email: `patient@test.com`
- Patient ID: `PAT-TEST001`
- Password: `patient123`
- **⚠️ FOR TESTING ONLY - DELETE IN PRODUCTION**

## Security Recommendations

1. **Change Default Passwords** immediately after deployment
2. **Enable HTTPS** - Use Render's automatic SSL
3. **Add Rate Limiting** - Consider Flask-Limiter for production
4. **Regular Backups** - Set up MongoDB Atlas automated backups
5. **Monitor Logs** - Check application logs regularly
6. **API Keys** - Never commit .env file to git

## Testing After Deployment

1. Test doctor login
2. Test patient registration
3. Test MRI upload and analysis
4. Test PDF report generation
5. Test OTP password reset flow
6. Verify all dashboard statistics show correctly

## Known Limitations

- Model inference runs on CPU (GPU support requires additional setup)
- File uploads limited to 16MB
- OTP emails require SMTP configuration
- No rate limiting by default

## Support

For issues or questions, refer to:
- Main README.md for project overview
- Check application logs for errors
- Verify all environment variables are set correctly
