"""
Tests for job manager utilities
"""
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
from utils.job_manager import (
    create_job, update_job_progress, complete_job, fail_job, get_job
)
from database import Job, Campaign, JobStatusEnum


class TestCreateJob:
    """Tests for create_job function"""
    
    @patch('utils.job_manager.SessionLocal')
    def test_create_job_success(self, mock_session_local, sample_campaign_data):
        """Test successful job creation"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        job_id = create_job(sample_campaign_data, total_creatives=10)
        
        assert job_id is not None
        assert len(job_id) == 36  # UUID format
        assert mock_db.add.call_count == 2  # Campaign + Job
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_create_job_with_products(self, mock_session_local, sample_campaign_data):
        """Test job creation with multiple products"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        # Calculate expected creatives: 2 products × 3 countries × 3 aspect ratios = 18
        total_countries = sum(len(m.countries) for m in sample_campaign_data.target_markets)
        expected_creatives = len(sample_campaign_data.products) * total_countries * len(sample_campaign_data.aspect_ratios)
        
        job_id = create_job(sample_campaign_data, total_creatives=expected_creatives)
        
        assert job_id is not None
        assert mock_db.commit.called


class TestUpdateJobProgress:
    """Tests for update_job_progress function"""
    
    @patch('utils.job_manager.SessionLocal')
    def test_update_job_progress(self, mock_session_local, sample_job_id):
        """Test updating job progress"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        update_job_progress(sample_job_id, progress=50, current_task="Generating images")
        
        assert mock_job.progress == 50
        assert mock_job.current_task == "Generating images"
        assert mock_job.status == JobStatusEnum.PROCESSING
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_update_job_progress_with_completed(self, mock_session_local, sample_job_id):
        """Test updating job progress with completed count"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        update_job_progress(sample_job_id, progress=75, current_task="Finalizing", completed=15)
        
        assert mock_job.progress == 75
        assert mock_job.completed_creatives == 15
        assert mock_db.commit.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_update_job_progress_job_not_found(self, mock_session_local, sample_job_id):
        """Test updating progress for non-existent job"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_session_local.return_value = mock_db
        
        # Should not raise error
        update_job_progress(sample_job_id, progress=50, current_task="Test")
        
        assert not mock_db.commit.called
        assert mock_db.close.called


class TestCompleteJob:
    """Tests for complete_job function"""
    
    @patch('utils.job_manager.SessionLocal')
    def test_complete_job(self, mock_session_local, sample_job_id):
        """Test completing a job"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        outputs = [
            {"product": "Product A", "path": "/path/to/image.png", "type": "hero"}
        ]
        
        complete_job(sample_job_id, outputs)
        
        assert mock_job.status == JobStatusEnum.COMPLETED
        assert mock_job.progress == 100
        assert mock_job.outputs == outputs
        assert mock_job.completed_at is not None
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_complete_job_with_multiple_outputs(self, mock_session_local, sample_job_id):
        """Test completing job with multiple outputs"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        outputs = [
            {"product": "Product A", "path": "/path/to/hero.png", "type": "hero"},
            {"product": "Product A", "path": "/path/to/resized.png", "type": "resized", "aspect_ratio": "1:1"},
            {"product": "Product A", "path": "/path/to/localized.png", "type": "localized", "country": "France"}
        ]
        
        complete_job(sample_job_id, outputs)
        
        assert mock_job.outputs == outputs
        assert len(mock_job.outputs) == 3


class TestFailJob:
    """Tests for fail_job function"""
    
    @patch('utils.job_manager.SessionLocal')
    def test_fail_job(self, mock_session_local, sample_job_id):
        """Test failing a job"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        error_message = "Test error occurred"
        fail_job(sample_job_id, error_message)
        
        assert mock_job.status == JobStatusEnum.FAILED
        assert mock_job.error == error_message
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_fail_job_not_found(self, mock_session_local, sample_job_id):
        """Test failing a non-existent job"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_session_local.return_value = mock_db
        
        # Should not raise error
        fail_job(sample_job_id, "Error")
        
        assert not mock_db.commit.called
        assert mock_db.close.called


class TestGetJob:
    """Tests for get_job function"""
    
    @patch('utils.job_manager.SessionLocal')
    def test_get_job_success(self, mock_session_local, sample_job_id):
        """Test getting job details"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_job.job_id = sample_job_id
        mock_job.campaign_name = "Test Campaign"
        mock_job.status.value = "processing"
        mock_job.progress = 50
        mock_job.total_creatives = 10
        mock_job.completed_creatives = 5
        mock_job.current_task = "Generating images"
        mock_job.outputs = []
        mock_job.error = None
        mock_job.created_at = datetime.now()
        mock_job.completed_at = None
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        result = get_job(sample_job_id)
        
        assert result is not None
        assert result["job_id"] == sample_job_id
        assert result["campaign_name"] == "Test Campaign"
        assert result["status"] == "processing"
        assert result["progress"] == 50
        assert result["total_creatives"] == 10
        assert result["completed_creatives"] == 5
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_get_job_not_found(self, mock_session_local, sample_job_id):
        """Test getting non-existent job"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_session_local.return_value = mock_db
        
        result = get_job(sample_job_id)
        
        assert result is None
        assert mock_db.close.called
    
    @patch('utils.job_manager.SessionLocal')
    def test_get_job_with_completed_at(self, mock_session_local, sample_job_id):
        """Test getting completed job with completed_at timestamp"""
        mock_db = MagicMock()
        mock_job = MagicMock()
        mock_job.job_id = sample_job_id
        mock_job.campaign_name = "Test Campaign"
        mock_job.status.value = "completed"
        mock_job.progress = 100
        mock_job.total_creatives = 10
        mock_job.completed_creatives = 10
        mock_job.current_task = None
        mock_job.outputs = []
        mock_job.error = None
        mock_job.created_at = datetime.now()
        mock_job.completed_at = datetime.now()
        
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job
        mock_session_local.return_value = mock_db
        
        result = get_job(sample_job_id)
        
        assert result is not None
        assert result["status"] == "completed"
        assert result["completed_at"] is not None

