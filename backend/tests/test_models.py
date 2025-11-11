"""
Tests for Pydantic models
"""
import pytest
from pydantic import ValidationError
from models import (
    Product, TargetMarket, TargetAudience, BrandGuidelines,
    CampaignData, JobResponse, JobStatus, AspectRatio
)


class TestProduct:
    """Tests for Product model"""
    
    def test_product_creation(self):
        """Test creating a product"""
        product = Product(name="Test Product", image="path/to/image.png")
        assert product.name == "Test Product"
        assert product.image == "path/to/image.png"
    
    def test_product_without_image(self):
        """Test creating a product without image"""
        product = Product(name="Test Product")
        assert product.name == "Test Product"
        assert product.image is None
    
    def test_product_missing_name(self):
        """Test that product requires name"""
        with pytest.raises(ValidationError):
            Product()


class TestTargetMarket:
    """Tests for TargetMarket model"""
    
    def test_target_market_creation(self):
        """Test creating a target market"""
        market = TargetMarket(region="Europe", countries=["France", "Germany"])
        assert market.region == "Europe"
        assert len(market.countries) == 2
        assert "France" in market.countries
    
    def test_target_market_empty_countries(self):
        """Test target market with empty countries list"""
        market = TargetMarket(region="Asia", countries=[])
        assert market.region == "Asia"
        assert len(market.countries) == 0
    
    def test_target_market_missing_fields(self):
        """Test that target market requires all fields"""
        with pytest.raises(ValidationError):
            TargetMarket(region="Europe")


class TestTargetAudience:
    """Tests for TargetAudience model"""
    
    def test_target_audience_creation(self):
        """Test creating a target audience"""
        audience = TargetAudience(
            age="25-45",
            profile="Professionals",
            interests="Technology"
        )
        assert audience.age == "25-45"
        assert audience.profile == "Professionals"
        assert audience.interests == "Technology"
    
    def test_target_audience_missing_fields(self):
        """Test that target audience requires all fields"""
        with pytest.raises(ValidationError):
            TargetAudience(age="25-45", profile="Professionals")


class TestBrandGuidelines:
    """Tests for BrandGuidelines model"""
    
    def test_brand_guidelines_creation(self):
        """Test creating brand guidelines"""
        guidelines = BrandGuidelines(
            primary_color="#FF5733",
            secondary_color="#33FF57",
            logo_placement="top-right",
            logo_path="path/to/logo.png"
        )
        assert guidelines.primary_color == "#FF5733"
        assert guidelines.secondary_color == "#33FF57"
        assert guidelines.logo_placement == "top-right"
        assert guidelines.logo_path == "path/to/logo.png"
    
    def test_brand_guidelines_without_logo(self):
        """Test brand guidelines without logo path"""
        guidelines = BrandGuidelines(
            primary_color="#FF5733",
            secondary_color="#33FF57",
            logo_placement="top-right"
        )
        assert guidelines.logo_path is None
    
    def test_brand_guidelines_missing_fields(self):
        """Test that brand guidelines requires mandatory fields"""
        with pytest.raises(ValidationError):
            BrandGuidelines(primary_color="#FF5733")


class TestCampaignData:
    """Tests for CampaignData model"""
    
    def test_campaign_data_creation(self, sample_campaign_data):
        """Test creating campaign data"""
        assert sample_campaign_data.campaign_name == "Test Campaign"
        assert len(sample_campaign_data.products) == 2
        assert len(sample_campaign_data.target_markets) == 2
        assert len(sample_campaign_data.aspect_ratios) == 3
    
    def test_campaign_data_validation(self):
        """Test campaign data validation"""
        with pytest.raises(ValidationError):
            CampaignData(campaign_name="Test")
    
    def test_campaign_data_optional_fields(self, sample_campaign_data):
        """Test optional fields in campaign data"""
        assert sample_campaign_data.additional_information == "Focus on sustainability"
        
        # Create without optional field
        campaign = CampaignData(
            campaign_name="Test",
            products=sample_campaign_data.products,
            target_markets=sample_campaign_data.target_markets,
            target_audience=sample_campaign_data.target_audience,
            campaign_message="Test message",
            brand_guidelines=sample_campaign_data.brand_guidelines,
            aspect_ratios=["1:1"]
        )
        assert campaign.additional_information is None


class TestJobResponse:
    """Tests for JobResponse model"""
    
    def test_job_response_creation(self):
        """Test creating a job response"""
        response = JobResponse(
            job_id="test-job-123",
            status=JobStatus.PENDING,
            message="Job created",
            total_creatives=10
        )
        assert response.job_id == "test-job-123"
        assert response.status == JobStatus.PENDING
        assert response.message == "Job created"
        assert response.total_creatives == 10
    
    def test_job_response_status_enum(self):
        """Test job status enum values"""
        assert JobStatus.PENDING == "pending"
        assert JobStatus.PROCESSING == "processing"
        assert JobStatus.COMPLETED == "completed"
        assert JobStatus.FAILED == "failed"


class TestAspectRatio:
    """Tests for AspectRatio enum"""
    
    def test_aspect_ratio_values(self):
        """Test aspect ratio enum values"""
        assert AspectRatio.SQUARE == "1:1"
        assert AspectRatio.PORTRAIT == "9:16"
        assert AspectRatio.LANDSCAPE == "16:9"
        assert AspectRatio.STORY == "4:5"
    
    def test_aspect_ratio_in_list(self):
        """Test using aspect ratios in a list"""
        ratios = [AspectRatio.SQUARE, AspectRatio.PORTRAIT]
        assert len(ratios) == 2
        assert "1:1" in [r.value for r in ratios]

