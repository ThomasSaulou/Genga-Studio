"""
Hero Image Generation Module

Generates hero images for each product × market combination.
Each hero is the base image that will be resized and localized.
"""

import asyncio
from typing import Dict, List, Any
from pathlib import Path
from database import SessionLocal
from utils.job_manager import update_job_progress

# Storage paths
STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
HEROES_DIR = STORAGE_DIR / "outputs" / "heroes"


async def generate_heroes(job_id: str, campaign: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Generate hero images for each product × market combination
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data dictionary
        
    Returns:
        List of generated hero image paths with metadata
        
    Process:
        For each product:
            For each market:
                1. Generate hero image using GenAI
                2. Apply brand guidelines (colors, logo)
                3. Save to storage/outputs/heroes/{campaign_id}/{product}_{market}.png
    """
    print(f"\n🎨 Starting Hero Generation...")
    print(f"{'='*80}")
    
    # Ensure heroes directory exists
    campaign_heroes_dir = HEROES_DIR / campaign['id']
    campaign_heroes_dir.mkdir(parents=True, exist_ok=True)
    
    heroes = []
    total_heroes = len(campaign['products']) * len(campaign['target_markets'])
    current = 0
    
    # Generate hero for each product × market combination
    for product in campaign['products']:
        product_name = product['name']
        
        for market in campaign['target_markets']:
            market_region = market['region']
            current += 1
            
            print(f"\n[{current}/{total_heroes}] Generating hero:")
            print(f"  📦 Product: {product_name}")
            print(f"  🌍 Market: {market_region}")
            
            # Generate the hero image
            hero_path = await generate_single_hero(
                job_id=job_id,
                campaign=campaign,
                product=product,
                market=market,
                output_dir=campaign_heroes_dir
            )
            
            # Store hero metadata
            heroes.append({
                "product": product_name,
                "market": market_region,
                "path": str(hero_path),
                "type": "hero"
            })
            
            # Update progress
            progress = int((current / total_heroes) * 33)  # Heroes = 33% of total
            update_job_progress(
                job_id=job_id,
                progress=progress,
                current_task=f"Generating hero: {product_name} × {market_region}",
                completed=current
            )
            
            print(f"  ✅ Saved: {hero_path.name}")
    
    print(f"\n{'='*80}")
    print(f"✅ Generated {len(heroes)} hero images")
    print(f"{'='*80}\n")
    
    return heroes


async def generate_single_hero(
    job_id: str,
    campaign: Dict[str, Any],
    product: Dict[str, Any],
    market: Dict[str, Any],
    output_dir: Path
) -> Path:
    """
    Generate a single hero image
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data
        product: Product data
        market: Market data
        output_dir: Directory to save the hero
        
    Returns:
        Path to the generated hero image
    """
    product_name = product['name']
    market_region = market['region']
    
    # Create filename
    filename = f"{product_name}_{market_region}.png"
    output_path = output_dir / filename


    
    
    
    return output_path

