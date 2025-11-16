import pytest
import sys
from pathlib import Path
from PIL import Image
import io

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)


def create_test_image():
    """Create a simple test image"""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/api/")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "healthy"


def test_ingest_image():
    """Test image ingestion"""
    # Create test image
    img_bytes = create_test_image()
    
    # Upload image
    response = client.post(
        "/api/ingest",
        files={"file": ("test_image.png", img_bytes, "image/png")}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "id" in data
    assert "filename" in data
    assert "status" in data
    assert data["filename"] == "test_image.png"
    
    return data["id"]


def test_get_node():
    """Test getting node metadata"""
    # First ingest an image
    image_id = test_ingest_image()
    
    # Get node metadata
    response = client.get(f"/api/node/{image_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == image_id
    assert "filename" in data
    assert "width" in data
    assert "height" in data


def test_get_thumbnail():
    """Test getting thumbnail"""
    # First ingest an image
    image_id = test_ingest_image()
    
    # Get thumbnail
    response = client.get(f"/api/thumbnail/{image_id}")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_list_images():
    """Test listing images"""
    response = client.get("/api/images")
    assert response.status_code == 200
    
    data = response.json()
    assert "images" in data
    assert "count" in data
    assert isinstance(data["images"], list)


def test_duplicate_detection():
    """Test duplicate image detection"""
    # Create and upload first image
    img_bytes1 = create_test_image()
    response1 = client.post(
        "/api/ingest",
        files={"file": ("test_dup1.png", img_bytes1, "image/png")}
    )
    assert response1.status_code == 200
    
    # Upload same image again
    img_bytes2 = create_test_image()
    response2 = client.post(
        "/api/ingest",
        files={"file": ("test_dup2.png", img_bytes2, "image/png")}
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    assert data2["duplicate"] == True
    assert "duplicate_of" in data2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
