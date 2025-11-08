"""
Hero Image Generation Module

Generates hero images for each product × market combination.
Each hero is the base image that will be resized and localized.
"""

import asyncio
from typing import Dict, List, Any
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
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
    total_heroes = len(campaign['products'])  # 1 hero per product
    current = 0
    
    # Generate hero for each product (not per market)
    for product in campaign['products']:
        product_name = product['name']
        current += 1
        
        print(f"\n[{current}/{total_heroes}] Generating hero:")
        print(f"  📦 Product: {product_name}")
        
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
    
    print(f"\n{'='*80}")
    print(f"✅ Generated {len(heroes)} hero images")
    print(f"{'='*80}\n")
    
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
    
    # Simulate generation time
    await asyncio.sleep(1)
    
    # Create placeholder image
    create_hero_image(
        output_path=output_path,
        product=product,
        campaign=campaign
    )
    
    return output_path



def create_hero_image(
    output_path: Path,
    product: Dict[str, Any],
    campaign: Dict[str, Any]
):
    """
    Create a hero image with product information (generic, not market-specific)
    
    Args:
        output_path: Where to save the image
        product: Product data
        campaign: Campaign data
    """
    # Image dimensions (standard hero size)
    width, height = 1200, 630
    
    # Get primary color from brand guidelines (default to red if invalid)
    try:
        primary_color = campaign['brand_guidelines']['primary_color']
        # Convert hex to RGB
        primary_color = primary_color.lstrip('#')
        r, g, b = tuple(int(primary_color[i:i+2], 16) for i in (0, 2, 4))
        bg_color = (r, g, b)
    except:
        bg_color = (235, 16, 0)  # Adobe Red as fallback
    
    # Create image with primary color background
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try to use a nice font, fallback to default
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
        subtitle_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
        text_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
    except:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
    
    # Add semi-transparent overlay for better text readability
    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 100))
    img.paste(overlay, (0, 0), overlay)
    
    # Text content
    y_position = 150
    
    # Campaign name
    campaign_text = campaign['campaign_name']
    draw.text((60, y_position), campaign_text, fill='white', font=title_font)
    y_position += 100
    
    # Product name
    product_text = f"Product: {product['name']}"
    draw.text((60, y_position), product_text, fill='white', font=subtitle_font)
    y_position += 80
    
    # Product description if available
    if 'description' in product and product['description']:
        desc = product['description']
        if len(desc) > 60:
            desc = desc[:57] + "..."
        draw.text((60, y_position), desc, fill='white', font=text_font)
        y_position += 60
    
    # Campaign message (truncated if too long)
    message = campaign['campaign_message']
    if len(message) > 80:
        message = message[:77] + "..."
    draw.text((60, y_position), message, fill='white', font=text_font)
    
    # Add "HERO IMAGE" watermark at bottom
    watermark = "HERO IMAGE - PLACEHOLDER"
    draw.text((60, height - 60), watermark, fill=(255, 255, 255, 180), font=text_font)
    
    # Save image
    img.save(output_path, 'PNG', quality=95)
    print(f"  💾 Created image: {output_path.name}")

