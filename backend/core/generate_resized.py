"""
Resized Image Generation Module

Generates resized versions of hero images for different aspect ratios.
Each hero image is resized to all specified aspect ratios.
"""
from typing import Dict, List, Any
from pathlib import Path
from utils.job_manager import update_job_progress
from utils.subtask_manager import update_subtask_status, get_subtasks_by_product
from database import SubtaskStatusEnum
from services.image_generator import ImageGenerator
from utils.image_utils import load_image_as_base64

# Storage paths
STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"


async def generate_resized(job_id: str, campaign: Dict[str, Any], heroes: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Generate resized versions of hero images for different aspect ratios
    
    Args:
        job_id: Campaign job ID
        campaign: Campaign data dictionary
        heroes: List of hero images with metadata
        
    Returns:
        List of generated resized image paths with metadata
        
    Process:
        For each product:
            For each aspect ratio:
                1. Load hero image
                2. Resize to target aspect ratio
                3. Save to storage/outputs/{campaign_id}/resized/{product}_{aspect_ratio}.png
    """
    print("\n📐 Starting Image Resizing...")
    print("=" * 80)
    
    # Ensure campaign output directory exists with resized subdirectory
    campaign_dir = OUTPUTS_DIR / campaign['id']
    campaign_resized_dir = campaign_dir / "resized"
    campaign_resized_dir.mkdir(parents=True, exist_ok=True)
    
    resized_images = []
    total_resizes = len(campaign['products']) * len(campaign['aspect_ratios'])
    current = 0
    
    # Note: Subtasks are created upfront in process_campaign.py before this function is called
    
    # Resize each hero to all aspect ratios
    for product in campaign['products']:
        product_name = product['name']
        
        # Find the hero for this product
        hero = next((h for h in heroes if h['product'] == product_name), None)
        if not hero:
            print(f"  ⚠️ Hero not found for {product_name}, skipping resizes")
            continue
        
        hero_path = Path(hero['path'])
        
        for aspect_ratio in campaign['aspect_ratios']:
            current += 1
            
            print(f"\n[{current}/{total_resizes}] Resizing image:")
            print(f"  📦 Product: {product_name}")
            print(f"  📐 Aspect Ratio: {aspect_ratio}")
            
            try:
                # Get subtask for tracking
                subtasks = get_subtasks_map(job_id, product_name)
                task_name = f"Resize to {aspect_ratio}"
                
                # Mark subtask as processing
                if task_name in subtasks:
                    update_subtask_status(subtasks[task_name], SubtaskStatusEnum.PROCESSING)
                
                # Resize the image
                resized_path = await resize_single_image(
                    hero_path=hero_path,
                    aspect_ratio=aspect_ratio,
                    product_name=product_name,
                    output_dir=campaign_resized_dir,
                    campaign_id=campaign['id']
                )
                
                # Store resized metadata
                resized_images.append({
                    "product": product_name,
                    "aspect_ratio": aspect_ratio,
                    "path": str(resized_path),
                    "type": "resized"
                })
                
                # Mark subtask as completed
                if task_name in subtasks:
                    update_subtask_status(
                        subtasks[task_name],
                        SubtaskStatusEnum.COMPLETED,
                        result_path=f"/storage/outputs/{campaign['id']}/resized/{resized_path.name}"
                    )
                
                # Update progress (resizing = 33-66% of total)
                progress = 33 + int((current / total_resizes) * 33)
                update_job_progress(
                    job_id=job_id,
                    progress=progress,
                    current_task=f"Resizing: {product_name} to {aspect_ratio}",
                    completed=current
                )
                
                print(f"  ✅ Saved: {resized_path.name}")
                
            except Exception as e:
                print(f"  ❌ Error resizing {product_name} to {aspect_ratio}: {str(e)}")
                
                # Mark subtask as failed
                if task_name in subtasks:
                    update_subtask_status(
                        subtasks[task_name],
                        SubtaskStatusEnum.FAILED,
                        error=str(e)
                    )
                # Continue with next resize even if this one fails
                continue
    
    print("\n" + "=" * 80)
    print(f"✅ Generated {len(resized_images)} resized images")
    print("=" * 80 + "\n")
    
    return resized_images


async def resize_single_image(
    hero_path: Path,
    aspect_ratio: str,
    product_name: str,
    output_dir: Path,
    campaign_id: str,
    job_id: str = None
) -> Path:
    """
    Resize a single hero image to a specific aspect ratio
    
    Uses the base materials (background and product) to recompose the image
    in the new aspect ratio using AI image generation.
    
    Args:
        hero_path: Path to the hero image
        aspect_ratio: Target aspect ratio (e.g., "1:1", "9:16", "4:5")
        product_name: Name of the product
        output_dir: Directory to save the resized image
        campaign_id: Campaign ID for naming
        job_id: Optional job ID for subtask tracking
        
    Returns:
        Path to the resized image
    """
    # Get subtask for tracking
    subtasks = {}
    if job_id:
        subtasks = get_subtasks_map(job_id, product_name)
    
    task_name = f"Resize to {aspect_ratio}"
    
    # Mark subtask as processing
    if task_name in subtasks:
        update_subtask_status(subtasks[task_name], SubtaskStatusEnum.PROCESSING)
    
    try:
        # Create filename (safe for filesystem)
        safe_product = product_name.replace(' ', '_').replace('/', '_').replace('\\', '_')
        safe_ratio = aspect_ratio.replace(':', '_')
        filename = f"{safe_product}_{safe_ratio}.png"
        output_path = output_dir / filename
        
        print(f"    🔄 Resizing {hero_path.name} to {aspect_ratio}")
        
        # Get base materials directory for this product
        campaign_dir = OUTPUTS_DIR / campaign_id
        base_materials_dir = campaign_dir / "base_materials" / safe_product
        
        # Load background and product from base materials
        background_path = base_materials_dir / "background.png"
        product_path = base_materials_dir / "product.png"
        
        if not background_path.exists() or not product_path.exists():
            print(f"    ⚠️ Base materials not found for {product_name}, falling back to hero copy")
            import shutil
            if hero_path.exists():
                shutil.copy(hero_path, output_path)
            
            # Mark subtask as completed
            if task_name in subtasks:
                update_subtask_status(
                    subtasks[task_name],
                    SubtaskStatusEnum.COMPLETED,
                    result_path=f"/storage/outputs/{campaign_id}/resized/{output_path.name}"
                )
            
            return output_path
        
        # Load images as base64
        background_base64 = load_image_as_base64(str(background_path.relative_to(STORAGE_DIR)), STORAGE_DIR)
        product_base64 = load_image_as_base64(str(product_path.relative_to(STORAGE_DIR)), STORAGE_DIR)
        
        if not background_base64 or not product_base64:
            print("    ⚠️ Failed to load base materials, falling back to hero copy")
            import shutil
            if hero_path.exists():
                shutil.copy(hero_path, output_path)
            
            # Mark subtask as completed
            if task_name in subtasks:
                update_subtask_status(
                    subtasks[task_name],
                    SubtaskStatusEnum.COMPLETED,
                    result_path=f"/storage/outputs/{campaign_id}/resized/{output_path.name}"
                )
            
            return output_path
        
        # Calculate target size based on aspect ratio
        target_size = get_size_for_aspect_ratio(aspect_ratio)
        
        # Initialize image generator
        image_generator = ImageGenerator()
        
        # Compose images in new aspect ratio using AI
        print(f"    🎨 Composing image with AI for {aspect_ratio} ratio...")
        composition_prompt = f"""Compose the product and background together in a {aspect_ratio} aspect ratio.
Keep the product prominent and well-positioned within the frame.
Maintain the visual style and ensure the composition looks natural and balanced for this aspect ratio."""
        
        # Call async API directly using AsyncOpenAI
        composed_result = await image_generator.generate(
            prompt=composition_prompt,
            images=[product_base64, background_base64],
            background="opaque",
            input_fidelity="high",
            size=target_size
        )
        
        # Save the resized image
        image_generator.save_image(composed_result['image_base64'], str(output_path))
        
        print(f"    ✅ Saved resized image: {output_path.name}")
        
        # Mark subtask as completed
        if task_name in subtasks:
            update_subtask_status(
                subtasks[task_name],
                SubtaskStatusEnum.COMPLETED,
                result_path=f"/storage/outputs/{campaign_id}/resized/{output_path.name}"
            )
        
        return output_path
        
    except Exception as e:
        # Mark subtask as failed
        if task_name in subtasks:
            update_subtask_status(
                subtasks[task_name],
                SubtaskStatusEnum.FAILED,
                error=str(e)
            )
        raise


def get_size_for_aspect_ratio(aspect_ratio: str) -> str:
    """
    Get the appropriate size string for a given aspect ratio
    
    Args:
        aspect_ratio: Aspect ratio (e.g., "1:1", "9:16", "4:5", "16:9")
        
    Returns:
        Size string for image generation (e.g., "1024x1024")
    """
    # Map common aspect ratios to sizes
    size_map = {
        "1:1": "1024x1024",      # Square
        "16:9": "1536x1024",     # Landscape (same as hero)
        "9:16": "1024x1536",     # Portrait
    }
    
    # Return mapped size or default to auto
    return size_map.get(aspect_ratio, "auto")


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

