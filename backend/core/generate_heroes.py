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


def start_subtask(subtasks: Dict[str, str], task_name: str):
    """
    Mark a subtask as processing
    
    Args:
        subtasks: Subtask mapping
        task_name: Name of the task to start
    """
    if task_name in subtasks:
        update_subtask_status(subtasks[task_name], SubtaskStatusEnum.PROCESSING)


def complete_subtask(subtasks: Dict[str, str], task_name: str, result_path: str = None):
    """
    Mark a subtask as completed
    
    Args:
        subtasks: Subtask mapping
        task_name: Name of the task to complete
        result_path: Optional path to the result file
    """
    if task_name in subtasks:
        update_subtask_status(
            subtasks[task_name],
            SubtaskStatusEnum.COMPLETED,
            result_path=result_path
        )


def prepare_file_paths(output_path: Path) -> Dict[str, Path]:
    """
    Prepare and create directory structure for hero image generation
    
    Args:
        output_path: Final output path for the hero image
        
    Returns:
        Dictionary with all required file paths
    """
    campaign_dir = output_path.parent.parent  # Go up from heroes/ to campaign_id/
    base_materials_dir = campaign_dir / BASE_MATERIALS_DIR / output_path.stem
    base_materials_dir.mkdir(parents=True, exist_ok=True)
    
    return {
        'background': base_materials_dir / "background.png",
        'product': base_materials_dir / "product.png",
        'with_overlay': base_materials_dir / "final_with_overlay.png",
        'composed': output_path.parent / f"{output_path.stem}_composed.png",
        'final': output_path
    }


def generate_creative_direction(
    text_generator: TextGenerator,
    campaign: Dict[str, Any],
    product: Dict[str, Any],
    subtasks: Dict[str, str]
) -> HeroImage:
    """
    Generate creative direction for the hero image using GPT
    
    Args:
        text_generator: Text generation service
        campaign: Campaign data
        product: Product data
        subtasks: Subtask mapping for progress tracking
        
    Returns:
        HeroImage with creative direction
    """
    start_subtask(subtasks, "Initial Prompt Creation")
    
    # Build creative prompt
    creative_prompt = f"""You are an expert creative designer tasked with designing a hero image for a campaign.
    
Campaign Details:
- Campaign Name: {campaign['campaign_name']}
- Product Name: {product['name']}
- Campaign Message: {campaign['campaign_message']}
- Brand Guidelines: {str(campaign['brand_guidelines'])}
- Target Markets: {str(campaign['target_markets'])}
- Target Audience: {str(campaign['target_audience'])}
- Additional Information: {campaign['additional_information']}

Provide creative direction for a 9:16 ratio hero image with these elements:

1. product: How the product should be oriented (portrait, landscape, tilted, etc.). Must stay identical to the original product image.
2. background: Description of the ideal background for the image.
3. text_overlay_description: Layout description for text overlay (position, size, background, color, etc.)
4. composition: How to compose the background and product together (do not mention text overlay).

Each description should be one paragraph, maximum 100 words, and self-explanatory."""

    creative_direction = text_generator.generate_structured(creative_prompt, HeroImage)
    
    complete_subtask(subtasks, "Initial Prompt Creation")
    
    return creative_direction


async def generate_base_assets(
    image_generator: ImageGenerator,
    creative_direction: HeroImage,
    product_image: str,
    file_paths: Dict[str, Path],
    campaign_id: str,
    output_stem: str,
    subtasks: Dict[str, str]
) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Generate product and background images in parallel, then save them
    
    Args:
        image_generator: Image generation service
        creative_direction: Creative direction from GPT
        product_image: Base64 encoded product image
        file_paths: Dictionary with file paths
        campaign_id: Campaign ID for result path
        output_stem: Output file stem for result path
        subtasks: Subtask mapping for progress tracking
        
    Returns:
        Tuple of (product_image_result, background_image_result)
    """
    start_subtask(subtasks, "Create Background 16:9")
    start_subtask(subtasks, "Generate Product Image")
    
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
    
    # Save intermediate assets
    image_generator.save_image(background_image_result['image_base64'], str(file_paths['background']))
    image_generator.save_image(product_image_result['image_base64'], str(file_paths['product']))
    
    # Mark tasks as completed
    complete_subtask(
        subtasks,
        "Create Background 16:9",
        f"/storage/outputs/{campaign_id}/base_materials/{output_stem}/background.png"
    )
    complete_subtask(
        subtasks,
        "Generate Product Image",
        f"/storage/outputs/{campaign_id}/base_materials/{output_stem}/product.png"
    )
    
    return product_image_result, background_image_result


def compose_images(
    image_generator: ImageGenerator,
    creative_direction: HeroImage,
    product_image_result: Dict[str, Any],
    background_image_result: Dict[str, Any],
    file_paths: Dict[str, Path],
    campaign_id: str,
    output_stem: str,
    subtasks: Dict[str, str]
) -> Dict[str, Any]:
    """
    Compose product and background into final image
    
    Args:
        image_generator: Image generation service
        creative_direction: Creative direction from GPT
        product_image_result: Generated product image data
        background_image_result: Generated background image data
        file_paths: Dictionary with file paths
        campaign_id: Campaign ID for result path
        output_stem: Output file stem for result path
        subtasks: Subtask mapping for progress tracking
        
    Returns:
        Composed image result
    """
    start_subtask(subtasks, "Insert Product in Background")
    
    # Compose images
    composed_result = image_generator.generate(
        prompt=creative_direction.composition,
        images=[product_image_result['image_base64'], background_image_result['image_base64']],
        background="opaque",
        input_fidelity="high",
        size="1024x1536"
    )
    image_generator.save_image(composed_result['image_base64'], str(file_paths['composed']))
    
    complete_subtask(
        subtasks,
        "Insert Product in Background",
        f"/storage/outputs/{campaign_id}/heroes/{output_stem}_composed.png"
    )
    
    return composed_result


def add_text_overlay(
    image_generator: ImageGenerator,
    creative_direction: HeroImage,
    composed_result: Dict[str, Any],
    file_paths: Dict[str, Path],
    campaign_id: str,
    output_stem: str,
    subtasks: Dict[str, str]
):
    """
    Add text overlay to the composed image
    
    Args:
        image_generator: Image generation service
        creative_direction: Creative direction from GPT
        composed_result: Composed image data
        file_paths: Dictionary with file paths
        campaign_id: Campaign ID for result path
        output_stem: Output file stem for result path
        subtasks: Subtask mapping for progress tracking
    """
    start_subtask(subtasks, "Add Text Overlay")
    
    # Generate with overlay
    with_overlay_result = image_generator.generate(
        prompt=creative_direction.text_overlay_description,
        images=[composed_result['image_base64']],
        background="opaque",
        input_fidelity="high",
        size="1024x1536"
    )
    
    # Save both copies
    image_generator.save_image(with_overlay_result['image_base64'], str(file_paths['with_overlay']))
    image_generator.save_image(with_overlay_result['image_base64'], str(file_paths['final']))
    
    complete_subtask(
        subtasks,
        "Add Text Overlay",
        f"/storage/outputs/{campaign_id}/heroes/{output_stem}.png"
    )


async def create_hero_image_with_gpt(
    output_path: Path,
    product: Dict[str, Any],
    campaign: Dict[str, Any],
    job_id: str = None
):
    """
    Create a hero image with product information using GPT-5
    
    This is the main orchestration function that coordinates all steps of hero image generation.
    
    File Structure:
        outputs/{campaign_id}/heroes/:
            - {product}.png: Final image with text overlay (main output)
            - {product}_composed.png: Final composed image (background + product)
        
        outputs/{campaign_id}/base_materials/{product}/:
            - background.png: AI-generated background
            - product.png: AI-enhanced product image
            - final_with_overlay.png: Composed image with text overlay
    
    Process:
        1. Generate creative direction using GPT
        2. Generate and save base assets (product + background)
        3. Compose product with background
        4. Add text overlay
    """
    # Initialize generators and load product image
    image_generator = ImageGenerator()
    text_generator = TextGenerator()
    product_image = load_image_as_base64(product['image'], STORAGE_DIR)
    product_name = product['name']
    
    # Get subtasks for tracking
    subtasks = get_subtasks_map(job_id, product_name)
    
    # Prepare file paths
    file_paths = prepare_file_paths(output_path)
    
    # Step 1: Generate creative direction
    creative_direction = generate_creative_direction(
        text_generator=text_generator,
        campaign=campaign,
        product=product,
        subtasks=subtasks
    )
    
    # Step 2: Generate and save base assets (product + background)
    product_image_result, background_image_result = await generate_base_assets(
        image_generator=image_generator,
        creative_direction=creative_direction,
        product_image=product_image,
        file_paths=file_paths,
        campaign_id=campaign['id'],
        output_stem=output_path.stem,
        subtasks=subtasks
    )
    
    # Step 3: Compose images
    composed_result = compose_images(
        image_generator=image_generator,
        creative_direction=creative_direction,
        product_image_result=product_image_result,
        background_image_result=background_image_result,
        file_paths=file_paths,
        campaign_id=campaign['id'],
        output_stem=output_path.stem,
        subtasks=subtasks
    )
    
    # Step 4: Add text overlay
    add_text_overlay(
        image_generator=image_generator,
        creative_direction=creative_direction,
        composed_result=composed_result,
        file_paths=file_paths,
        campaign_id=campaign['id'],
        output_stem=output_path.stem,
        subtasks=subtasks
    )

