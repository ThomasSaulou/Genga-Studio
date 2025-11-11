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
from utils.subtask_manager import (
    create_subtasks_for_product,
    create_resize_subtasks_for_product,
    create_localization_subtasks_for_product
)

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
    Processes all products in parallel for maximum speed
    """
    from services.image_generator import OpenAIConfigError
    
    db = SessionLocal()
    
    try:
        # Validate OpenAI configuration early
        try:
            from services.image_generator import ImageGenerator
            # This will raise OpenAIConfigError if key is missing or invalid
            _ = ImageGenerator()
        except OpenAIConfigError as e:
            error_msg = f"⚠️ OpenAI Configuration Error: {str(e)}"
            print(f"\n{'='*80}")
            print(error_msg)
            print(f"{'='*80}\n")
            from utils.job_manager import fail_job
            fail_job(job_id, str(e))
            return
        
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
        
        # Create ALL subtasks upfront (hero + resize + localization) so they're visible from the start
        print("\n📋 Creating all subtasks for tracking...")
        for product in campaign['products']:
            try:
                # Create hero generation subtasks
                hero_subtask_ids = create_subtasks_for_product(job_id, product['name'])
                print(f"  ✅ Created {len(hero_subtask_ids)} hero subtasks for {product['name']}")
                
                # Create resize subtasks
                resize_subtask_ids = create_resize_subtasks_for_product(
                    job_id=job_id,
                    product_name=product['name'],
                    aspect_ratios=campaign['aspect_ratios']
                )
                print(f"  ✅ Created {len(resize_subtask_ids)} resize subtasks for {product['name']}")
                
                # Create localization subtasks
                localization_subtask_ids = create_localization_subtasks_for_product(
                    job_id=job_id,
                    product_name=product['name'],
                    target_markets=campaign['target_markets'],
                    aspect_ratios=campaign['aspect_ratios']
                )
                print(f"  ✅ Created {len(localization_subtask_ids)} localization subtasks for {product['name']}")
            except Exception as e:
                print(f"  ⚠️ Error creating subtasks for {product['name']}: {str(e)}")
        print("✅ All subtasks created!\n")
        
        # Process all products in parallel (each product goes through hero → resize)
        print(f"\n🚀 Processing {len(campaign['products'])} products in parallel...")
        print("=" * 80)
        
        tasks = []
        for product_idx, product in enumerate(campaign['products'], 1):
            task = process_single_product(
                job_id=job_id,
                campaign=campaign,
                product=product,
                product_idx=product_idx,
                total_products=len(campaign['products'])
            )
            tasks.append(task)
        
        # Execute all product flows in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        all_heroes = []
        all_resized = []
        all_localized = []
        for idx, result in enumerate(results):
            if isinstance(result, Exception):
                product_name = campaign['products'][idx]['name']
                print(f"  ❌ Error processing product {product_name}: {str(result)}")
            elif result:
                heroes, resized, localized = result
                all_heroes.extend(heroes)
                all_resized.extend(resized)
                all_localized.extend(localized)
        
        print("\n" + "=" * 80)
        print(f"✅ Campaign processing completed for: {campaign['campaign_name']}")
        print(f"   Generated {len(all_heroes)} hero images")
        print(f"   Generated {len(all_resized)} resized images")
        print(f"   Generated {len(all_localized)} localized images")
        print("=" * 80 + "\n")
        
        # Save outputs to database (including validation data)
        from utils.job_manager import complete_job
        all_outputs = all_heroes + all_resized + all_localized
        complete_job(job_id, all_outputs)
        print(f"💾 Saved {len(all_outputs)} outputs to database (including validation data)\n")
        
    except Exception as e:
        print(f"❌ Error processing campaign: {str(e)}")
        from utils.job_manager import fail_job
        fail_job(job_id, str(e))
        raise
    finally:
        db.close()


async def process_single_product(
    job_id: str,
    campaign: Dict[str, Any],
    product: Dict[str, Any],
    product_idx: int,
    total_products: int
) -> tuple:
    """
    Process a single product through the complete flow: hero generation → resizing → localization
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data dictionary
        product: Product data
        product_idx: Current product index (1-based)
        total_products: Total number of products
        
    Returns:
        Tuple of (heroes_list, resized_list, localized_list)
    """
    from pathlib import Path
    from core.generate_heroes import generate_single_hero
    from core.generate_resized import resize_single_image
    from core.generate_localized import generate_localized_images
    
    product_name = product['name']
    
    print(f"\n{'─'*80}")
    print(f"🔄 [{product_idx}/{total_products}] Processing Product: {product_name}")
    print(f"{'─'*80}")
    
    # Setup directories
    STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
    OUTPUTS_DIR = STORAGE_DIR / "outputs"
    campaign_dir = OUTPUTS_DIR / campaign['id']
    campaign_heroes_dir = campaign_dir / "heroes"
    campaign_resized_dir = campaign_dir / "resized"
    campaign_heroes_dir.mkdir(parents=True, exist_ok=True)
    campaign_resized_dir.mkdir(parents=True, exist_ok=True)
    
    heroes = []
    resized = []
    localized = []
    
    try:
        # Step 1: Generate hero image for this product
        print("  🎨 Step 1/3: Generating hero image...")
        hero_path = await generate_single_hero(
            job_id=job_id,
            campaign=campaign,
            product=product,
            output_dir=campaign_heroes_dir
        )
        
        hero_data = {
            "product": product_name,
            "path": str(hero_path),
            "type": "hero"
        }
        heroes.append(hero_data)
        print(f"  ✅ Hero generated: {hero_path.name}")
        
        # Step 2: Resize hero to all aspect ratios
        print(f"  📐 Step 2/3: Resizing to {len(campaign['aspect_ratios'])} aspect ratios...")
        
        resize_tasks = []
        for aspect_ratio in campaign['aspect_ratios']:
            resize_task = resize_single_image(
                hero_path=hero_path,
                aspect_ratio=aspect_ratio,
                product_name=product_name,
                output_dir=campaign_resized_dir,
                campaign_id=campaign['id'],
                job_id=job_id
            )
            resize_tasks.append(resize_task)
        
        # Resize all aspect ratios in parallel
        resize_results = await asyncio.gather(*resize_tasks, return_exceptions=True)
        
        # Process resize results
        for idx, result in enumerate(resize_results):
            aspect_ratio = campaign['aspect_ratios'][idx]
            if isinstance(result, Exception):
                print(f"    ❌ Failed to resize to {aspect_ratio}: {str(result)}")
            else:
                resized_path = result
                resized.append({
                    "product": product_name,
                    "aspect_ratio": aspect_ratio,
                    "path": str(resized_path),
                    "type": "resized"
                })
                print(f"    ✅ Resized to {aspect_ratio}: {resized_path.name}")
        
        # Step 3: Localize resized images for all countries
        print("  🌍 Step 3/3: Localizing for target markets...")
        localized = await generate_localized_images(
            job_id=job_id,
            campaign=campaign,
            product=product
        )
        
        print(f"  ✅ Product {product_name} completed: 1 hero + {len(resized)} resized + {len(localized)} localized images")
        
    except Exception as e:
        from services.image_generator import OpenAIConfigError
        from database import SubtaskStatusEnum, SessionLocal
        
        try:
            from openai import AuthenticationError, RateLimitError
            has_openai = True
        except ImportError:
            has_openai = False
        
        # Determine error type and create user-friendly message
        if isinstance(e, OpenAIConfigError):
            error_msg = f"Configuration Error: {str(e)}"
        elif has_openai and isinstance(e, AuthenticationError):
            error_msg = "Authentication Error: Invalid OpenAI API key. Please check your OPENAI_API_KEY in backend/.env"
        elif has_openai and isinstance(e, RateLimitError):
            error_msg = "Rate Limit Error: OpenAI API rate limit exceeded. Please try again later."
        else:
            error_msg = str(e)
        
        print(f"  ❌ Error processing product {product_name}: {error_msg}")
        
        # Mark all pending subtasks for this product as failed
        db = SessionLocal()
        try:
            from database import Subtask
            subtasks = db.query(Subtask).filter(
                Subtask.job_id == job_id,
                Subtask.product_name == product_name,
                Subtask.status == SubtaskStatusEnum.PENDING
            ).all()
            
            for subtask in subtasks:
                subtask.status = SubtaskStatusEnum.FAILED
                subtask.error = error_msg
            
            db.commit()
            print(f"  ⚠️ Marked {len(subtasks)} pending subtasks as failed")
        finally:
            db.close()
        
        raise
    
    return (heroes, resized, localized)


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

