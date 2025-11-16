# EYE - Image Ingestion & Graph System

Part of the **BRAIN** project - A free-tier, CPU-only image ingestion pipeline with OCR, embeddings, and intelligent graph visualization.

## 🌟 Features

- **Image Ingestion Pipeline**
  - SHA256 + pHash-based duplicate detection
  - Tesseract OCR for text extraction
  - SentenceTransformer text embeddings
  - CLIP image embeddings
  - Named entity recognition with spaCy
  - Automatic thumbnail generation

- **Vector Search**
  - FAISS-based similarity search
  - Separate indexes for text and image embeddings
  - K-nearest neighbor queries

- **Graph Building**
  - Similarity-based edge creation
  - Configurable similarity threshold
  - JSON export for visualization

- **REST API (FastAPI)**
  - `POST /api/ingest` - Upload and process images
  - `GET /api/node/{id}` - Get image metadata
  - `GET /api/thumbnail/{id}` - Serve thumbnails
  - `GET /api/graph` - Generate complete graph
  - `GET /api/images` - List all images
  - `POST /api/rebuild-indexes` - Manual index rebuild

- **Interactive 3D Visualization**
  - React + react-force-graph-3d
  - Node click for detailed metadata
  - Real-time graph updates

## 📋 Requirements

### System Dependencies
- Python 3.10+
- Node.js 18+
- Tesseract OCR
- Git

### Python Packages
- FastAPI, Uvicorn
- Pillow, imagehash
- pytesseract
- sentence-transformers, transformers, torch
- CLIP (via transformers)
- spaCy
- faiss-cpu
- SQLite (built-in)

### Frontend Packages
- React 19
- react-force-graph-3d
- three.js
- axios
- Tailwind CSS

## 🚀 Quick Start

### Option 1: Using Install Script (Linux)

```bash
# Clone repository
git clone https://github.com/Vineet6809/Brain.git
cd Brain

# Run installation script
./scripts/install_deps.sh

# Start backend
cd backend
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload

# In another terminal, start frontend
cd frontend
yarn install
yarn start
```

### Option 2: Using Docker

```bash
# Clone repository
git clone https://github.com/Vineet6809/Brain.git
cd Brain

# Build and run
docker-compose up --build

# Access application
# Frontend: http://localhost:3000
# Backend: http://localhost:8001
# API Docs: http://localhost:8001/docs
```

### Option 3: Manual Installation

#### Backend Setup

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y tesseract-ocr libtesseract-dev

# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements_pipeline.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run backend
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

#### Frontend Setup

```bash
cd frontend
yarn install
yarn start
```

## 📖 Usage

### Upload Images

1. Navigate to http://localhost:3000
2. Click "Choose File" and select an image
3. Click "Upload Image"
4. View the 3D graph visualization update automatically

### API Usage

```bash
# Upload image
curl -X POST "http://localhost:8001/api/ingest" \
  -F "file=@/path/to/image.jpg"

# Get image metadata
curl "http://localhost:8001/api/node/{image_id}"

# Get thumbnail
curl "http://localhost:8001/api/thumbnail/{image_id}" -o thumbnail.jpg

# Get graph
curl "http://localhost:8001/api/graph" | jq

# List all images
curl "http://localhost:8001/api/images" | jq
```

## 🧪 Testing

```bash
# Run integration tests
cd tests
pytest test_ingest.py -v

# Test with sample images
cd tests/images
# Sample images available: sample1.png, sample2.png, sample3.png
```

## 📁 Project Structure

```
/app/
├── backend/
│   ├── api/
│   │   └── main.py              # FastAPI application
│   ├── pipeline/
│   │   ├── ingestion.py         # Image processing pipeline
│   │   ├── vector_search.py     # FAISS search engine
│   │   └── graph_builder.py     # Graph construction
│   ├── storage/
│   │   ├── db.py                # SQLite operations
│   │   └── file_storage.py      # File management
│   ├── models/
│   │   └── image_metadata.py    # Pydantic models
│   ├── Dockerfile
│   └── requirements_pipeline.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ImageUpload.js   # Upload component
│   │   │   └── Graph3D.js       # 3D visualization
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── data/
│   ├── images/                  # Original images
│   ├── thumbnails/              # Generated thumbnails
│   ├── metadata/                # JSON metadata
│   └── indexes/                 # FAISS indexes
├── tests/
│   ├── test_ingest.py
│   └── images/                  # Sample test images
├── scripts/
│   └── install_deps.sh
├── docker-compose.yml
└── README.md
```

## 🎯 Key Features Explained

### Duplicate Detection
- **SHA256**: Exact duplicate detection
- **pHash**: Near-duplicate detection for similar images

### Embeddings
- **Text Embeddings**: SentenceTransformer (all-MiniLM-L6-v2) for OCR text
- **Image Embeddings**: CLIP (openai/clip-vit-base-patch32) for visual features

### Graph Construction
- Nodes represent images
- Edges represent similarity (configurable threshold)
- 3D force-directed layout for intuitive visualization

## 🔧 Configuration

### Backend Environment Variables
```bash
# Optional - defaults to in-memory
DB_PATH=data/images.db
IMAGES_DIR=data/images
THUMBNAILS_DIR=data/thumbnails
INDEXES_DIR=data/indexes
```

### Frontend Environment Variables
```bash
# .env file in frontend/
REACT_APP_BACKEND_URL=http://localhost:8001
```

## 🤝 Contributing

This is part of the BRAIN project. Contributions welcome!

## 📝 Notes

- **CPU-Only**: Designed to run on systems without GPU
- **Free-Tier**: Uses only open-source, free models and libraries
- **Original Code Preserved**: Existing code kept intact as reference
- **Production-Ready**: Includes error handling, logging, and tests

## 🐛 Troubleshooting

### Tesseract Not Found
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr libtesseract-dev

# macOS
brew install tesseract

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

### Model Download Issues
```bash
# Manually download spaCy model
python -m spacy download en_core_web_sm

# Check model availability
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('OK')"
```

### Port Already in Use
```bash
# Change backend port in docker-compose.yml or when running uvicorn
uvicorn api.main:app --host 0.0.0.0 --port 8002
```

## 📄 License

See LICENSE file for details.

## 🌐 Links

- Original Reference: [eight-atulya/eye](https://github.com/eight-atulya/eye)
- Project Repository: [Vineet6809/Brain](https://github.com/Vineet6809/Brain)

---

Built with ❤️ for the BRAIN project
