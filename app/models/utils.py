from PIL import Image
import torchvision.transforms as transforms
import torch
from .cnn import LABEL_MAP

def preprocess_image(path):
    img = Image.open(path).convert('RGB')
    tf = transforms.Compose([
        transforms.Resize((224,224)),
        transforms.ToTensor()
    ])
    return tf(img).unsqueeze(0)

def predict(model, tensor):
    with torch.no_grad():
        out = model(tensor)
        probs = out.softmax(1)[0]
        idx = int(probs.argmax())
        return {'label': LABEL_MAP[idx], 'confidence': float(probs[idx])}
