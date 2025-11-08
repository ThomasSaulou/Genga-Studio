import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from database import Job, Campaign, SessionLocal, JobStatusEnum
from models import JobStatus, CampaignData

def create_job(campaign_data: CampaignData, total_creatives: int) -> str:
    """Create a new campaign and job in database, return job_id"""
    db = SessionLocal()
    try:
        job_id = str(uuid.uuid4())
        
        # Create campaign record
        campaign = Campaign(
            id=job_id,
            campaign_name=campaign_data.campaign_name,
            products=[p.dict() for p in campaign_data.products],
            target_markets=[m.dict() for m in campaign_data.target_markets],
            target_audience=campaign_data.target_audience.dict(),
            campaign_message=campaign_data.campaign_message,
            brand_guidelines=campaign_data.brand_guidelines.dict(),
            aspect_ratios=campaign_data.aspect_ratios,
            additional_information=campaign_data.additional_information
        )
        
        # Create job record
        job = Job(
            job_id=job_id,
            campaign_id=job_id,
            campaign_name=campaign_data.campaign_name,
            status=JobStatusEnum.PENDING,
            total_creatives=total_creatives,
            progress=0,
            completed_creatives=0,
            outputs=[]
        )
        
        db.add(campaign)
        db.add(job)
        db.commit()
        return job_id
    finally:
        db.close()

def update_job_progress(job_id: str, progress: int, current_task: str, completed: int = None):
    """Update job progress in database"""
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if job:
            job.progress = progress
            job.current_task = current_task
            job.status = JobStatusEnum.PROCESSING
            if completed is not None:
                job.completed_creatives = completed
            db.commit()
    finally:
        db.close()

def complete_job(job_id: str, outputs: list):
    """Mark job as completed in database"""
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if job:
            job.status = JobStatusEnum.COMPLETED
            job.progress = 100
            job.outputs = outputs
            job.completed_at = datetime.now()
            db.commit()
    finally:
        db.close()

def fail_job(job_id: str, error: str):
    """Mark job as failed in database"""
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if job:
            job.status = JobStatusEnum.FAILED
            job.error = error
            db.commit()
    finally:
        db.close()

def get_job(job_id: str) -> dict:
    """Get job details from database"""
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if not job:
            return None
        return {
            "job_id": job.job_id,
            "campaign_name": job.campaign_name,
            "status": job.status.value,
            "progress": job.progress,
            "total_creatives": job.total_creatives,
            "completed_creatives": job.completed_creatives,
            "current_task": job.current_task,
            "outputs": job.outputs,
            "error": job.error,
            "created_at": job.created_at.isoformat(),
            "completed_at": job.completed_at.isoformat() if job.completed_at else None
        }
    finally:
        db.close()

