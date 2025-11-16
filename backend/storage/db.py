import sqlite3
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ImageDatabase:
    """SQLite database for image metadata"""
    
    def __init__(self, db_path: str = "data/images.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                thumbnail_path TEXT NOT NULL,
                sha256 TEXT UNIQUE NOT NULL,
                phash TEXT NOT NULL,
                width INTEGER,
                height INTEGER,
                format TEXT,
                size_bytes INTEGER,
                ocr_text TEXT,
                entities TEXT,
                text_embedding TEXT,
                image_embedding TEXT,
                created_at TEXT,
                processed_at TEXT,
                tags TEXT,
                similar_images TEXT
            )
        """)
        
        # Create indexes for faster lookups
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sha256 ON images(sha256)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_phash ON images(phash)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON images(created_at)")
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def insert_image(self, metadata: Dict[str, Any]) -> bool:
        """Insert image metadata into database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Convert complex fields to JSON strings
            entities_json = json.dumps(metadata.get('entities', []))
            text_embedding_json = json.dumps(metadata.get('text_embedding', []))
            image_embedding_json = json.dumps(metadata.get('image_embedding', []))
            tags_json = json.dumps(metadata.get('tags', []))
            similar_images_json = json.dumps(metadata.get('similar_images', []))
            
            cursor.execute("""
                INSERT INTO images (
                    id, filename, filepath, thumbnail_path, sha256, phash,
                    width, height, format, size_bytes, ocr_text, entities,
                    text_embedding, image_embedding, created_at, processed_at,
                    tags, similar_images
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                metadata['id'],
                metadata['filename'],
                metadata['filepath'],
                metadata['thumbnail_path'],
                metadata['sha256'],
                metadata['phash'],
                metadata['width'],
                metadata['height'],
                metadata['format'],
                metadata['size_bytes'],
                metadata.get('ocr_text'),
                entities_json,
                text_embedding_json,
                image_embedding_json,
                metadata['created_at'],
                metadata.get('processed_at'),
                tags_json,
                similar_images_json
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"Inserted image {metadata['id']} into database")
            return True
        except sqlite3.IntegrityError as e:
            logger.warning(f"Duplicate image detected: {e}")
            return False
        except Exception as e:
            logger.error(f"Error inserting image: {e}")
            raise
    
    def get_image_by_id(self, image_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve image metadata by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM images WHERE id = ?", (image_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            metadata = dict(row)
            # Parse JSON fields
            metadata['entities'] = json.loads(metadata['entities']) if metadata['entities'] else []
            metadata['tags'] = json.loads(metadata['tags']) if metadata['tags'] else []
            metadata['similar_images'] = json.loads(metadata['similar_images']) if metadata['similar_images'] else []
            return metadata
        return None
    
    def get_image_by_sha256(self, sha256: str) -> Optional[Dict[str, Any]]:
        """Check if image with given SHA256 already exists"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM images WHERE sha256 = ?", (sha256,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_images(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get all images"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM images ORDER BY created_at DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        images = []
        for row in rows:
            metadata = dict(row)
            metadata['entities'] = json.loads(metadata['entities']) if metadata['entities'] else []
            metadata['tags'] = json.loads(metadata['tags']) if metadata['tags'] else []
            metadata['similar_images'] = json.loads(metadata['similar_images']) if metadata['similar_images'] else []
            images.append(metadata)
        
        return images
    
    def update_similar_images(self, image_id: str, similar_ids: List[str]):
        """Update similar images for a given image"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        similar_json = json.dumps(similar_ids)
        cursor.execute("UPDATE images SET similar_images = ? WHERE id = ?", (similar_json, image_id))
        
        conn.commit()
        conn.close()
        logger.info(f"Updated similar images for {image_id}")
    
    def get_embeddings(self, embedding_type: str = "image") -> List[tuple]:
        """Get all embeddings for FAISS indexing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        field = f"{embedding_type}_embedding"
        cursor.execute(f"SELECT id, {field} FROM images WHERE {field} IS NOT NULL")
        rows = cursor.fetchall()
        conn.close()
        
        embeddings = []
        for row in rows:
            image_id, embedding_json = row
            if embedding_json:
                embedding = json.loads(embedding_json)
                embeddings.append((image_id, embedding))
        
        return embeddings
