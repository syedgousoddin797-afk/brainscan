import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
import cv2
import numpy as np

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def validate_mri_image(filepath):
    """
    Validate if the image appears to be an MRI scan
    Returns (is_valid, error_message)
    """
    try:
        # Read image
        img = cv2.imread(filepath)
        
        if img is None:
            return False, "Unable to read image file"
        
        # Check image dimensions (MRI scans are typically square or near-square)
        height, width = img.shape[:2]
        
        if height < 100 or width < 100:
            return False, "Image too small to be a valid MRI scan"
        
        if height > 2000 or width > 2000:
            return False, "Image too large to be a typical MRI scan"
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        
        # Check if image is mostly grayscale (MRI scans are grayscale)
        if len(img.shape) == 3:
            b, g, r = cv2.split(img)
            # Calculate color variance
            color_diff = np.mean(np.abs(b.astype(float) - g.astype(float))) + \
                        np.mean(np.abs(g.astype(float) - r.astype(float)))
            
            # If too colorful, likely not an MRI scan
            if color_diff > 30:
                return False, "Image appears too colorful. MRI scans should be grayscale"
        
        # Check contrast (MRI scans have good contrast)
        contrast = gray.std()
        if contrast < 20:
            return False, "Image has very low contrast, unlikely to be an MRI scan"
        
        # Check if image is mostly dark background with bright center (typical MRI)
        center_region = gray[height//4:3*height//4, width//4:3*width//4]
        edge_region = np.concatenate([
            gray[0:height//4, :].flatten(),
            gray[3*height//4:, :].flatten(),
            gray[:, 0:width//4].flatten(),
            gray[:, 3*width//4:].flatten()
        ])
        
        center_brightness = np.mean(center_region)
        edge_brightness = np.mean(edge_region)
        
        # MRI scans typically have darker edges and brighter center
        if center_brightness < edge_brightness * 1.2:
            return False, "Image doesn't match typical MRI scan pattern (expected darker edges, brighter center)"
        
        return True, None
        
    except Exception as e:
        return False, f"Error validating image: {str(e)}"

def generate_patient_id():
    """Generate unique patient ID"""
    return f"PAT-{uuid.uuid4().hex[:8].upper()}"

def generate_exam_id():
    """Generate unique exam ID"""
    return f"EXM-{uuid.uuid4().hex[:10].upper()}"

def save_uploaded_file(file, folder_name):
    """Save uploaded file and return path"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], folder_name)
        os.makedirs(upload_path, exist_ok=True)
        
        filepath = os.path.join(upload_path, unique_filename)
        file.save(filepath)
        
        # Validate if it's an MRI image
        is_valid, error_msg = validate_mri_image(filepath)
        if not is_valid:
            # Delete the invalid file
            os.remove(filepath)
            return None, error_msg
        
        return filepath, None
    return None, "Invalid file type"

def calculate_tumor_size(confidence, label):
    """
    Estimate tumor size based on confidence and type
    This is a placeholder - in production, use proper image segmentation
    """
    if label == 'no_tumor':
        return 0.0
    
    # Simple estimation (in cm²) - replace with actual measurement
    size_estimates = {
        'glioma': (2.5, 5.5),
        'meningioma': (2.0, 4.5),
        'pituitary': (1.5, 3.0)
    }
    
    min_size, max_size = size_estimates.get(label, (2.0, 4.0))
    estimated_size = min_size + (confidence / 100) * (max_size - min_size)
    
    return round(estimated_size, 2)
