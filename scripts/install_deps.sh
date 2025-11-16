#!/bin/bash
# Installation script for EYE - Image Ingestion Pipeline

set -e

echo "================================================"
echo "EYE - Image Ingestion Pipeline Setup"
echo "================================================"
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "⚠️  This script is designed for Linux systems"
    echo "   For Mac/Windows, please install dependencies manually"
    exit 1
fi

# Update package list
echo "📦 Updating package list..."
sudo apt-get update

# Install Tesseract OCR
echo "📚 Installing Tesseract OCR..."
sudo apt-get install -y tesseract-ocr libtesseract-dev

# Verify Tesseract installation
if command -v tesseract &> /dev/null; then
    echo "✅ Tesseract installed: $(tesseract --version | head -n 1)"
else
    echo "❌ Tesseract installation failed"
    exit 1
fi

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements_pipeline.txt

# Download spaCy model
echo "🧠 Downloading spaCy language model..."
python -m spacy download en_core_web_sm

# Verify key installations
echo ""
echo "✅ Verifying installations..."
python -c "import pytesseract; print('✓ pytesseract')"
python -c "import sentence_transformers; print('✓ sentence-transformers')"
python -c "import transformers; print('✓ transformers (CLIP)')"
python -c "import faiss; print('✓ faiss-cpu')"
python -c "import spacy; print('✓ spacy')"

echo ""
echo "================================================"
echo "✅ Installation complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Start backend: cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8001"
echo "2. Start frontend: cd frontend && yarn install && yarn start"
echo "3. Access app at http://localhost:3000"
echo ""
echo "Or use Docker:"
echo "  docker-compose up --build"
echo ""
