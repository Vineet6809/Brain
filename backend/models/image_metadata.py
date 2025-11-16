from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class ImageMetadata(BaseModel):
    """Model for storing image metadata"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    filepath: str
    thumbnail_path: str
    
    # Hashes for deduplication
    sha256: str
    phash: str
    
    # Image properties
    width: int
    height: int
    format: str
    size_bytes: int
    
    # OCR results
    ocr_text: Optional[str] = None
    
    # Named entities from OCR text
    entities: Optional[List[Dict[str, str]]] = None
    
    # Embeddings
    text_embedding: Optional[List[float]] = None
    image_embedding: Optional[List[float]] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    
    # Additional metadata
    tags: List[str] = Field(default_factory=list)
    similar_images: List[str] = Field(default_factory=list)  # List of similar image IDs
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class GraphNode(BaseModel):
    """Model for graph visualization"""
    id: str
    label: str
    thumbnail: str
    metadata: Dict[str, Any]


class GraphEdge(BaseModel):
    """Model for graph edges"""
    source: str
    target: str
    similarity: float  # 0.0 to 1.0


class Graph(BaseModel):
    """Complete graph structure"""
    nodes: List[GraphNode]
    edges: List[GraphEdge]


class IngestResponse(BaseModel):
    """Response from ingestion endpoint"""
    id: str
    filename: str
    status: str
    message: str
    duplicate: bool = False
    duplicate_of: Optional[str] = None
