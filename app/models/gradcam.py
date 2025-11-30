import torch
import torch.nn.functional as F
import numpy as np
import cv2
from PIL import Image
from torchvision import transforms

class GradCAM:
    """Grad-CAM implementation for visualization"""
    
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        target_layer.register_forward_hook(self.save_activation)
        target_layer.register_backward_hook(self.save_gradient)
    
    def save_activation(self, module, input, output):
        self.activations = output.detach()
    
    def save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()
    
    def generate_cam(self, image_tensor, class_idx):
        """Generate class activation map"""
        # Forward pass
        output = self.model(image_tensor)
        
        # Backward pass
        self.model.zero_grad()
        target = output[0][class_idx]
        target.backward()
        
        # Generate CAM
        gradients = self.gradients[0]
        activations = self.activations[0]
        
        weights = torch.mean(gradients, dim=(1, 2))
        cam = torch.zeros(activations.shape[1:], dtype=torch.float32)
        
        for i, w in enumerate(weights):
            cam += w * activations[i]
        
        cam = F.relu(cam)
        cam = cam.cpu().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        
        return cam

def generate_heatmap(model, image_path, predicted_class, output_path, device='cpu', class_name=None):
    """
    Generate Grad-CAM heatmap overlay for brain tumor detection
    
    Args:
        model: Trained PyTorch model
        image_path: Path to input MRI image
        predicted_class: Predicted tumor class index
        output_path: Path to save heatmap overlay
        device: Device to run on ('cpu' or 'cuda')
        class_name: Name of predicted class (for special handling of no_tumor)
    
    Returns:
        Path to saved heatmap image
    """
    # Load and preprocess image
    image = Image.open(image_path).convert('RGB')
    original_image = cv2.imread(image_path)
    original_image = cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB)
    
    # If no tumor detected, just save original image with slight enhancement
    if class_name and (class_name.lower() == 'no_tumor' or class_name.lower() == 'notumor'):
        # Apply a subtle blue/green tint to indicate healthy scan
        overlay = original_image.copy()
        green_overlay = np.zeros_like(original_image)
        green_overlay[:, :, 1] = 50  # Add green channel
        green_overlay[:, :, 2] = 30  # Add blue channel
        overlay = cv2.addWeighted(original_image, 0.85, green_overlay, 0.15, 0)
        
        # Add "No Tumor Detected" text
        font = cv2.FONT_HERSHEY_SIMPLEX
        text = "No Tumor Detected"
        font_scale = 0.8
        thickness = 2
        
        # Get text size for centering
        (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
        x = (original_image.shape[1] - text_width) // 2
        y = 30
        
        # Add text with background
        cv2.rectangle(overlay, (x-10, y-text_height-10), (x+text_width+10, y+10), (0, 200, 100), -1)
        cv2.putText(overlay, text, (x, y), font, font_scale, (255, 255, 255), thickness)
        
        output_image = Image.fromarray(overlay)
        output_image.save(output_path)
        return output_path
    
    # For tumor cases, generate enhanced Grad-CAM heatmap with medical imaging effects
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                           std=[0.229, 0.224, 0.225])
    ])
    
    image_tensor = transform(image).unsqueeze(0).to(device)
    
    # Get the last convolutional layer (layer4 for ResNet18)
    target_layer = model.layer4[-1]
    
    # Create Grad-CAM object
    grad_cam = GradCAM(model, target_layer)
    
    # Generate CAM
    cam = grad_cam.generate_cam(image_tensor, predicted_class)
    
    # Resize CAM to original image size
    original_h, original_w = original_image.shape[:2]
    cam_resized = cv2.resize(cam, (original_w, original_h))
    
    # Enhance contrast of original image for better skull visibility
    gray_image = cv2.cvtColor(original_image, cv2.COLOR_RGB2GRAY)
    enhanced_gray = cv2.equalizeHist(gray_image)
    enhanced_image = cv2.cvtColor(enhanced_gray, cv2.COLOR_GRAY2RGB)
    
    # Create custom colormap: red (center) → yellow → green (boundary)
    # Define custom color lookup table
    custom_colormap = np.zeros((256, 1, 3), dtype=np.uint8)
    for i in range(256):
        if i < 128:  # Red to Yellow transition (0-127)
            # Red (255,0,0) to Yellow (255,255,0)
            custom_colormap[i, 0, 0] = 0  # Blue channel
            custom_colormap[i, 0, 1] = int((i / 128) * 255)  # Green channel increases
            custom_colormap[i, 0, 2] = 255  # Red channel stays at max
        else:  # Yellow to Green transition (128-255)
            # Yellow (255,255,0) to Green (0,255,0)
            custom_colormap[i, 0, 0] = 0  # Blue channel
            custom_colormap[i, 0, 1] = 255  # Green channel stays at max
            custom_colormap[i, 0, 2] = int(255 - ((i - 128) / 128) * 255)  # Red channel decreases
    
    # Apply custom colormap to CAM
    cam_uint8 = np.uint8(255 * cam_resized)
    heatmap = cv2.applyColorMap(cam_uint8, custom_colormap)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
    
    # Create mask for significant activations (threshold for contour detection)
    threshold_value = 0.5  # Adjust this to control contour sensitivity
    _, binary_mask = cv2.threshold(cam_resized, threshold_value, 1.0, cv2.THRESH_BINARY)
    binary_mask_uint8 = np.uint8(binary_mask * 255)
    
    # Find contours of the activated region
    contours, _ = cv2.findContours(binary_mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Darken the brain tissue for contrast (multiply original by 0.5)
    darkened_image = (enhanced_image * 0.5).astype(np.uint8)
    
    # Overlay heatmap on darkened image with adjusted weights
    overlay = cv2.addWeighted(darkened_image, 0.7, heatmap, 0.3, 0)
    
    # Draw neon-green contour outline around detected region
    if contours:
        # Filter small contours (noise)
        significant_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > 100]
        
        if significant_contours:
            # Draw thick neon-green contour (RGB: 0, 255, 0)
            neon_green = (0, 255, 0)
            cv2.drawContours(overlay, significant_contours, -1, neon_green, thickness=4)
            
            # Add a second slightly thicker, semi-transparent contour for glow effect
            glow_overlay = overlay.copy()
            cv2.drawContours(glow_overlay, significant_contours, -1, neon_green, thickness=6)
            overlay = cv2.addWeighted(overlay, 0.7, glow_overlay, 0.3, 0)
    
    # Save result
    output_image = Image.fromarray(overlay)
    output_image.save(output_path)
    
    return output_path
