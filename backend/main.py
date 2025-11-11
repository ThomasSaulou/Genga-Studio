from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sse_starlette.sse import EventSourceResponse
import uvicorn
import asyncio
import json
from pathlib import Path
from typing import AsyncGenerator
import base64
import uuid
from models import CampaignData, JobResponse, JobStatus
from utils.job_manager import create_job, get_job
from core.process_campaign import process_campaign

# Initialize FastAPI app
app = FastAPI(title="Genga Studio API", version="1.0.0")

# Mount static files for all storage (inputs + outputs)
STORAGE_DIR = Path(__file__).resolve().parent / "storage"
app.mount("/storage", StaticFiles(directory=str(STORAGE_DIR)), name="storage")

# Ensure storage directories exist
(STORAGE_DIR / "inputs" / "products").mkdir(parents=True, exist_ok=True)
(STORAGE_DIR / "inputs" / "logos").mkdir(parents=True, exist_ok=True)
(STORAGE_DIR / "outputs").mkdir(parents=True, exist_ok=True)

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
    # Count total countries across all markets
    total_countries = sum(len(market.countries) for market in campaign.target_markets)
    total_creatives = len(campaign.products) * total_countries * len(campaign.aspect_ratios)
    
    # Save product images to storage and replace base64 with file paths
    for product in campaign.products:
        if product.image and product.image.startswith('data:image'):
            # Extract base64 data
            header, base64_data = product.image.split(',', 1)
            image_bytes = base64.b64decode(base64_data)
            
            # Determine file extension
            if 'png' in header:
                ext = 'png'
            elif 'jpeg' in header or 'jpg' in header:
                ext = 'jpg'
            else:
                ext = 'png'
            
            # Create unique filename
            filename = f"{product.name.replace(' ', '_')}_{uuid.uuid4().hex[:8]}.{ext}"
            image_path = STORAGE_DIR / "inputs" / "products" / filename
            image_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save image
            with open(image_path, 'wb') as f:
                f.write(image_bytes)
            
            # Replace base64 with file path
            product.image = str(image_path.relative_to(STORAGE_DIR))
    
    # Save brand logo to storage and replace base64 with file path
    if campaign.brand_guidelines.logo_path and campaign.brand_guidelines.logo_path.startswith('data:image'):
        # Extract base64 data
        header, base64_data = campaign.brand_guidelines.logo_path.split(',', 1)
        image_bytes = base64.b64decode(base64_data)
        
        # Determine file extension
        if 'png' in header:
            ext = 'png'
        elif 'jpeg' in header or 'jpg' in header:
            ext = 'jpg'
        elif 'svg' in header:
            ext = 'svg'
        else:
            ext = 'png'
        
        # Create unique filename
        filename = f"logo_{uuid.uuid4().hex[:8]}.{ext}"
        logo_path = STORAGE_DIR / "inputs" / "logos" / filename
        logo_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save logo
        with open(logo_path, 'wb') as f:
            f.write(image_bytes)
        
        # Replace base64 with file path
        campaign.brand_guidelines.logo_path = str(logo_path.relative_to(STORAGE_DIR))
    
    # Create campaign and job in database
    job_id = create_job(campaign, total_creatives)
    
    print(f"✅ Campaign created with job_id: {job_id} - Starting background processing...")
    
    # Start background task to process campaign
    background_tasks.add_task(process_campaign, job_id)
    
    print(f"✅ Response being sent immediately for job_id: {job_id}")
    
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

@app.get("/api/campaign/{campaign_id}/heroes")
def get_campaign_heroes(campaign_id: str):
    """Get list of generated hero images for a campaign"""
    heroes_dir = STORAGE_DIR / "outputs" / campaign_id / "heroes"
    
    if not heroes_dir.exists():
        return {"heroes": []}
    
    heroes = []
    for img_path in heroes_dir.glob("*.png"):
        # Skip intermediate files (composed images and materials)
        # Extract product and market from filename
        filename = img_path.stem  # filename without extension
        parts = filename.split('_', 1)
        
        heroes.append({
            "filename": img_path.name,
            "url": f"/storage/outputs/{campaign_id}/heroes/{img_path.name}",
            "product": parts[0] if len(parts) > 0 else "Unknown",
            "market": parts[1] if len(parts) > 1 else "Unknown"
        })
    
    return {"heroes": heroes}

@app.get("/api/campaign/{campaign_id}/resized")
def get_campaign_resized(campaign_id: str):
    """Get list of generated resized images for a campaign"""
    resized_dir = STORAGE_DIR / "outputs" / campaign_id / "resized"
    
    if not resized_dir.exists():
        return {"resized": []}
    
    resized = []
    for img_path in resized_dir.glob("*.png"):
        # Extract product and aspect ratio from filename
        # Format: {product}_{aspect_ratio}.png (e.g., "Product_A_1_1.png")
        filename = img_path.stem  # filename without extension
        parts = filename.rsplit('_', 2)  # Split from the right to get aspect ratio
        
        product = parts[0] if len(parts) > 0 else "Unknown"
        aspect_ratio = f"{parts[1]}:{parts[2]}" if len(parts) == 3 else "Unknown"
        
        resized.append({
            "filename": img_path.name,
            "url": f"/storage/outputs/{campaign_id}/resized/{img_path.name}",
            "product": product,
            "aspect_ratio": aspect_ratio
        })
    
    return {"resized": resized}

@app.get("/api/campaign/{campaign_id}/localized")
def get_campaign_localized(campaign_id: str):
    """Get list of generated localized images for a campaign with validation results"""
    from database import SessionLocal, Job
    
    localized_dir = STORAGE_DIR / "outputs" / campaign_id / "localized"
    
    if not localized_dir.exists():
        return {"localized": []}
    
    # Get job outputs to find validation data
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.job_id == campaign_id).first()
        outputs = job.outputs if job and job.outputs else []
    finally:
        db.close()
    
    # Build validation lookup
    validation_lookup = {}
    for output in outputs:
        if output.get('type') == 'localized' and 'validation' in output:
            validation_lookup[output['path']] = output['validation']
    
    localized = []
    for img_path in localized_dir.glob("*.png"):
        # Extract product, aspect ratio, and country from filename
        # Format: {product}_{aspect_ratio}_{country}.png (e.g., "Product_A_1_1_France.png")
        filename = img_path.stem  # filename without extension
        parts = filename.rsplit('_', 3)  # Split from the right to get aspect_ratio and country
        
        if len(parts) >= 4:
            product = parts[0]
            aspect_ratio = f"{parts[1]}:{parts[2]}"
            country = parts[3]
        else:
            # Fallback if format doesn't match
            product = "Unknown"
            aspect_ratio = "Unknown"
            country = "Unknown"
        
        # Get validation for this image
        img_path_str = str(img_path)
        validation = validation_lookup.get(img_path_str, None)
        
        img_data = {
            "filename": img_path.name,
            "url": f"/storage/outputs/{campaign_id}/localized/{img_path.name}",
            "product": product,
            "aspect_ratio": aspect_ratio,
            "country": country
        }
        
        # Add validation if present
        if validation:
            img_data["validation"] = validation
        
        localized.append(img_data)
    
    return {"localized": localized}

@app.get("/api/campaign/{campaign_id}/subtasks")
def get_campaign_subtasks(campaign_id: str):
    """Get all subtasks for a campaign, grouped by product"""
    from utils.subtask_manager import get_subtasks_by_job
    
    subtasks = get_subtasks_by_job(campaign_id)
    
    # Group by product
    products = {}
    for subtask in subtasks:
        product_name = subtask['product_name']
        if product_name not in products:
            products[product_name] = []
        products[product_name].append(subtask)
    
    return {"subtasks": products}

@app.get("/api/campaign/{campaign_id}/subtasks/{product_name}")
def get_product_subtasks(campaign_id: str, product_name: str):
    """Get subtasks for a specific product"""
    from utils.subtask_manager import get_subtasks_by_product
    
    subtasks = get_subtasks_by_product(campaign_id, product_name)
    
    return {"product": product_name, "subtasks": subtasks}

@app.get("/api/campaign/{campaign_id}/stream")
async def stream_campaign_updates(request: Request, campaign_id: str):
    """
    SSE endpoint for real-time campaign updates
    Streams job status and heroes progress
    """
    async def event_generator() -> AsyncGenerator[dict, None]:
        from database import SessionLocal, Campaign
        
        try:
            # Get expected heroes count (1 per product)
            db = SessionLocal()
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            expected_heroes = len(campaign.products) if campaign else 0
            db.close()
            
            while True:
                # Check if client disconnected
                if await request.is_disconnected():
                    break
                
                # Get job status
                job = get_job(campaign_id)
                if not job:
                    yield {
                        "event": "error",
                        "data": json.dumps({"error": "Job not found"})
                    }
                    break
                
                # Get actual heroes count from filesystem
                heroes_dir = STORAGE_DIR / "outputs" / campaign_id / "heroes"
                heroes_count = len(list(heroes_dir.glob("*.png"))) if heroes_dir.exists() else 0
                
                # Get subtasks
                from utils.subtask_manager import get_subtasks_by_job
                subtasks_list = get_subtasks_by_job(campaign_id)
                
                # Group subtasks by product
                subtasks_by_product = {}
                for subtask in subtasks_list:
                    product_name = subtask['product_name']
                    if product_name not in subtasks_by_product:
                        subtasks_by_product[product_name] = []
                    subtasks_by_product[product_name].append(subtask)
                
                # Send update
                yield {
                    "event": "update",
                    "data": json.dumps({
                        "job_id": job["job_id"],
                        "status": job["status"],
                        "progress": job["progress"],
                        "completed_creatives": job["completed_creatives"],
                        "total_creatives": job["total_creatives"],
                        "current_task": job.get("current_task"),
                        "heroes_count": heroes_count,
                        "expected_heroes": expected_heroes,
                        "subtasks": subtasks_by_product
                    })
                }
                
                # If job is completed or failed, send final update and close
                if job["status"] in ["completed", "failed"]:
                    # Get final subtasks state
                    from utils.subtask_manager import get_subtasks_by_job
                    final_subtasks_list = get_subtasks_by_job(campaign_id)
                    final_subtasks_by_product = {}
                    for subtask in final_subtasks_list:
                        product_name = subtask['product_name']
                        if product_name not in final_subtasks_by_product:
                            final_subtasks_by_product[product_name] = []
                        final_subtasks_by_product[product_name].append(subtask)
                    
                    yield {
                        "event": "complete",
                        "data": json.dumps({
                            "status": job["status"],
                            "message": "Job finished",
                            "heroes_count": heroes_count,
                            "expected_heroes": expected_heroes,
                            "subtasks": final_subtasks_by_product
                        })
                    }
                    break
                
                # Wait before next update
                await asyncio.sleep(1)
                
        except asyncio.CancelledError:
            # Client disconnected
            pass
    
    return EventSourceResponse(event_generator())

@app.get("/api/campaigns/stream")
async def stream_campaigns_list(request: Request):
    """
    SSE endpoint for campaigns list updates
    """
    async def event_generator() -> AsyncGenerator[dict, None]:
        from database import SessionLocal, Campaign, Job
        
        try:
            while True:
                # Check if client disconnected
                if await request.is_disconnected():
                    break
                
                # Get campaigns with status
                db = SessionLocal()
                try:
                    campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
                    result = []
                    
                    has_active = False
                    for c in campaigns:
                        job = db.query(Job).filter(Job.campaign_id == c.id).first()
                        status = job.status.value if job else "unknown"
                        
                        if status in ["processing", "pending"]:
                            has_active = True
                        
                        result.append({
                            "id": c.id,
                            "campaign_name": c.campaign_name,
                            "created_at": c.created_at.isoformat(),
                            "products_count": len(c.products),
                            "markets_count": len(c.target_markets),
                            "status": status,
                            "progress": job.progress if job else 0,
                            "completed_creatives": job.completed_creatives if job else 0,
                            "total_creatives": job.total_creatives if job else 0
                        })
                    
                    yield {
                        "event": "campaigns",
                        "data": json.dumps(result)
                    }
                    
                    # If no active jobs, close stream
                    if not has_active:
                        yield {
                            "event": "complete",
                            "data": json.dumps({"message": "All jobs completed"})
                        }
                        break
                        
                finally:
                    db.close()
                
                # Wait before next update
                await asyncio.sleep(2)
                
        except asyncio.CancelledError:
            pass
    
    return EventSourceResponse(event_generator())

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

