"""
Tests for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock, AsyncMock
import base64
from datetime import datetime
from main import app
from models import JobStatus


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


@pytest.fixture
def mock_image_data():
    """Mock base64 image data"""
    return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="


class TestRootEndpoint:
    """Tests for root endpoint"""
    
    def test_root_endpoint(self, client):
        """Test GET /"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["message"] == "Genga Studio API"


class TestHealthEndpoint:
    """Tests for health endpoint"""
    
    def test_health_endpoint(self, client):
        """Test GET /health"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestCreateCampaignEndpoint:
    """Tests for campaign creation endpoint"""
    
    @patch('main.create_job')
    @patch('main.process_campaign')
    def test_create_campaign_success(self, mock_process, mock_create_job, client, sample_campaign_data):
        """Test POST /api/campaign"""
        mock_create_job.return_value = "test-job-123"
        
        response = client.post("/api/campaign", json=sample_campaign_data.dict())
        
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == "test-job-123"
        assert data["status"] == JobStatus.PENDING
        assert "total_creatives" in data
        assert mock_create_job.called
    
    @patch('main.process_campaign')
    @patch('main.create_job')
    def test_create_campaign_with_base64_images(self, mock_create_job, mock_process, client, sample_campaign_data, mock_image_data):
        """Test campaign creation with base64 encoded images"""
        mock_create_job.return_value = "test-job-123"
        
        # Add base64 images
        campaign_dict = sample_campaign_data.dict()
        campaign_dict["products"][0]["image"] = mock_image_data
        campaign_dict["brand_guidelines"]["logo_path"] = mock_image_data
        
        response = client.post("/api/campaign", json=campaign_dict)
        
        assert response.status_code == 200
        assert mock_create_job.called
    
    def test_create_campaign_invalid_data(self, client):
        """Test campaign creation with invalid data"""
        invalid_data = {"campaign_name": "Test"}
        
        response = client.post("/api/campaign", json=invalid_data)
        
        assert response.status_code == 422  # Validation error
    
    @patch('main.process_campaign')
    @patch('main.create_job')
    def test_create_campaign_calculates_total_creatives(self, mock_create_job, mock_process, client, sample_campaign_data):
        """Test that total creatives is calculated correctly"""
        mock_create_job.return_value = "test-job-123"
        
        response = client.post("/api/campaign", json=sample_campaign_data.dict())
        
        assert response.status_code == 200
        data = response.json()
        
        # 2 products × 3 countries × 3 aspect ratios = 18
        expected_creatives = 2 * 3 * 3
        assert data["total_creatives"] == expected_creatives


class TestGetCampaignStatusEndpoint:
    """Tests for campaign status endpoint"""
    
    @patch('main.get_job')
    def test_get_campaign_status_success(self, mock_get_job, client):
        """Test GET /api/campaign/{job_id}"""
        mock_get_job.return_value = {
            "job_id": "test-job-123",
            "campaign_name": "Test Campaign",
            "status": "processing",
            "progress": 50,
            "total_creatives": 10,
            "completed_creatives": 5,
            "current_task": "Generating images",
            "outputs": [],
            "error": None,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        
        response = client.get("/api/campaign/test-job-123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == "test-job-123"
        assert data["status"] == "processing"
        assert data["progress"] == 50
    
    @patch('main.get_job')
    def test_get_campaign_status_not_found(self, mock_get_job, client):
        """Test getting status for non-existent campaign"""
        mock_get_job.return_value = None
        
        response = client.get("/api/campaign/nonexistent-job")
        
        assert response.status_code == 200
        data = response.json()
        assert "error" in data


class TestListCampaignsEndpoint:
    """Tests for list campaigns endpoint"""
    
    def test_list_campaigns_endpoint_exists(self, client):
        """Test that /api/campaigns endpoint exists"""
        response = client.get("/api/campaigns")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestGetCampaignDetailsEndpoint:
    """Tests for campaign details endpoint"""
    
    def test_get_campaign_details_not_found(self, client):
        """Test getting details for non-existent campaign"""
        response = client.get("/api/campaign/nonexistent/details")
        
        assert response.status_code == 200
        data = response.json()
        assert "error" in data


class TestGetCampaignHeroesEndpoint:
    """Tests for campaign heroes endpoint"""
    
    @patch('main.STORAGE_DIR')
    def test_get_campaign_heroes_empty(self, mock_storage_dir, client, temp_storage_dir):
        """Test GET /api/campaign/{campaign_id}/heroes with no heroes"""
        mock_storage_dir.__truediv__ = lambda self, other: temp_storage_dir / other
        
        response = client.get("/api/campaign/campaign-123/heroes")
        
        assert response.status_code == 200
        data = response.json()
        assert "heroes" in data
        assert len(data["heroes"]) == 0
    
    @patch('main.STORAGE_DIR')
    def test_get_campaign_heroes_with_images(self, mock_storage_dir, client, temp_storage_dir, create_test_image):
        """Test GET /api/campaign/{campaign_id}/heroes with images"""
        campaign_id = "campaign-123"
        heroes_dir = temp_storage_dir / "outputs" / campaign_id / "heroes"
        heroes_dir.mkdir(parents=True, exist_ok=True)
        
        # Create test hero images
        (heroes_dir / "ProductA_France.png").write_bytes(b"fake_image")
        (heroes_dir / "ProductB_Germany.png").write_bytes(b"fake_image")
        
        mock_storage_dir.__truediv__ = lambda self, other: temp_storage_dir / other
        
        response = client.get(f"/api/campaign/{campaign_id}/heroes")
        
        assert response.status_code == 200
        data = response.json()
        assert "heroes" in data
        assert len(data["heroes"]) == 2


class TestGetCampaignResizedEndpoint:
    """Tests for campaign resized images endpoint"""
    
    @patch('main.STORAGE_DIR')
    def test_get_campaign_resized_empty(self, mock_storage_dir, client, temp_storage_dir):
        """Test GET /api/campaign/{campaign_id}/resized with no images"""
        mock_storage_dir.__truediv__ = lambda self, other: temp_storage_dir / other
        
        response = client.get("/api/campaign/campaign-123/resized")
        
        assert response.status_code == 200
        data = response.json()
        assert "resized" in data
        assert len(data["resized"]) == 0


class TestDeleteCampaignEndpoint:
    """Tests for delete campaign endpoint"""
    
    def test_delete_campaign_not_found(self, client):
        """Test deleting non-existent campaign"""
        response = client.delete("/api/campaign/nonexistent")
        
        assert response.status_code == 200
        data = response.json()
        assert "error" in data


class TestGetCampaignSubtasksEndpoint:
    """Tests for campaign subtasks endpoint"""
    
    def test_get_campaign_subtasks_endpoint_exists(self, client):
        """Test that subtasks endpoint exists"""
        response = client.get("/api/campaign/test-id/subtasks")
        assert response.status_code == 200
        assert "subtasks" in response.json()
    
    def test_get_product_subtasks_endpoint_exists(self, client):
        """Test that product subtasks endpoint exists"""
        response = client.get("/api/campaign/test-id/subtasks/Product%20A")
        assert response.status_code == 200
        assert "product" in response.json()
        assert "subtasks" in response.json()

