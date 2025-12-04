BRAINSCAN MODEL SETUP
=====================

This directory should contain the trained PyTorch model file.

Required File: model.pth

The model should be:
- A trained ResNet18 CNN model
- Trained on brain tumor classification dataset
- 4 classes: glioma, meningioma, pituitary, no_tumor
- Input size: 224x224 RGB images

To set up the model:

1. If you have the trained model:
   - Place your model.pth file in this directory
   - Ensure the file is named exactly "model.pth"

2. If you need to train the model:
   - Run: python train.py
   - The trained model will be saved here automatically

3. For deployment:
   - The model file must be present before starting the application
   - Recommended: Upload model.pth separately to your deployment platform
   - Or include it in your deployment package (note: file may be large ~45MB)

Note: The .gitignore excludes *.pth files to avoid committing large model files to git.
For production deployment, ensure model.pth is available through other means.
