from fastapi import FastAPI, File, UploadFile, HTTPException, APIRouter
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import logging
import uuid
import sys
from typing import List

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.storage.db import ImageDatabase
from backend.storage.file_storage import FileStorage
from backend.pipeline.ingestion import ImageIngestionPipeline
from backend.pipeline.vector_search import VectorSearchEngine
from backend.pipeline.graph_builder import GraphBuilder
from backend.models.image_metadata import IngestResponse, Graph

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize components
db = ImageDatabase()
file_storage = FileStorage()
pipeline = ImageIngestionPipeline()
vector_search = VectorSearchEngine()
graph_builder = GraphBuilder(similarity_threshold=0.3)

# Load existing indexes if available
try:
    vector_search.load_index("image")
    vector_search.load_index("text")
    logger.info("Loaded existing FAISS indexes")
except Exception as e:
    logger.info(f"No existing indexes found: {e}")

# Create FastAPI app
app = FastAPI(title="Image Ingestion & Graph API", version="1.0.0")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api_router.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Image Ingestion & Graph API",
        "version": "1.0.0"
    }


@api_router.post("/ingest", response_model=IngestResponse)
async def ingest_image(file: UploadFile = File(...)):
    """
    Ingest a new image
    
    - Computes SHA256 and pHash
    - Checks for duplicates
    - Performs OCR
    - Generates embeddings
    - Stores in database
    - Creates thumbnail
    """
    try:
        logger.info(f"Ingesting image: {file.filename}")
        
        # Read file content
        content = await file.read()
        
        # Generate unique ID
        image_id = str(uuid.uuid4())
        
        # Save image to disk
        safe_filename = f"{image_id}_{file.filename}"
        image_path = file_storage.save_image(content, safe_filename)
        
        # Process image through pipeline
        metadata = pipeline.process_image(image_path, file.filename, image_id)
        
        # Check for duplicate by SHA256
        existing = db.get_image_by_sha256(metadata['sha256'])
        if existing:
            logger.info(f"Duplicate detected: {file.filename}")
            return IngestResponse(
                id=existing['id'],
                filename=file.filename,
                status="duplicate",
                message="Image already exists in database",
                duplicate=True,
                duplicate_of=existing['id']
            )
        
        # Create thumbnail
        thumbnail_path = file_storage.create_thumbnail(image_path)
        metadata['thumbnail_path'] = thumbnail_path
        
        # Save metadata to database
        db.insert_image(metadata)
        
        # Save metadata as JSON
        pipeline.save_metadata_json(metadata)
        
        # Rebuild FAISS indexes (in production, do this asynchronously)
        try:
            vector_search.rebuild_indexes_from_db(db)
        except Exception as e:
            logger.warning(f"Failed to rebuild indexes: {e}")
        
        logger.info(f"✓ Successfully ingested: {file.filename}")
        
        return IngestResponse(
            id=image_id,
            filename=file.filename,
            status="success",
            message="Image ingested successfully"
        )
        
    except Exception as e:
        logger.error(f"Error ingesting image: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/node/{image_id}")
async def get_node(image_id: str):
    """Get metadata for a specific image node"""
    try:
        metadata = db.get_image_by_id(image_id)
        
        if not metadata:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Don't return embeddings (too large)
        metadata.pop('text_embedding', None)
        metadata.pop('image_embedding', None)
        
        return metadata
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving node: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/thumbnail/{image_id}")
async def get_thumbnail(image_id: str):
    """Serve thumbnail for an image"""
    try:
        metadata = db.get_image_by_id(image_id)
        
        if not metadata:
            raise HTTPException(status_code=404, detail="Image not found")
        
        thumbnail_path = Path(metadata['thumbnail_path'])
        
        if not thumbnail_path.exists():
            raise HTTPException(status_code=404, detail="Thumbnail not found")
        
        return FileResponse(thumbnail_path, media_type="image/jpeg")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving thumbnail: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/graph", response_model=Graph)
async def get_graph():
    """
    Get complete graph structure with all nodes and edges
    
    Builds graph based on image similarities using FAISS
    """
    try:
        logger.info("Building graph...")
        
        # Build graph
        graph = graph_builder.build_graph(db, vector_search, max_edges_per_node=5)
        
        # Export to JSON file
        graph_builder.export_graph_json(graph)
        
        logger.info(f"Graph built: {len(graph.nodes)} nodes, {len(graph.edges)} edges")
        
        return graph
        
    except Exception as e:
        logger.error(f"Error building graph: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/images")
async def list_images(limit: int = 100):
    """List all images with metadata"""
    try:
        images = db.get_all_images(limit=limit)
        
        # Remove embeddings to reduce response size
        for img in images:
            img.pop('text_embedding', None)
            img.pop('image_embedding', None)
        
        return {"images": images, "count": len(images)}
        
    except Exception as e:
        logger.error(f"Error listing images: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.post("/rebuild-indexes")
async def rebuild_indexes():
    """Manually trigger index rebuild"""
    try:
        vector_search.rebuild_indexes_from_db(db)
        return {"status": "success", "message": "Indexes rebuilt successfully"}
    except Exception as e:
        logger.error(f"Error rebuilding indexes: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Include the API router
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
