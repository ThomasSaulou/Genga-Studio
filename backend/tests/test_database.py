"""
Tests for database models and operations
"""
import pytest
from datetime import datetime
from database import Campaign, Job, Subtask, JobStatusEnum, SubtaskStatusEnum


class TestCampaignModel:
    """Tests for Campaign database model"""
    
    def test_create_campaign(self, db_session, sample_campaign_data, sample_job_id):
        """Test creating a campaign in database"""
        campaign = Campaign(
            id=sample_job_id,
            campaign_name=sample_campaign_data.campaign_name,
            products=[p.dict() for p in sample_campaign_data.products],
            target_markets=[m.dict() for m in sample_campaign_data.target_markets],
            target_audience=sample_campaign_data.target_audience.dict(),
            campaign_message=sample_campaign_data.campaign_message,
            brand_guidelines=sample_campaign_data.brand_guidelines.dict(),
            aspect_ratios=sample_campaign_data.aspect_ratios,
            additional_information=sample_campaign_data.additional_information
        )
        
        db_session.add(campaign)
        db_session.commit()
        
        # Retrieve and verify
        retrieved = db_session.query(Campaign).filter(Campaign.id == sample_job_id).first()
        assert retrieved is not None
        assert retrieved.campaign_name == "Test Campaign"
        assert len(retrieved.products) == 2
        assert len(retrieved.target_markets) == 2
        assert retrieved.created_at is not None
    
    def test_campaign_json_fields(self, db_session, sample_job_id):
        """Test JSON fields in campaign"""
        campaign = Campaign(
            id=sample_job_id,
            campaign_name="JSON Test",
            products=[{"name": "Product 1", "image": "path.png"}],
            target_markets=[{"region": "Europe", "countries": ["France"]}],
            target_audience={"age": "25-45", "profile": "Test", "interests": "Tech"},
            campaign_message="Test message",
            brand_guidelines={"primary_color": "#FF0000", "secondary_color": "#00FF00", "logo_placement": "top"},
            aspect_ratios=["1:1", "9:16"]
        )
        
        db_session.add(campaign)
        db_session.commit()
        
        retrieved = db_session.query(Campaign).filter(Campaign.id == sample_job_id).first()
        assert isinstance(retrieved.products, list)
        assert retrieved.products[0]["name"] == "Product 1"
        assert isinstance(retrieved.aspect_ratios, list)
        assert "1:1" in retrieved.aspect_ratios


class TestJobModel:
    """Tests for Job database model"""
    
    def test_create_job(self, db_session, create_test_campaign, sample_job_id):
        """Test creating a job in database"""
        # Create campaign first
        create_test_campaign(job_id=sample_job_id)
        
        job = Job(
            job_id=sample_job_id,
            campaign_id=sample_job_id,
            campaign_name="Test Campaign",
            status=JobStatusEnum.PENDING,
            total_creatives=10,
            progress=0,
            completed_creatives=0,
            outputs=[]
        )
        
        db_session.add(job)
        db_session.commit()
        
        # Retrieve and verify
        retrieved = db_session.query(Job).filter(Job.job_id == sample_job_id).first()
        assert retrieved is not None
        assert retrieved.campaign_name == "Test Campaign"
        assert retrieved.status == JobStatusEnum.PENDING
        assert retrieved.total_creatives == 10
        assert retrieved.progress == 0
    
    def test_job_status_transitions(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test job status transitions"""
        create_test_campaign(job_id=sample_job_id)
        job = create_test_job(job_id=sample_job_id)
        
        # Update to processing
        job.status = JobStatusEnum.PROCESSING
        job.progress = 50
        db_session.commit()
        
        retrieved = db_session.query(Job).filter(Job.job_id == sample_job_id).first()
        assert retrieved.status == JobStatusEnum.PROCESSING
        assert retrieved.progress == 50
        
        # Update to completed
        job.status = JobStatusEnum.COMPLETED
        job.progress = 100
        job.completed_at = datetime.now()
        db_session.commit()
        
        retrieved = db_session.query(Job).filter(Job.job_id == sample_job_id).first()
        assert retrieved.status == JobStatusEnum.COMPLETED
        assert retrieved.progress == 100
        assert retrieved.completed_at is not None
    
    def test_job_error_handling(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test job error handling"""
        create_test_campaign(job_id=sample_job_id)
        job = create_test_job(job_id=sample_job_id)
        
        job.status = JobStatusEnum.FAILED
        job.error = "Test error message"
        db_session.commit()
        
        retrieved = db_session.query(Job).filter(Job.job_id == sample_job_id).first()
        assert retrieved.status == JobStatusEnum.FAILED
        assert retrieved.error == "Test error message"
    
    def test_job_campaign_relationship(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test relationship between job and campaign"""
        campaign = create_test_campaign(job_id=sample_job_id)
        job = create_test_job(job_id=sample_job_id, campaign_id=sample_job_id)
        
        # Access relationship
        assert job.campaign is not None
        assert job.campaign.id == campaign.id
        assert campaign.job is not None
        assert campaign.job.job_id == job.job_id


class TestSubtaskModel:
    """Tests for Subtask database model"""
    
    def test_create_subtask(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test creating a subtask"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id)
        
        subtask = Subtask(
            job_id=sample_job_id,
            product_name="Product A",
            task_name="Create Background",
            task_order=1,
            status=SubtaskStatusEnum.PENDING
        )
        
        db_session.add(subtask)
        db_session.commit()
        
        retrieved = db_session.query(Subtask).filter(Subtask.job_id == sample_job_id).first()
        assert retrieved is not None
        assert retrieved.product_name == "Product A"
        assert retrieved.task_name == "Create Background"
        assert retrieved.status == SubtaskStatusEnum.PENDING
    
    def test_subtask_status_transitions(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test subtask status transitions"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id)
        
        subtask = Subtask(
            job_id=sample_job_id,
            product_name="Product A",
            task_name="Create Background",
            task_order=1,
            status=SubtaskStatusEnum.PENDING
        )
        db_session.add(subtask)
        db_session.commit()
        
        # Update to processing
        subtask.status = SubtaskStatusEnum.PROCESSING
        subtask.started_at = datetime.now()
        db_session.commit()
        
        assert subtask.status == SubtaskStatusEnum.PROCESSING
        assert subtask.started_at is not None
        
        # Update to completed
        subtask.status = SubtaskStatusEnum.COMPLETED
        subtask.completed_at = datetime.now()
        subtask.duration_seconds = 5.5
        subtask.result_path = "/path/to/result.png"
        db_session.commit()
        
        assert subtask.status == SubtaskStatusEnum.COMPLETED
        assert subtask.completed_at is not None
        assert subtask.duration_seconds == 5.5
        assert subtask.result_path == "/path/to/result.png"
    
    def test_subtask_validation_fields(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test subtask validation fields"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id)
        
        subtask = Subtask(
            job_id=sample_job_id,
            product_name="Product A",
            task_name="Localize to France",
            task_order=1,
            status=SubtaskStatusEnum.COMPLETED,
            brand_compliance="good",
            brand_compliance_comment="Follows brand guidelines",
            legal_content_check="good",
            legal_content_check_comment="No legal issues"
        )
        db_session.add(subtask)
        db_session.commit()
        
        retrieved = db_session.query(Subtask).filter(Subtask.job_id == sample_job_id).first()
        assert retrieved.brand_compliance == "good"
        assert retrieved.brand_compliance_comment == "Follows brand guidelines"
        assert retrieved.legal_content_check == "good"
        assert retrieved.legal_content_check_comment == "No legal issues"
    
    def test_subtask_job_relationship(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test relationship between subtask and job"""
        create_test_campaign(job_id=sample_job_id)
        job = create_test_job(job_id=sample_job_id)
        
        subtask = Subtask(
            job_id=sample_job_id,
            product_name="Product A",
            task_name="Create Background",
            task_order=1,
            status=SubtaskStatusEnum.PENDING
        )
        db_session.add(subtask)
        db_session.commit()
        
        # Access relationship
        assert subtask.job is not None
        assert subtask.job.job_id == job.job_id
        assert len(job.subtasks) == 1
        assert job.subtasks[0].id == subtask.id
    
    def test_multiple_subtasks_ordering(self, db_session, create_test_campaign, create_test_job, sample_job_id):
        """Test multiple subtasks with ordering"""
        create_test_campaign(job_id=sample_job_id)
        create_test_job(job_id=sample_job_id)
        
        subtasks_data = [
            ("Create Background", 1),
            ("Generate Product Image", 2),
            ("Insert Product", 3)
        ]
        
        for task_name, order in subtasks_data:
            subtask = Subtask(
                job_id=sample_job_id,
                product_name="Product A",
                task_name=task_name,
                task_order=order,
                status=SubtaskStatusEnum.PENDING
            )
            db_session.add(subtask)
        
        db_session.commit()
        
        # Retrieve ordered
        subtasks = db_session.query(Subtask).filter(
            Subtask.job_id == sample_job_id
        ).order_by(Subtask.task_order).all()
        
        assert len(subtasks) == 3
        assert subtasks[0].task_name == "Create Background"
        assert subtasks[1].task_name == "Generate Product Image"
        assert subtasks[2].task_name == "Insert Product"

