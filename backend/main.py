from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from models import CampaignData

# Initialize FastAPI app
app = FastAPI(title="Genga Studio API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=False,  # Must be False when allow_origins is "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Genga Studio API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/api/campaign")
def create_campaign(campaign: CampaignData):
    """Receive and process campaign data"""
    print(campaign)
    
    return {
        "status": "success",
        "campaign_id": "campaign_001",
        "campaign_name": campaign.campaign_name
    }

if __name__ == "__main__":
    print("🚀 Starting Genga Studio API...")
    print("📍 API will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

