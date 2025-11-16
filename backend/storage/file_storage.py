import shutil
from pathlib import Path
from PIL import Image
import logging

logger = logging.getLogger(__name__)


class FileStorage:
    """Handles file storage for images and thumbnails"""
    
    def __init__(self, 
                 images_dir: str = "data/images",
                 thumbnails_dir: str = "data/thumbnails",
                 metadata_dir: str = "data/metadata"):
        self.images_dir = Path(images_dir)
        self.thumbnails_dir = Path(thumbnails_dir)
        self.metadata_dir = Path(metadata_dir)
        
        # Create directories
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.thumbnails_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("File storage initialized")
    
    def save_image(self, image_data: bytes, filename: str) -> str:
        """Save uploaded image to disk"""
        filepath = self.images_dir / filename
        
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        logger.info(f"Saved image to {filepath}")
        return str(filepath)
    
    def create_thumbnail(self, image_path: str, thumbnail_size: tuple = (200, 200)) -> str:
        """Create thumbnail from image"""
        image = Image.open(image_path)
        
        # Create thumbnail
        image.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
        
        # Generate thumbnail filename
        original_name = Path(image_path).stem
        thumbnail_name = f"{original_name}_thumb.jpg"
        thumbnail_path = self.thumbnails_dir / thumbnail_name
        
        # Save thumbnail
        image.save(thumbnail_path, "JPEG", quality=85)
        
        logger.info(f"Created thumbnail at {thumbnail_path}")
        return str(thumbnail_path)
    
    def get_image_path(self, filename: str) -> Path:
        """Get full path for an image"""
        return self.images_dir / filename
    
    def get_thumbnail_path(self, thumbnail_name: str) -> Path:
        """Get full path for a thumbnail"""
        return self.thumbnails_dir / thumbnail_name
