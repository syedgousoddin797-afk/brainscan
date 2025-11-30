# BrainScan - Brain Tumor Detection Web Application

A Flask-based web application for detecting brain tumors from MRI images using deep learning (CNN with Grad-CAM visualization).

## Features

### For Doctors
- Upload and analyze patient MRI images
- View all patients and their exam history
- Add diagnostic notes and recommendations
- Generate PDF reports
- Full access to all patient records

### For Patients
- Register with personal details (name, age, DOB, contact, etc.)
- Upload MRI images for self-analysis
- View exam history and results
- Access profile information
- Download PDF reports

### Authentication & Security
- Role-based access (Doctor/Patient)
- Secure password hashing
- OTP-based password reset via email
- Session management with Flask-Login
- Patient login via email or Patient ID

### AI/ML Features
- 4-class tumor classification: no_tumor, glioma, meningioma, pituitary
- ResNet18-based CNN model
- Grad-CAM heatmap visualization
- Confidence scoring
- Tumor size estimation

## Quick Start (Local Development)

### Prerequisites
- Python 3.10+
- MongoDB (local installation or MongoDB Atlas)
- Git

### Installation

1. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables**
   ```bash
   # Copy example env file
   copy .env.example .env
   
   # Edit .env and update:
   # - SECRET_KEY
   # - MONGO_URI (if using MongoDB Atlas)
   # - SMTP credentials (for OTP emails)
   ```

4. **Start MongoDB** (if running locally)
   ```bash
   mongod
   ```

5. **Initialize database**
   ```bash
   python init_db.py
   ```
   
   Default accounts created:
   - Doctor: email=`doctor@clinic.com`, password=`doctor123`
   - Patient: email=`patient@test.com`, id=`PAT-TEST001`, password=`patient123`

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Open browser**
   ```
   http://localhost:8000
   ```

## Training the Model

### Dataset
Download the Brain MRI dataset from Kaggle:
https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset

### Training Steps

1. Extract dataset with structure:
   ```
   brain-tumor-mri-dataset/
   ├── no_tumor/
   ├── glioma/
   ├── meningioma/
   └── pituitary/
   ```

2. Update dataset path in train.py:
   ```python
   DATASET_PATH = "path/to/brain-tumor-mri-dataset"
   ```

3. Run training:
   ```bash
   python train.py
   ```

4. Model saved to: `uploads/models/model.pth`

## Deployment to Render

### Step 1: Prepare Repository
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

### Step 2: Create Render Account
- Sign up at https://render.com
- Connect your GitHub account

### Step 3: Deploy
1. In Render Dashboard, click "New" → "Web Service"
2. Connect your repository
3. Set:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn run:app --bind 0.0.0.0:$PORT`
4. Add environment variables:
   - `SECRET_KEY`
   - `MONGO_URI` (from MongoDB Atlas)
   - SMTP settings

### Step 4: Setup MongoDB Atlas
1. Create account at https://www.mongodb.com/cloud/atlas
2. Create free cluster
3. Get connection string
4. Add to Render as `MONGO_URI`

### Step 5: Initialize Database
After deployment, run in Render Shell:
```bash
python init_db.py
```

## Configuration

Create `.env` file from `.env.example`:

```env
SECRET_KEY=your-secret-key
MONGO_URI=mongodb://localhost:27017/brainscan_db
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## Default Login Credentials

After running `python init_db.py`:
- **Doctor:** doctor@clinic.com / doctor123
- **Patient:** patient@test.com (ID: PAT-TEST001) / patient123

## Technologies Used

- **Backend:** Flask, PyMongo, Flask-Login, Gunicorn
- **ML:** PyTorch, torchvision, OpenCV
- **Utilities:** ReportLab (PDF), Pillow (images)
- **Frontend:** Bootstrap 5, Jinja2

## Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running: `mongod`
- Check `MONGO_URI` in `.env`

### Model Not Found
- Train model: `python train.py`
- Or place `model.pth` in `uploads/models/`

### OTP Email Issues
- Check SMTP credentials
- For Gmail, use App Password
- OTP prints to console in development mode

## Security Notes

⚠️ **For Production:**
- Change `SECRET_KEY`
- Use strong passwords
- Enable HTTPS
- Never commit `.env`
- Whitelist MongoDB IPs

## Medical Disclaimer

⚠️ This application is for educational purposes only. It should NOT replace professional medical diagnosis. Always consult qualified healthcare professionals.

## Support

- Email: contact@neuroscan.com
- Phone: +1 (555) 123-4567

---

Made for healthcare innovation
