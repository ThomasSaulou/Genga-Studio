"""
Campaign Processing Module

This module handles the complete campaign generation pipeline:
1. Load campaign data
2. Generate hero images
3. Resize images to different aspect ratios
4. Localize images for different markets
"""

import asyncio
from typing import Dict, Any
from database import SessionLocal, Campaign, Job
from core.generate_heroes import generate_heroes

def process_campaign(job_id: str):
    """
    Main function to process a campaign (synchronous wrapper for background tasks)
    
    Args:
        job_id: The unique identifier for the campaign job
    
    Process:
        1. Load campaign data from database
        2. Generate hero images (one per product × market)
        3. Resize heroes to different aspect ratios
        4. Localize resized images for each market
    """
    # Run the async process in a new event loop
    asyncio.run(process_campaign_async(job_id))

async def process_campaign_async(job_id: str):
    """
    Async implementation of campaign processing
    """
    db = SessionLocal()
    
    try:
        # Load campaign data
        campaign = load_campaign_data(db, job_id)
        
        if not campaign:
            raise Exception(f"Campaign not found for job_id: {job_id}")
        
        print(f"\n{'='*80}")
        print(f"🚀 Processing Campaign: {campaign['campaign_name']}")
        print(f"{'='*80}")
        print(f"📦 Products: {len(campaign['products'])}")
        print(f"🌍 Markets: {len(campaign['target_markets'])}")
        print(f"📐 Aspect Ratios: {len(campaign['aspect_ratios'])}")
        print(f"🎯 Total Creatives: {campaign['total_creatives']}")
        print(f"{'='*80}\n")
        
        # Step 2 - Generate hero images (1 per product)
        expected_heroes = len(campaign['products'])
        heroes = await generate_heroes(job_id, campaign)
        print(f"✅ Generated {len(heroes)}/{expected_heroes} hero images")
        
        # TODO: Step 3 - Resize heroes
        # resized = await resize_images(job_id, campaign, heroes)
        
        # TODO: Step 4 - Localize images
        # localized = await localize_images(job_id, campaign, resized)
        
        print(f"\n✅ Campaign processing completed for: {campaign['campaign_name']}\n")
        
    except Exception as e:
        print(f"❌ Error processing campaign: {str(e)}")
        raise
    finally:
        db.close()


def load_campaign_data(db, job_id: str) -> Dict[str, Any]:
    """
    Load campaign data from database
    
    Args:
        db: Database session
        job_id: Campaign/Job ID
        
    Returns:
        Dictionary containing campaign data
    """
    # Get campaign
    campaign = db.query(Campaign).filter(Campaign.id == job_id).first()
    
    if not campaign:
        return None
    
    # Get associated job
    job = db.query(Job).filter(Job.job_id == job_id).first()
    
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
        "total_creatives": job.total_creatives if job else 0
    }

