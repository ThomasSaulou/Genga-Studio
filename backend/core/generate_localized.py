"""
Localized Text Generation Module

Generates localized (translated) campaign messages for different target markets.
Each campaign message is translated to all specified regions/languages.
"""
import asyncio
from typing import Dict, List, Any
from pathlib import Path
from pydantic import BaseModel, Field
from typing import Literal
from database import SubtaskStatusEnum
from services.image_generator import TextGenerator
from utils.campaign_renderer import CampaignRenderInput, CampaignRenderer, render_campaign_to_png
from utils.subtask_manager import update_subtask_status, get_subtasks_by_product
from utils.job_manager import update_job_progress
from core.validate_images import validate_localized_images

# Storage paths
STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"

example_campaign = {
  "campaign_name": "Fresh Start Morning",
  "target_audience": {
    "age": "18-35",
    "profile": "Urban professionals and students",
    "interests": "Health-conscious, eco-aware"
  },
  "campaign_message": "Start your day fresh and focused — with the natural energy of GreenTea+.",
  "brand_guidelines": {
    "primary_color": "#00A86B",
    "secondary_color": "#FFFFFF",
    "logo_placement": "top-right"
  },
  "aspect_ratios": ["1:1", "9:16", "16:9"],
  "additional_information": "### 🌍 5. Localization Guidelines, French: Emphasize “naturel” and morning freshness; use soft green tones, Japan: Highlight focus and calm energy; subtle color palette, Germany: Emphasize sustainable sourcing; use bold green accents"
}

class LocalizedInput(BaseModel):
    """Model for localized campaign message output."""
    
    campaign_message_translated: str = Field(
        ...,
        description="Translated campaign message in the target language"
    )
    message_position: Literal["bottom-left", "bottom-right", "top-left", "top-right", "center"] = Field(
        default="bottom-left",
        description="Recommended position of the text overlay on the image based on cultural preferences"
    )
    text_color: str = Field(
        default="#FFFFFF",
        description="Text color in hex format (e.g., #FFFFFF)"
    )
    other_details_color: str = Field(
        default="#00A86B",
        description="Other details color in hex format (e.g., #00A86B)"
    )


async def generate_localized_message(
    campaign_message: str,
    country: List[str],
    primary_color: str,
    secondary_color: str,   
) ->LocalizedInput:
    
    text_generator = TextGenerator()
    response = await text_generator.generate_structured(
        prompt=f"Translate the following campaign message into {country} language: {campaign_message}, the brand colors are {primary_color} and {secondary_color}",
        schema=LocalizedInput
    )
    return response


async def generate_single_localized_image(
    resized_path: Path,
    aspect_ratio: str,
    country: str,
    product_name: str,
    output_dir: Path,
    campaign: Dict[str, Any],
    campaign_id: str,
    job_id: str = None
) -> Path:
    """
    Generate a localized version of a resized image for a specific country.
    
    Args:
        resized_path: Path to the resized image
        aspect_ratio: Aspect ratio of the image (e.g., "1:1", "9:16")
        country: Target country for localization (e.g., "France", "Japan")
        product_name: Name of the product
        output_dir: Directory to save the localized image
        campaign: Campaign data with colors, message, logo
        campaign_id: Campaign ID for naming
        job_id: Optional job ID for subtask tracking
        
    Returns:
        Path to the localized image
    """
    # Get subtask for tracking
    subtasks = {}
    if job_id:
        subtasks = get_subtasks_map(job_id, product_name)
    
    task_name = f"Localize {aspect_ratio} to {country}"
    
    # Mark subtask as processing
    if task_name in subtasks:
        update_subtask_status(subtasks[task_name], SubtaskStatusEnum.PROCESSING)
    
    # Extract campaign data
    primary_color = campaign['brand_guidelines']['primary_color']
    secondary_color = campaign['brand_guidelines']['secondary_color']
    logo_path = campaign['brand_guidelines'].get('logo_path')
    campaign_message = campaign['campaign_message']
    
    # Convert logo_path to absolute path if it exists
    logo_url = None
    if logo_path:
        from pathlib import Path
        STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
        logo_url = str(STORAGE_DIR / logo_path)
    
    # Create output filename
    safe_product = product_name.replace(' ', '_').replace('/', '_')
    safe_ratio = aspect_ratio.replace(':', '_')
    safe_country = country.replace(' ', '_')
    filename = f"{safe_product}_{safe_ratio}_{safe_country}.png"
    output_path = output_dir / filename
    
    print(f"    🌍 Localizing {resized_path.name} for {country}")
    
    try:
        # Generate localized message
        localized_message = await generate_localized_message(campaign_message, country, primary_color, secondary_color)
        
        # Render campaign image with localized text
        input_model = CampaignRenderInput(
            image_path=str(resized_path),
            output_path=str(output_path),
            campaign_message=localized_message.campaign_message_translated,
            primary_color=localized_message.text_color,
            secondary_color=localized_message.other_details_color,
            logo_url=logo_url,
            position=localized_message.message_position
        )
        
        # Run sync Playwright function in a separate thread to avoid event loop conflict
        await asyncio.to_thread(render_campaign_to_png, input_model=input_model)
        
        print(f"    ✅ Localized image saved: {filename}")
        
        # Mark subtask as completed and increment completed creatives
        if task_name in subtasks:
            update_subtask_status(
                subtasks[task_name],
                SubtaskStatusEnum.COMPLETED,
                result_path=f"/storage/outputs/{campaign_id}/localized/{output_path.name}"
            )
            
            # Increment completed creatives count
            from database import SessionLocal, Job
            db = SessionLocal()
            try:
                job = db.query(Job).filter(Job.job_id == job_id).first()
                if job:
                    job.completed_creatives = (job.completed_creatives or 0) + 1
                    db.commit()
            finally:
                db.close()
        
        return output_path
        
    except Exception as e:
        print(f"    ❌ Error localizing for {country}: {str(e)}")
        
        # Mark subtask as failed
        if task_name in subtasks:
            update_subtask_status(
                subtasks[task_name],
                SubtaskStatusEnum.FAILED,
                error=str(e)
            )
        raise


def get_subtasks_map(job_id: str, product_name: str) -> Dict[str, str]:
    """
    Get a mapping of subtask names to their IDs for tracking
    
    Args:
        job_id: Campaign job ID
        product_name: Product name
        
    Returns:
        Dictionary mapping task names to task IDs
    """
    subtasks = {}
    if job_id:
        subtask_list = get_subtasks_by_product(job_id, product_name)
        for st in subtask_list:
            subtasks[st['task_name']] = st['id']
    return subtasks


async def generate_localized_images(
    job_id: str,
    campaign: Dict[str, Any],
    product: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Generate all localized images for a single product across all aspect ratios and countries.
    
    This function:
    1. Takes resized images (one per aspect ratio)
    2. Creates localized versions for each target country
    3. Returns list of all generated localized images
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data with target markets
        product: Product data
        
    Returns:
        List of dictionaries with localized image info
    """
    product_name = product['name']
    campaign_id = campaign['id']
    
    print(f"\n{'─'*80}")
    print(f"🌍 Generating Localized Images for: {product_name}")
    print(f"{'─'*80}")
    
    # Setup directories
    campaign_dir = OUTPUTS_DIR / campaign_id
    resized_dir = campaign_dir / "resized"
    localized_dir = campaign_dir / "localized"
    localized_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all countries from target markets
    countries = []
    for market in campaign.get('target_markets', []):
        countries.extend(market.get('countries', []))
    
    if not countries:
        print("  ⚠️ No target countries found, skipping localization")
        return []
    
    print(f"  📍 Target countries: {', '.join(countries)}")
    print(f"  📐 Aspect ratios: {', '.join(campaign['aspect_ratios'])}")
    
    localized = []
    
    # For each aspect ratio
    for aspect_ratio in campaign['aspect_ratios']:
        # Find the resized image
        safe_product = product_name.replace(' ', '_').replace('/', '_')
        safe_ratio = aspect_ratio.replace(':', '_')
        resized_path = resized_dir / f"{safe_product}_{safe_ratio}.png"
        
        if not resized_path.exists():
            print(f"  ⚠️ Resized image not found for {aspect_ratio}, skipping: {resized_path.name}")
            continue
        
        print(f"\n  📐 Processing {aspect_ratio}...")
        
        # Create localization tasks for all countries
        localize_tasks = []
        for country in countries:
            task = generate_single_localized_image(
                resized_path=resized_path,
                aspect_ratio=aspect_ratio,
                country=country,
                product_name=product_name,
                output_dir=localized_dir,
                campaign=campaign,
                campaign_id=campaign_id,
                job_id=job_id
            )
            localize_tasks.append((country, task))
        
        # Execute all localizations for this aspect ratio in parallel
        results = await asyncio.gather(*[task for _, task in localize_tasks], return_exceptions=True)
        
        # Process results
        for idx, result in enumerate(results):
            country = localize_tasks[idx][0]
            if isinstance(result, Exception):
                print(f"    ❌ Failed to localize for {country}: {str(result)}")
            else:
                localized_path = result
                localized.append({
                    "product": product_name,
                    "aspect_ratio": aspect_ratio,
                    "country": country,
                    "path": str(localized_path),
                    "type": "localized"
                })
    
    print(f"\n  ✅ Product {product_name} localization completed: {len(localized)} localized images")
    
    # Step 4: Validate localized images
    
    validations = await validate_localized_images(
        localized_images=localized,
        campaign=campaign,
        job_id=job_id
    )
    
    # Attach validation results to localized images
    for loc_img in localized:
        # Find matching validation
        matching_validation = next(
            (v for v in validations if v['image_path'] == loc_img['path']),
            None
        )
        if matching_validation:
            loc_img['validation'] = {
                'brand_compliance': matching_validation['brand_compliance'],
                'brand_compliance_comment': matching_validation['brand_compliance_comment'],
                'legal_content_check': matching_validation['legal_content_check'],
                'legal_content_check_comment': matching_validation['legal_content_check_comment']
            }
    
    return localized
    