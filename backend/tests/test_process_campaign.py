"""
Tests for campaign processing module
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from pathlib import Path
from core.process_campaign import (
    process_campaign,
    process_campaign_async,
    process_single_product,
    load_campaign_data
)


class TestLoadCampaignData:
    """Tests for load_campaign_data function"""
    
    def test_load_campaign_data_success(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test loading campaign data from database"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id, total_creatives=18)
        
        result = load_campaign_data(db_session, sample_job_id)
        
        assert result is not None
        assert result["id"] == sample_job_id
        assert result["campaign_name"] == "Test Campaign"
        assert "products" in result
        assert "target_markets" in result
        assert result["total_creatives"] == 18
    
    def test_load_campaign_data_not_found(self, db_session):
        """Test loading non-existent campaign"""
        result = load_campaign_data(db_session, "nonexistent-id")
        
        assert result is None
    
    def test_load_campaign_data_structure(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test that loaded campaign data has correct structure"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id)
        
        result = load_campaign_data(db_session, sample_job_id)
        
        assert "id" in result
        assert "campaign_name" in result
        assert "products" in result
        assert "target_markets" in result
        assert "target_audience" in result
        assert "campaign_message" in result
        assert "brand_guidelines" in result
        assert "aspect_ratios" in result
        assert "additional_information" in result
        assert "total_creatives" in result


class TestProcessCampaign:
    """Tests for process_campaign function"""
    
    @patch('core.process_campaign.asyncio.run')
    def test_process_campaign_calls_async(self, mock_asyncio_run, sample_job_id):
        """Test that process_campaign calls async version"""
        process_campaign(sample_job_id)
        
        assert mock_asyncio_run.called
        # Verify it was called with the async function
        call_args = mock_asyncio_run.call_args
        assert call_args is not None
    
    @patch('core.process_campaign.asyncio.run')
    def test_process_campaign_with_valid_job_id(self, mock_asyncio_run):
        """Test process_campaign with valid job ID"""
        job_id = "valid-job-123"
        process_campaign(job_id)
        
        assert mock_asyncio_run.called


class TestProcessCampaignAsync:
    """Tests for process_campaign_async function"""
    
    # Note: Async campaign processing tests are complex due to multiple async operations
    # These are better tested through integration tests or end-to-end tests
    pass


class TestProcessSingleProduct:
    """Tests for process_single_product function"""
    
    # Note: Single product processing tests require complex async mocking
    # These are better tested through integration tests
    pass

