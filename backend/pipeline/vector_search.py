import faiss
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional
import pickle
import logging

logger = logging.getLogger(__name__)


class VectorSearchEngine:
    """FAISS-based vector search for images and text"""
    
    def __init__(self, 
                 index_dir: str = "data/indexes"):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        self.text_index = None
        self.image_index = None
        self.text_id_map = []  # Maps index positions to image IDs
        self.image_id_map = []
        
        logger.info("Vector search engine initialized")
    
    def build_index(self, embeddings: List[Tuple[str, List[float]]], index_type: str = "image"):
        """Build FAISS index from embeddings"""
        if not embeddings:
            logger.warning(f"No embeddings provided for {index_type} index")
            return
        
        # Extract IDs and embedding vectors
        ids = [item[0] for item in embeddings]
        vectors = np.array([item[1] for item in embeddings], dtype=np.float32)
        
        # Get dimension
        dimension = vectors.shape[1]
        
        # Create FAISS index (using L2 distance)
        index = faiss.IndexFlatL2(dimension)
        
        # Add vectors to index
        index.add(vectors)
        
        # Store index and ID mapping
        if index_type == "image":
            self.image_index = index
            self.image_id_map = ids
            logger.info(f"Built image index with {len(ids)} vectors (dim={dimension})")
        elif index_type == "text":
            self.text_index = index
            self.text_id_map = ids
            logger.info(f"Built text index with {len(ids)} vectors (dim={dimension})")
        
        # Save to disk
        self.save_index(index_type)
    
    def search(self, query_vector: List[float], k: int = 5, index_type: str = "image") -> List[Tuple[str, float]]:
        """Search for k nearest neighbors"""
        index = self.image_index if index_type == "image" else self.text_index
        id_map = self.image_id_map if index_type == "image" else self.text_id_map
        
        if index is None:
            logger.warning(f"{index_type} index not built yet")
            return []
        
        # Convert query to numpy array
        query = np.array([query_vector], dtype=np.float32)
        
        # Search
        distances, indices = index.search(query, min(k, len(id_map)))
        
        # Map indices to IDs and return with distances
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(id_map):
                # Convert L2 distance to similarity score (0-1)
                similarity = 1.0 / (1.0 + float(dist))
                results.append((id_map[idx], similarity))
        
        return results
    
    def find_similar_images(self, image_id: str, k: int = 5, index_type: str = "image") -> List[Tuple[str, float]]:
        """Find similar images given an image ID"""
        id_map = self.image_id_map if index_type == "image" else self.text_id_map
        
        if image_id not in id_map:
            logger.warning(f"Image ID {image_id} not found in index")
            return []
        
        # Get index position
        idx = id_map.index(image_id)
        
        # Get the vector
        index = self.image_index if index_type == "image" else self.text_index
        vector = index.reconstruct(int(idx))
        
        # Search (k+1 because the query itself will be in results)
        results = self.search(vector.tolist(), k=k+1, index_type=index_type)
        
        # Filter out the query image itself
        results = [(img_id, sim) for img_id, sim in results if img_id != image_id]
        
        return results[:k]
    
    def save_index(self, index_type: str = "image"):
        """Save FAISS index to disk"""
        if index_type == "image" and self.image_index:
            index_path = self.index_dir / "image_index.faiss"
            map_path = self.index_dir / "image_id_map.pkl"
            
            faiss.write_index(self.image_index, str(index_path))
            with open(map_path, 'wb') as f:
                pickle.dump(self.image_id_map, f)
            
            logger.info(f"Saved image index to {index_path}")
        
        elif index_type == "text" and self.text_index:
            index_path = self.index_dir / "text_index.faiss"
            map_path = self.index_dir / "text_id_map.pkl"
            
            faiss.write_index(self.text_index, str(index_path))
            with open(map_path, 'wb') as f:
                pickle.dump(self.text_id_map, f)
            
            logger.info(f"Saved text index to {index_path}")
    
    def load_index(self, index_type: str = "image"):
        """Load FAISS index from disk"""
        if index_type == "image":
            index_path = self.index_dir / "image_index.faiss"
            map_path = self.index_dir / "image_id_map.pkl"
            
            if index_path.exists() and map_path.exists():
                self.image_index = faiss.read_index(str(index_path))
                with open(map_path, 'rb') as f:
                    self.image_id_map = pickle.load(f)
                logger.info(f"Loaded image index from {index_path}")
            else:
                logger.warning(f"Image index not found at {index_path}")
        
        elif index_type == "text":
            index_path = self.index_dir / "text_index.faiss"
            map_path = self.index_dir / "text_id_map.pkl"
            
            if index_path.exists() and map_path.exists():
                self.text_index = faiss.read_index(str(index_path))
                with open(map_path, 'rb') as f:
                    self.text_id_map = pickle.load(f)
                logger.info(f"Loaded text index from {index_path}")
            else:
                logger.warning(f"Text index not found at {index_path}")
    
    def rebuild_indexes_from_db(self, db):
        """Rebuild FAISS indexes from database"""
        logger.info("Rebuilding indexes from database...")
        
        # Get image embeddings
        image_embeddings = db.get_embeddings("image")
        if image_embeddings:
            self.build_index(image_embeddings, "image")
        
        # Get text embeddings
        text_embeddings = db.get_embeddings("text")
        if text_embeddings:
            self.build_index(text_embeddings, "text")
        
        logger.info("Indexes rebuilt successfully")
