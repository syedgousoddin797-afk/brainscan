import torch
import torch.nn as nn
import torchvision.models as models
from torchvision import transforms
from PIL import Image
import numpy as np

NUM_CLASSES = 4
LABEL_MAP = {0: 'no_tumor', 1: 'glioma', 2: 'meningioma', 3: 'pituitary'}

def get_model(pretrained=False):
    """Create ResNet18 model for brain tumor classification"""
    model = models.resnet18(weights='IMAGENET1K_V1' if pretrained else None)
    model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)
    return model

def get_transforms():
    """Get image preprocessing transforms"""
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                           std=[0.229, 0.224, 0.225])
    ])

def load_model(model_path, device='cpu'):
    """Load trained model from path"""
    model = get_model()
    
    try:
        model.load_state_dict(torch.load(model_path, map_location=device))
        model.eval()
        model.to(device)
        return model
    except FileNotFoundError:
        # If model doesn't exist, return untrained model with warning
        print(f"Warning: Model file not found at {model_path}. Using untrained model.")
        model.eval()
        return model

def predict(model, image_path, device='cpu'):
    """
    Predict tumor type from MRI image
    Returns: (predicted_class, confidence_score, class_name, all_probabilities)
    """
    # Load and preprocess image
    image = Image.open(image_path).convert('RGB')
    transform = get_transforms()
    image_tensor = transform(image).unsqueeze(0).to(device)
    
    # Make prediction
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
        
        predicted_class = predicted.item()
        confidence_score = confidence.item() * 100  # Convert to percentage
        class_name = LABEL_MAP[predicted_class]
        
        # Get all class probabilities
        all_probs = {LABEL_MAP[i]: float(probabilities[0][i] * 100) 
                     for i in range(NUM_CLASSES)}
    
    return predicted_class, confidence_score, class_name, all_probs
