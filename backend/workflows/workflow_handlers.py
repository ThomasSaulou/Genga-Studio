"""
Workflow Handlers

This module implements the actual logic for each workflow step.
Each handler is a simple async function that processes one product through one step.

Handlers follow the WorkflowHandler protocol for type safety.
"""

import asyncio
from typing import Dict, Any, List
from pathlib import Path

from workflows.workflow_config import WorkflowStep
from workflows.workflow_engine import WorkflowContext, WorkflowEngine


# ============================================================================
# HERO GENERATION HANDLER
# ============================================================================

async def handle_generate_heroes(
    step: WorkflowStep,
    product: Dict[str, Any],
    context: WorkflowContext
) -> List[Dict[str, Any]]:
    """
    Generate hero image for a product
    
    Args:
        step: Workflow step definition
        product: Product data
        context: Workflow context
        
    Returns:
        List of generated hero images
    """
    from core.generate_heroes import generate_single_hero
    
    product_name = product['name']
    
    print(f"  🎨 Generating hero for: {product_name}")
    
    try:
        # Generate hero image
        hero_path = await generate_single_hero(
            job_id=context.job_id,
            campaign=context.campaign_data,
            product=product,
            output_dir=context.heroes_dir
        )
        
        hero_data = {
            "product": product_name,
            "path": str(hero_path),
            "type": "hero"
        }
        
        print(f"  ✅ Hero generated: {hero_path.name}")
        
        return [hero_data]
    
    except Exception as e:
        print(f"  ❌ Error generating hero for {product_name}: {str(e)}")
        raise


# ============================================================================
# RESIZE HANDLER
# ============================================================================

async def handle_resize_heroes(
    step: WorkflowStep,
    product: Dict[str, Any],
    context: WorkflowContext
) -> List[Dict[str, Any]]:
    """
    Resize hero images to all aspect ratios
    
    Args:
        step: Workflow step definition
        product: Product data
        context: Workflow context
        
    Returns:
        List of resized images
    """
    from core.generate_resized import resize_single_image
    
    product_name = product['name']
    
    # Get hero from previous step
    heroes = context.get_result("generate_heroes", product_name)
    if not heroes or len(heroes) == 0:
        print(f"  ⚠️ No hero found for {product_name}, skipping resize")
        return []
    
    hero_path = Path(heroes[0]['path'])
    
    aspect_ratios = context.campaign_data['aspect_ratios']
    print(f"  📐 Resizing {product_name} to {len(aspect_ratios)} aspect ratios...")
    
    # Create resize tasks for all aspect ratios
    resize_tasks = [
        (
            aspect_ratio,
            resize_single_image(
                hero_path=hero_path,
                aspect_ratio=aspect_ratio,
                product_name=product_name,
                output_dir=context.resized_dir,
                campaign_id=context.campaign_data['id'],
                job_id=context.job_id
            )
        )
        for aspect_ratio in aspect_ratios
    ]
    
    # Execute all resize tasks in parallel
    results = await asyncio.gather(
        *[task for _, task in resize_tasks],
        return_exceptions=True
    )
    
    # Process results
    resized = []
    for (aspect_ratio, _), result in zip(resize_tasks, results):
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
            print(f"    ✅ Resized to {aspect_ratio}")
    
    return resized


# ============================================================================
# LOCALIZATION HANDLER
# ============================================================================

async def handle_localize_images(
    step: WorkflowStep,
    product: Dict[str, Any],
    context: WorkflowContext
) -> List[Dict[str, Any]]:
    """
    Localize resized images for all target markets
    
    Args:
        step: Workflow step definition
        product: Product data
        context: Workflow context
        
    Returns:
        List of localized images
    """
    from core.generate_localized import generate_localized_images
    
    product_name = product['name']
    
    print(f"  🌍 Localizing {product_name} for target markets...")
    
    try:
        # Generate localized images
        localized = await generate_localized_images(
            job_id=context.job_id,
            campaign=context.campaign_data,
            product=product
        )
        
        print(f"  ✅ Localized {product_name}: {len(localized)} images")
        
        return localized
    
    except Exception as e:
        print(f"  ❌ Error localizing {product_name}: {str(e)}")
        raise


# ============================================================================
# HANDLER REGISTRATION
# ============================================================================

def register_all_handlers(engine: WorkflowEngine) -> None:
    """
    Register all handlers with the workflow engine
    
    This function is called automatically when the workflow system is initialized.
    
    Args:
        engine: WorkflowEngine instance to register handlers with
    """
    # Register handlers
    engine.register_handler("handle_generate_heroes", handle_generate_heroes)
    engine.register_handler("handle_resize_heroes", handle_resize_heroes)
    engine.register_handler("handle_localize_images", handle_localize_images)
    
    print("✅ All workflow handlers registered")


# ============================================================================
# CUSTOM HANDLER EXAMPLE
# ============================================================================

# If you want to add a custom step, create a handler like this:

async def handle_custom_step(
    step: WorkflowStep,
    product: Dict[str, Any],
    context: WorkflowContext
) -> Any:
    """
    Example custom handler
    
    To use this:
    1. Add a new WorkflowStep to WORKFLOW_STEPS in workflow_config.py
    2. Set handler="custom_step"
    3. Register this handler: engine.register_handler("handle_custom_step", handle_custom_step)
    
    Args:
        step: Workflow step definition
        product: Product data
        context: Workflow context
        
    Returns:
        Any result data
    """
    product_name = product['name']
    
    print(f"  🔧 Custom processing for: {product_name}")
    
    # Your custom logic here
    # You can:
    # - Access previous results: context.get_result("step_id", product_name)
    # - Access campaign data: context.campaign_data
    # - Access directories: context.heroes_dir, context.resized_dir, etc.
    # - Add errors: context.add_error("error message")
    
    result = {"status": "success", "product": product_name}
    
    return result
