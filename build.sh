#!/bin/bash
# Render build script

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Creating upload directories..."
mkdir -p uploads/images
mkdir -p uploads/heatmaps
mkdir -p uploads/reports
mkdir -p uploads/models

echo "Creating placeholder model file..."
mkdir -p uploads/models
echo "Model placeholder - train and upload your model" > uploads/models/README.txt

echo "Build completed successfully!"
