"""
Tests for subtask manager utilities
"""
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
from utils.subtask_manager import (
    create_subtasks_for_product,
    create_resize_subtasks_for_product,
    create_localization_subtasks_for_product,
    update_subtask_status,
    update_subtask_validation,
    get_subtasks_by_job,
    get_subtasks_by_product,
    HERO_SUBTASKS
)
from database import SubtaskStatusEnum


class TestCreateSubtasksForProduct:
    """Tests for create_subtasks_for_product function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_subtasks_success(self, mock_session_local, sample_job_id):
        """Test successful subtask creation"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        subtask_ids = create_subtasks_for_product(sample_job_id, "Product A")
        
        assert len(subtask_ids) == len(HERO_SUBTASKS)
        assert mock_db.add.call_count == len(HERO_SUBTASKS)
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_subtasks_ordering(self, mock_session_local, sample_job_id):
        """Test that subtasks are created in correct order"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        create_subtasks_for_product(sample_job_id, "Product A")
        
        # Verify add was called for each subtask
        assert mock_db.add.call_count == len(HERO_SUBTASKS)
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_subtasks_error_handling(self, mock_session_local, sample_job_id):
        """Test error handling during subtask creation"""
        mock_db = MagicMock()
        mock_db.commit.side_effect = Exception("Database error")
        mock_session_local.return_value = mock_db
        
        with pytest.raises(Exception):
            create_subtasks_for_product(sample_job_id, "Product A")
        
        assert mock_db.rollback.called
        assert mock_db.close.called


class TestCreateResizeSubtasksForProduct:
    """Tests for create_resize_subtasks_for_product function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_resize_subtasks(self, mock_session_local, sample_job_id):
        """Test creating resize subtasks"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        aspect_ratios = ["1:1", "9:16", "4:5"]
        subtask_ids = create_resize_subtasks_for_product(
            sample_job_id, "Product A", aspect_ratios
        )
        
        assert len(subtask_ids) == len(aspect_ratios)
        assert mock_db.add.call_count == len(aspect_ratios)
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_resize_subtasks_single_ratio(self, mock_session_local, sample_job_id):
        """Test creating resize subtasks with single aspect ratio"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        aspect_ratios = ["1:1"]
        subtask_ids = create_resize_subtasks_for_product(
            sample_job_id, "Product A", aspect_ratios
        )
        
        assert len(subtask_ids) == 1
        assert mock_db.commit.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_resize_subtasks_empty_list(self, mock_session_local, sample_job_id):
        """Test creating resize subtasks with empty aspect ratios list"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        aspect_ratios = []
        subtask_ids = create_resize_subtasks_for_product(
            sample_job_id, "Product A", aspect_ratios
        )
        
        assert len(subtask_ids) == 0
        assert mock_db.commit.called


class TestCreateLocalizationSubtasksForProduct:
    """Tests for create_localization_subtasks_for_product function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_localization_subtasks(self, mock_session_local, sample_job_id):
        """Test creating localization subtasks"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        target_markets = [
            {"region": "Europe", "countries": ["France", "Germany"]},
            {"region": "Asia", "countries": ["Japan"]}
        ]
        aspect_ratios = ["1:1", "9:16"]
        
        subtask_ids = create_localization_subtasks_for_product(
            sample_job_id, "Product A", target_markets, aspect_ratios
        )
        
        # 3 countries × 2 aspect ratios = 6 subtasks
        expected_count = 3 * 2
        assert len(subtask_ids) == expected_count
        assert mock_db.add.call_count == expected_count
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_create_localization_subtasks_single_country(self, mock_session_local, sample_job_id):
        """Test creating localization subtasks for single country"""
        mock_db = MagicMock()
        mock_session_local.return_value = mock_db
        
        target_markets = [{"region": "Europe", "countries": ["France"]}]
        aspect_ratios = ["1:1"]
        
        subtask_ids = create_localization_subtasks_for_product(
            sample_job_id, "Product A", target_markets, aspect_ratios
        )
        
        assert len(subtask_ids) == 1
        assert mock_db.commit.called


class TestUpdateSubtaskStatus:
    """Tests for update_subtask_status function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_subtask_to_processing(self, mock_session_local):
        """Test updating subtask to processing status"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.started_at = None
        mock_db.query.return_value.filter.return_value.first.return_value = mock_subtask
        mock_session_local.return_value = mock_db
        
        update_subtask_status(1, SubtaskStatusEnum.PROCESSING)
        
        assert mock_subtask.status == SubtaskStatusEnum.PROCESSING
        assert mock_subtask.started_at is not None
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_subtask_to_completed(self, mock_session_local):
        """Test updating subtask to completed status"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.started_at = datetime.now()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_subtask
        mock_session_local.return_value = mock_db
        
        result_path = "/path/to/result.png"
        update_subtask_status(1, SubtaskStatusEnum.COMPLETED, result_path=result_path)
        
        assert mock_subtask.status == SubtaskStatusEnum.COMPLETED
        assert mock_subtask.result_path == result_path
        assert mock_subtask.completed_at is not None
        assert mock_subtask.duration_seconds is not None
        assert mock_db.commit.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_subtask_to_failed(self, mock_session_local):
        """Test updating subtask to failed status"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.started_at = datetime.now()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_subtask
        mock_session_local.return_value = mock_db
        
        error_message = "Test error"
        update_subtask_status(1, SubtaskStatusEnum.FAILED, error=error_message)
        
        assert mock_subtask.status == SubtaskStatusEnum.FAILED
        assert mock_subtask.error == error_message
        assert mock_subtask.completed_at is not None
        assert mock_db.commit.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_subtask_not_found(self, mock_session_local):
        """Test updating non-existent subtask"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_session_local.return_value = mock_db
        
        # Should not raise error
        update_subtask_status(999, SubtaskStatusEnum.COMPLETED)
        
        assert not mock_db.commit.called
        assert mock_db.close.called


class TestUpdateSubtaskValidation:
    """Tests for update_subtask_validation function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_validation_success(self, mock_session_local, sample_job_id):
        """Test updating subtask validation"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_subtask
        mock_session_local.return_value = mock_db
        
        update_subtask_validation(
            job_id=sample_job_id,
            product_name="Product A",
            aspect_ratio="1:1",
            country="France",
            brand_compliance="good",
            brand_compliance_comment="Follows guidelines",
            legal_content_check="good",
            legal_content_check_comment="No issues"
        )
        
        assert mock_subtask.brand_compliance == "good"
        assert mock_subtask.brand_compliance_comment == "Follows guidelines"
        assert mock_subtask.legal_content_check == "good"
        assert mock_subtask.legal_content_check_comment == "No issues"
        assert mock_db.commit.called
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_validation_bad_compliance(self, mock_session_local, sample_job_id):
        """Test updating validation with bad compliance"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_subtask
        mock_session_local.return_value = mock_db
        
        update_subtask_validation(
            job_id=sample_job_id,
            product_name="Product A",
            aspect_ratio="1:1",
            country="France",
            brand_compliance="bad",
            brand_compliance_comment="Wrong colors",
            legal_content_check="good",
            legal_content_check_comment="OK"
        )
        
        assert mock_subtask.brand_compliance == "bad"
        assert mock_subtask.brand_compliance_comment == "Wrong colors"
        assert mock_db.commit.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_update_validation_not_found(self, mock_session_local, sample_job_id):
        """Test updating validation for non-existent subtask"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_session_local.return_value = mock_db
        
        # Should not raise error
        update_subtask_validation(
            job_id=sample_job_id,
            product_name="Product A",
            aspect_ratio="1:1",
            country="France",
            brand_compliance="good",
            brand_compliance_comment="OK",
            legal_content_check="good",
            legal_content_check_comment="OK"
        )
        
        assert not mock_db.commit.called
        assert mock_db.close.called


class TestGetSubtasksByJob:
    """Tests for get_subtasks_by_job function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_get_subtasks_by_job(self, mock_session_local, sample_job_id):
        """Test getting all subtasks for a job"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.id = 1
        mock_subtask.product_name = "Product A"
        mock_subtask.task_name = "Create Background"
        mock_subtask.task_order = 1
        mock_subtask.status.value = "completed"
        mock_subtask.result_path = "/path/to/result.png"
        mock_subtask.error = None
        mock_subtask.created_at = datetime.now()
        mock_subtask.updated_at = datetime.now()
        mock_subtask.started_at = datetime.now()
        mock_subtask.completed_at = datetime.now()
        mock_subtask.duration_seconds = 5.5
        mock_subtask.brand_compliance = None
        mock_subtask.legal_content_check = None
        
        mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [mock_subtask]
        mock_session_local.return_value = mock_db
        
        result = get_subtasks_by_job(sample_job_id)
        
        assert len(result) == 1
        assert result[0]["id"] == 1
        assert result[0]["product_name"] == "Product A"
        assert result[0]["task_name"] == "Create Background"
        assert result[0]["status"] == "completed"
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_get_subtasks_with_validation(self, mock_session_local, sample_job_id):
        """Test getting subtasks with validation data"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.id = 1
        mock_subtask.product_name = "Product A"
        mock_subtask.task_name = "Localize to France"
        mock_subtask.task_order = 1
        mock_subtask.status.value = "completed"
        mock_subtask.result_path = "/path/to/result.png"
        mock_subtask.error = None
        mock_subtask.created_at = datetime.now()
        mock_subtask.updated_at = datetime.now()
        mock_subtask.started_at = datetime.now()
        mock_subtask.completed_at = datetime.now()
        mock_subtask.duration_seconds = 5.5
        mock_subtask.brand_compliance = "good"
        mock_subtask.brand_compliance_comment = "OK"
        mock_subtask.legal_content_check = "good"
        mock_subtask.legal_content_check_comment = "OK"
        
        mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [mock_subtask]
        mock_session_local.return_value = mock_db
        
        result = get_subtasks_by_job(sample_job_id)
        
        assert len(result) == 1
        assert "validation" in result[0]
        assert result[0]["validation"]["brand_compliance"] == "good"
        assert result[0]["validation"]["legal_content_check"] == "good"


class TestGetSubtasksByProduct:
    """Tests for get_subtasks_by_product function"""
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_get_subtasks_by_product(self, mock_session_local, sample_job_id):
        """Test getting subtasks for a specific product"""
        mock_db = MagicMock()
        mock_subtask = MagicMock()
        mock_subtask.id = 1
        mock_subtask.task_name = "Create Background"
        mock_subtask.task_order = 1
        mock_subtask.status.value = "completed"
        mock_subtask.result_path = "/path/to/result.png"
        mock_subtask.error = None
        mock_subtask.created_at = datetime.now()
        mock_subtask.updated_at = datetime.now()
        mock_subtask.started_at = datetime.now()
        mock_subtask.completed_at = datetime.now()
        mock_subtask.duration_seconds = 5.5
        mock_subtask.brand_compliance = None
        mock_subtask.legal_content_check = None
        
        mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [mock_subtask]
        mock_session_local.return_value = mock_db
        
        result = get_subtasks_by_product(sample_job_id, "Product A")
        
        assert len(result) == 1
        assert result[0]["id"] == 1
        assert result[0]["task_name"] == "Create Background"
        assert mock_db.close.called
    
    @patch('utils.subtask_manager.SessionLocal')
    def test_get_subtasks_by_product_empty(self, mock_session_local, sample_job_id):
        """Test getting subtasks when none exist"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []
        mock_session_local.return_value = mock_db
        
        result = get_subtasks_by_product(sample_job_id, "Product A")
        
        assert len(result) == 0
        assert mock_db.close.called

