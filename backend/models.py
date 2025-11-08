from pydantic import BaseModel, Field
from typing import List, Optional

class Product(BaseModel):
    name: str
    image: Optional[str] = None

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

class CampaignData(BaseModel):
    campaign_name: str = Field(..., description="Name of the campaign")
    products: List[Product]
    target_markets: List[TargetMarket]
    target_audience: TargetAudience
    campaign_message: str
    brand_guidelines: BrandGuidelines
    aspect_ratios: List[str]
    additional_information: Optional[str] = None

