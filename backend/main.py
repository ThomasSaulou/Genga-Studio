from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import asyncio
import json

from models import CampaignData, JobResponse, JobStatus
from utils.job_manager import create_job, get_job, update_job_progress
from core.process_campaign import process_campaign

# Initialize FastAPI app
app = FastAPI(title="Genga Studio API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Genga Studio API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/api/campaign", response_model=JobResponse)
async def create_campaign(campaign: CampaignData, background_tasks: BackgroundTasks):
    """
    Create a campaign generation job
    Returns job_id for tracking progress via SSE
    """
    # Calculate total creatives to generate
    total_creatives = len(campaign.products) * len(campaign.target_markets) * len(campaign.aspect_ratios)
    
    # Create campaign and job in database
    job_id = create_job(campaign, total_creatives)
    
    # Start background task to process campaign
    background_tasks.add_task(process_campaign, job_id)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        message=f"Campaign job created. {total_creatives} creatives will be generated.",
        total_creatives=total_creatives
    )

@app.get("/api/campaign/{job_id}")
def get_campaign_status(job_id: str):
    """Get current status of a campaign job"""
    job = get_job(job_id)
    if not job:
        return {"error": "Job not found"}
    return job

@app.get("/api/campaigns")
def list_campaigns():
    """List all campaigns with their job status"""
    from database import SessionLocal, Campaign, Job
    db = SessionLocal()
    try:
        campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
        result = []
        
        for c in campaigns:
            # Get associated job
            job = db.query(Job).filter(Job.campaign_id == c.id).first()
            
            result.append({
                "id": c.id,
                "campaign_name": c.campaign_name,
                "created_at": c.created_at.isoformat(),
                "products_count": len(c.products),
                "markets_count": len(c.target_markets),
                "status": job.status.value if job else "unknown",
                "progress": job.progress if job else 0,
                "completed_creatives": job.completed_creatives if job else 0,
                "total_creatives": job.total_creatives if job else 0
            })
        
        return result
    finally:
        db.close()

@app.get("/api/campaign/{campaign_id}/details")
def get_campaign_details(campaign_id: str):
    """Get full campaign details"""
    from database import SessionLocal, Campaign
    db = SessionLocal()
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"error": "Campaign not found"}
        
        return {
            "id": campaign.id,
            "campaign_name": campaign.campaign_name,
            "products": campaign.products,
            "target_markets": campaign.target_markets,
            "target_audience": campaign.target_audience,
            "campaign_message": campaign.campaign_message,
            "brand_guidelines": campaign.brand_guidelines,
            "aspect_ratios": campaign.aspect_ratios,
            "additional_information": campaign.additional_information,
            "created_at": campaign.created_at.isoformat()
        }
    finally:
        db.close()

@app.delete("/api/campaign/{campaign_id}")
def delete_campaign(campaign_id: str):
    """Delete a campaign and its associated job"""
    from database import SessionLocal, Campaign, Job
    db = SessionLocal()
    try:
        # Delete job first (foreign key constraint)
        job = db.query(Job).filter(Job.campaign_id == campaign_id).first()
        if job:
            db.delete(job)
        
        # Delete campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"error": "Campaign not found"}
        
        campaign_name = campaign.campaign_name
        db.delete(campaign)
        db.commit()
        
        return {
            "status": "success",
            "message": f"Campaign '{campaign_name}' deleted successfully"
        }
    except Exception as e:
        db.rollback()
        return {"error": str(e)}
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Starting Genga Studio API...")
    print("📍 API will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

