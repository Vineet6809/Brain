import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from PIL import Image
import imagehash
import pytesseract
import numpy as np
import json

logger = logging.getLogger(__name__)


class ImageIngestionPipeline:
    """Complete pipeline for image ingestion and processing"""
    
    def __init__(self):
        self.sentence_transformer = None
        self.clip_model = None
        self.clip_processor = None
        self.nlp = None
        self._load_models()
    
    def _load_models(self):
        """Lazy load ML models"""
        logger.info("Loading ML models (this may take a moment)...")
        
        try:
            # Load SentenceTransformer for text embeddings
            from sentence_transformers import SentenceTransformer
            self.sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("✓ SentenceTransformer loaded")
        except Exception as e:
            logger.warning(f"Could not load SentenceTransformer: {e}")
        
        try:
            # Load CLIP for image embeddings
            from transformers import CLIPProcessor, CLIPModel
            self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
            self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
            logger.info("✓ CLIP model loaded")
        except Exception as e:
            logger.warning(f"Could not load CLIP: {e}")
        
        try:
            # Load spaCy for NER
            import spacy
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("Downloading spaCy model...")
                import subprocess
                subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
                self.nlp = spacy.load("en_core_web_sm")
            logger.info("✓ spaCy model loaded")
        except Exception as e:
            logger.warning(f"Could not load spaCy: {e}")
    
    def compute_sha256(self, image_path: str) -> str:
        """Compute SHA256 hash of image file"""
        sha256_hash = hashlib.sha256()
        
        with open(image_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    def compute_phash(self, image_path: str) -> str:
        """Compute perceptual hash for near-duplicate detection"""
        image = Image.open(image_path)
        phash = imagehash.phash(image)
        return str(phash)
    
    def extract_image_properties(self, image_path: str) -> Dict[str, Any]:
        """Extract basic image properties"""
        image = Image.open(image_path)
        
        return {
            'width': image.width,
            'height': image.height,
            'format': image.format,
            'size_bytes': Path(image_path).stat().st_size
        }
    
    def perform_ocr(self, image_path: str) -> str:
        """Extract text from image using Tesseract OCR"""
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            logger.warning(f"OCR failed for {image_path}: {e}")
            return ""
    
    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """Extract named entities from text using spaCy"""
        if not self.nlp or not text:
            return []
        
        try:
            doc = self.nlp(text)
            entities = [
                {'text': ent.text, 'label': ent.label_}
                for ent in doc.ents
            ]
            return entities
        except Exception as e:
            logger.warning(f"Entity extraction failed: {e}")
            return []
    
    def generate_text_embedding(self, text: str) -> Optional[List[float]]:
        """Generate text embedding using SentenceTransformer"""
        if not self.sentence_transformer or not text:
            return None
        
        try:
            embedding = self.sentence_transformer.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.warning(f"Text embedding failed: {e}")
            return None
    
    def generate_image_embedding(self, image_path: str) -> Optional[List[float]]:
        """Generate image embedding using CLIP"""
        if not self.clip_model or not self.clip_processor:
            return None
        
        try:
            image = Image.open(image_path).convert("RGB")
            inputs = self.clip_processor(images=image, return_tensors="pt")
            
            import torch
            with torch.no_grad():
                image_features = self.clip_model.get_image_features(**inputs)
            
            # Normalize and convert to list
            embedding = image_features[0].numpy()
            # Normalize
            embedding = embedding / np.linalg.norm(embedding)
            return embedding.tolist()
        except Exception as e:
            logger.warning(f"Image embedding failed: {e}")
            return None
    
    def process_image(self, image_path: str, filename: str, image_id: str) -> Dict[str, Any]:
        """Complete processing pipeline for a single image"""
        logger.info(f"Processing image: {filename}")
        
        # Step 1: Compute hashes
        sha256 = self.compute_sha256(image_path)
        phash = self.compute_phash(image_path)
        
        # Step 2: Extract image properties
        properties = self.extract_image_properties(image_path)
        
        # Step 3: Perform OCR
        ocr_text = self.perform_ocr(image_path)
        
        # Step 4: Extract named entities
        entities = self.extract_entities(ocr_text)
        
        # Step 5: Generate text embedding
        text_embedding = None
        if ocr_text:
            text_embedding = self.generate_text_embedding(ocr_text)
        
        # Step 6: Generate image embedding
        image_embedding = self.generate_image_embedding(image_path)
        
        # Compile metadata
        metadata = {
            'id': image_id,
            'filename': filename,
            'filepath': image_path,
            'thumbnail_path': '',  # Will be set later
            'sha256': sha256,
            'phash': phash,
            'width': properties['width'],
            'height': properties['height'],
            'format': properties['format'],
            'size_bytes': properties['size_bytes'],
            'ocr_text': ocr_text,
            'entities': entities,
            'text_embedding': text_embedding,
            'image_embedding': image_embedding,
            'created_at': datetime.utcnow().isoformat(),
            'processed_at': datetime.utcnow().isoformat(),
            'tags': [],
            'similar_images': []
        }
        
        logger.info(f"✓ Image processed: {filename}")
        return metadata
    
    def save_metadata_json(self, metadata: Dict[str, Any], output_dir: str = "data/metadata"):
        """Save metadata as JSON file"""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        json_path = Path(output_dir) / f"{metadata['id']}.json"
        
        with open(json_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Metadata saved to {json_path}")
