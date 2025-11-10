"""
Hero Image Generation Module

Generates hero images for each product × market combination.
Each hero is the base image that will be resized and localized.
"""
from pydantic import BaseModel
import asyncio
from typing import Dict, List, Any
from pathlib import Path
from services.image_generator import ImageGenerator, TextGenerator
from utils.image_utils import load_image_as_base64
from utils.job_manager import update_job_progress
from utils.subtask_manager import create_subtasks_for_product, update_subtask_status, get_subtasks_by_product
from database import SubtaskStatusEnum

# Storage paths
STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"
BASE_MATERIALS_DIR = "base_materials"  # Subdirectory name for intermediate files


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
                3. Save to storage/outputs/{campaign_id}/heroes/{product}_{market}.png
    """
    print("\n🎨 Starting Hero Generation...")
    print("=" * 80)
    
    # Ensure campaign output directory exists with heroes subdirectory
    campaign_dir = OUTPUTS_DIR / campaign['id']
    campaign_heroes_dir = campaign_dir / "heroes"
    campaign_heroes_dir.mkdir(parents=True, exist_ok=True)
    
    heroes = []
    total_heroes = len(campaign['products'])  # 1 hero per product
    current = 0
    
    # Create all subtasks upfront for all products
    print("\n📋 Creating subtasks for all products...")
    for product in campaign['products']:
        try:
            subtask_ids = create_subtasks_for_product(job_id, product['name'])
            print(f"  ✅ Created {len(subtask_ids)} subtasks for {product['name']}")
        except Exception as e:
            print(f"  ⚠️ Error creating subtasks for {product['name']}: {str(e)}")
    
    print("✅ All subtasks created!\n")
    
    # Generate hero for each product (not per market)
    for product in campaign['products']:
        product_name = product['name']
        current += 1
        
        print(f"\n[{current}/{total_heroes}] Generating hero:")
        print(f"  📦 Product: {product_name}")
        
        try:
            
            # Generate the hero image (generic, not market-specific)
            hero_path = await generate_single_hero(
                job_id=job_id,
                campaign=campaign,
                product=product,
                output_dir=campaign_heroes_dir
            )
            
            # Store hero metadata
            heroes.append({
                "product": product_name,
                "path": str(hero_path),
                "type": "hero"
            })
            
            # Update progress
            progress = int((current / total_heroes) * 33)  # Heroes = 33% of total
            update_job_progress(
                job_id=job_id,
                progress=progress,
                current_task=f"Generating hero: {product_name}",
                completed=current
            )
            
            print(f"  ✅ Saved: {hero_path.name}")
            
        except Exception as e:
            print(f"  ❌ Error generating hero for {product_name}: {str(e)}")
            # Continue with next product even if this one fails
            continue
    
    print("\n" + "=" * 80)
    print(f"✅ Generated {len(heroes)} hero images")
    print("=" * 80 + "\n")
    
    return heroes


async def generate_single_hero(
    job_id: str,
    campaign: Dict[str, Any],
    product: Dict[str, Any],
    output_dir: Path
) -> Path:
    """
    Generate a single hero image for a product (generic, not market-specific)
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data
        product: Product data
        output_dir: Directory to save the hero
        
    Returns:
        Path to the generated hero image
    """
    product_name = product['name']
    
    # Create filename (safe for filesystem) - product only
    safe_product = product_name.replace(' ', '_').replace('/', '_').replace('\\', '_')
    filename = f"{safe_product}.png"
    output_path = output_dir / filename
    
    
    # Create placeholder image
    await create_hero_image_with_gpt(
        output_path=output_path,
        product=product,
        campaign=campaign,
        job_id=job_id
    )
    
    return output_path


class HeroImage(BaseModel):
    product: str
    background: str
    text_overlay_description: str
    composition: str

async def create_hero_image_with_gpt(
    output_path: Path,
    product: Dict[str, Any],
    campaign: Dict[str, Any],
    job_id: str = None
):
    """
    Create a hero image with product information using GPT-5
    
    File Structure:
        outputs/{campaign_id}/heroes/:
            - {product}.png: Final image with text overlay (main output)
            - {product}_composed.png: Final composed image (background + product)
        
        outputs/{campaign_id}/base_materials/{product}/:
            - background.png: AI-generated background
            - product.png: AI-enhanced product image
            - final_with_overlay.png: Composed image with text overlay
    """
    # Initialize generators
    image_generator = ImageGenerator()
    text_generator = TextGenerator()
    product_image = load_image_as_base64(product['image'], STORAGE_DIR)
    product_name = product['name']
    
    # Get subtasks for tracking
    subtasks = {}
    if job_id:
        subtask_list = get_subtasks_by_product(job_id, product_name)
        for st in subtask_list:
            subtasks[st['task_name']] = st['id']
    
    # Extract campaign data
    campaign_name = campaign['campaign_name']
    product_name = product['name']
    campaign_message = campaign['campaign_message']
    brand_guidelines = campaign['brand_guidelines']
    target_markets = campaign['target_markets']
    target_audience = campaign['target_audience']
    additional_information = campaign['additional_information']

    # Task 0: Initial Prompt Creation
    if job_id and "Initial Prompt Creation" in subtasks:
        update_subtask_status(subtasks["Initial Prompt Creation"], SubtaskStatusEnum.PROCESSING)

    # Generate creative direction using GPT
    creative_prompt = f"""You are an expert creative designer tasked with designing a hero image for a campaign.
    
Campaign Details:
- Campaign Name: {campaign_name}
- Product Name: {product_name}
- Campaign Message: {campaign_message}
- Brand Guidelines: {str(brand_guidelines)}
- Target Markets: {str(target_markets)}
- Target Audience: {str(target_audience)}
- Additional Information: {additional_information}

Provide creative direction for a 9:16 ratio hero image with these elements:

1. product: How the product should be oriented (portrait, landscape, tilted, etc.). Must stay identical to the original product image.
2. background: Description of the ideal background for the image.
3. text_overlay_description: Layout description for text overlay (position, size, background, color, etc.)
4. composition: How to compose the background and product together (do not mention text overlay).

Each description should be one paragraph, maximum 100 words, and self-explanatory."""

    creative_direction = text_generator.generate_structured(creative_prompt, HeroImage)
    
    # Mark prompt creation as completed
    if job_id and "Initial Prompt Creation" in subtasks:
        update_subtask_status(
            subtasks["Initial Prompt Creation"],
            SubtaskStatusEnum.COMPLETED,
            result_path=None  # No file output for prompt creation
        )
    
    # Task 2: Create Background 16:9
    if job_id and "Create Background 16:9" in subtasks:
        update_subtask_status(subtasks["Create Background 16:9"], SubtaskStatusEnum.PROCESSING)
    
    # Task 2: Generate Product Image
    if job_id and "Generate Product Image" in subtasks:
        update_subtask_status(subtasks["Generate Product Image"], SubtaskStatusEnum.PROCESSING)
    
    # Generate assets in parallel
    product_image_result, background_image_result = await asyncio.gather(
        asyncio.to_thread(
            image_generator.generate,
            prompt=creative_direction.product,
            images=[product_image],
            background="transparent",
            input_fidelity="high",
            size="1024x1536"
        ),
        asyncio.to_thread(
            image_generator.generate,
            prompt=creative_direction.background,
            background="opaque",
            size="1024x1536"
        ),
       
    )
    
    # Prepare file paths - materials go in base_materials folder
    campaign_dir = output_path.parent.parent  # Go up from heroes/ to campaign_id/
    base_materials_dir = campaign_dir / BASE_MATERIALS_DIR / output_path.stem
    base_materials_dir.mkdir(parents=True, exist_ok=True)
    
    # Material assets (intermediate files in base_materials)
    background_path = base_materials_dir / "background.png"
    product_path = base_materials_dir / "product.png"
    with_overlay_path = base_materials_dir / "final_with_overlay.png"
    
    # Final composed image (in heroes directory)
    composed_path = output_path.parent / f"{output_path.stem}_composed.png"
    
    # Save intermediate assets to materials folder
    image_generator.save_image(background_image_result['image_base64'], str(background_path))
    image_generator.save_image(product_image_result['image_base64'], str(product_path))
    
    # Mark background and product tasks as completed
    if job_id and "Create Background 16:9" in subtasks:
        update_subtask_status(
            subtasks["Create Background 16:9"],
            SubtaskStatusEnum.COMPLETED,
            result_path=f"/storage/outputs/{campaign['id']}/base_materials/{output_path.stem}/background.png"
        )
    
    if job_id and "Generate Product Image" in subtasks:
        update_subtask_status(
            subtasks["Generate Product Image"],
            SubtaskStatusEnum.COMPLETED,
            result_path=f"/storage/outputs/{campaign['id']}/base_materials/{output_path.stem}/product.png"
        )
    
    # Task 3: Insert Product in Background
    if job_id and "Insert Product in Background" in subtasks:
        update_subtask_status(subtasks["Insert Product in Background"], SubtaskStatusEnum.PROCESSING)
    
    # Compose background and product - save to main directory
    composed_result = image_generator.generate(
        prompt=creative_direction.composition,
        images=[product_image_result['image_base64'], background_image_result['image_base64']],
        background="opaque",
        input_fidelity="high",
        size="1024x1536"
    )
    image_generator.save_image(composed_result['image_base64'], str(composed_path))
    
    # Mark composition task as completed
    if job_id and "Insert Product in Background" in subtasks:
        update_subtask_status(
            subtasks["Insert Product in Background"],
            SubtaskStatusEnum.COMPLETED,
            result_path=f"/storage/outputs/{campaign['id']}/heroes/{output_path.stem}_composed.png"
        )
    
    # Task 4: Add Text Overlay
    if job_id and "Add Text Overlay" in subtasks:
        update_subtask_status(subtasks["Add Text Overlay"], SubtaskStatusEnum.PROCESSING)
    
    with_overlay_result = image_generator.generate(
        prompt=creative_direction.text_overlay_description,
        images=[composed_result['image_base64']],
        background="opaque",
        input_fidelity="high",
        size="1024x1536"
    )
    image_generator.save_image(with_overlay_result['image_base64'], str(with_overlay_path))
    
    # Save the final image with overlay as the main output file
    image_generator.save_image(with_overlay_result['image_base64'], str(output_path))
    
    # Mark text overlay task as completed
    if job_id and "Add Text Overlay" in subtasks:
        update_subtask_status(
            subtasks["Add Text Overlay"],
            SubtaskStatusEnum.COMPLETED,
            result_path=f"/storage/outputs/{campaign['id']}/heroes/{output_path.stem}.png"
        )

