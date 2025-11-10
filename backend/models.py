from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class AspectRatio(str, Enum):
    SQUARE = "1:1"
    PORTRAIT = "9:16"
    LANDSCAPE = "16:9"
    STORY = "4:5"

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Product(BaseModel):
    name: str
    image: Optional[str] = None  # File path relative to storage/ (e.g. "inputs/products/product.png")

class TargetMarket(BaseModel):
    region: str
    countries: List[str]

class TargetAudience(BaseModel):
    age: str
    profile: str
    interests: str

class BrandGuidelines(BaseModel):
    primary_color: str
    secondary_color: str
    logo_placement: str
    logo_path: Optional[str] = None

class CampaignData(BaseModel):
    campaign_name: str = Field(..., description="Name of the campaign")
    products: List[Product]
    target_markets: List[TargetMarket]
    target_audience: TargetAudience
    campaign_message: str
    brand_guidelines: BrandGuidelines
    aspect_ratios: List[str]
    additional_information: Optional[str] = None

class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    message: str
    total_creatives: int

class ProgressEvent(BaseModel):
    job_id: str
    status: JobStatus
    progress: int  # 0-100
    current_task: str
    completed_creatives: int
    total_creatives: int
    output_path: Optional[str] = None
    error: Optional[str] = None
