"""
Image Validation Module

Validates localized images for:
1. Brand compliance (logo presence, brand colors)
2. Legal content checks (prohibited words)
"""

import asyncio
from typing import Dict, Any, List, Literal
from pathlib import Path
from pydantic import BaseModel, Field

from services.image_generator import TextGenerator
from utils.image_utils import load_image_as_base64
from utils.subtask_manager import update_subtask_validation


class ValidationResult(BaseModel):
    """Model for image validation result"""
    
    brand_compliance: Literal["good", "bad"] = Field(
        description="Whether the image complies with brand guidelines (logo present, correct colors)"
    )
    brand_compliance_comment: str = Field(
        description="Detailed comment about brand compliance"
    )
    
    legal_content_check: Literal["good", "bad"] = Field(
        description="Whether the image passes legal content checks (no prohibited words)"
    )
    legal_content_check_comment: str = Field(
        description="Detailed comment about legal content"
    )


async def validate_single_image(
    image_path: Path,
    campaign: Dict[str, Any],
    product_name: str,
    country: str,
    aspect_ratio: str,
    job_id: str = None
) -> Dict[str, Any]:
    """
    Validate a single localized image
    
    Args:
        image_path: Path to the localized image
        campaign: Campaign data with brand guidelines
        product_name: Name of the product
        country: Target country
        aspect_ratio: Image aspect ratio
        job_id: Optional job ID for subtask tracking
        
    Returns:
        Dictionary with validation results
    """
    try:
        print(f"    🔍 Validating {image_path.name}...")
        
        # Load image as base64
        STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
        image_base64 = load_image_as_base64(
            str(image_path.relative_to(STORAGE_DIR)),
            STORAGE_DIR
        )
        
        if not image_base64:
            raise Exception("Failed to load image for validation")
        
        # Prepare validation prompt
        brand_guidelines = campaign.get('brand_guidelines', {})
        primary_color = brand_guidelines.get('primary_color', 'N/A')
        secondary_color = brand_guidelines.get('secondary_color', 'N/A')
        logo_placement = brand_guidelines.get('logo_placement', 'N/A')
        
        validation_prompt = f"""You are a brand compliance and legal content validator.

Analyze this localized campaign image for {country} and check:

1. BRAND COMPLIANCE:
   - Is the brand logo visible and properly placed? (Expected placement: {logo_placement})
   - Are the brand colors used correctly? (Primary: {primary_color}, Secondary: {secondary_color})
   - Does the overall design match the brand guidelines?

2. LEGAL CONTENT:
   - Are there any prohibited or inappropriate words in the text?
   - Is the text clear and readable?
   - Are there any misleading claims?

Campaign context:
- Product: {product_name}
- Target market: {country}
- Campaign message: {campaign.get('campaign_message', 'N/A')}

Provide a short assessment for both checks. be cool"""

        # Call GPT-5 with vision for validation
        text_generator = TextGenerator()
        
        validation_result = await text_generator.generate_structured_with_image(
            prompt=validation_prompt,
            image_base64=image_base64,
            schema=ValidationResult
        )
        
        # Print validation results
        brand_emoji = "✅" if validation_result.brand_compliance == "good" else "⚠️"
        legal_emoji = "✅" if validation_result.legal_content_check == "good" else "⚠️"
        print(f"    Validation completed:")
        print(f"       {brand_emoji} Brand: {validation_result.brand_compliance} - {validation_result.brand_compliance_comment[:50]}...")
        print(f"       {legal_emoji} Legal: {validation_result.legal_content_check} - {validation_result.legal_content_check_comment[:50]}...")
        
        # Update the localization subtask with validation results
        if job_id:
            update_subtask_validation(
                job_id=job_id,
                product_name=product_name,
                aspect_ratio=aspect_ratio,
                country=country,
                brand_compliance=validation_result.brand_compliance,
                brand_compliance_comment=validation_result.brand_compliance_comment,
                legal_content_check=validation_result.legal_content_check,
                legal_content_check_comment=validation_result.legal_content_check_comment
            )
        
        return {
            "image_path": str(image_path),
            "product": product_name,
            "country": country,
            "aspect_ratio": aspect_ratio,
            "brand_compliance": validation_result.brand_compliance,
            "brand_compliance_comment": validation_result.brand_compliance_comment,
            "legal_content_check": validation_result.legal_content_check,
            "legal_content_check_comment": validation_result.legal_content_check_comment
        }
    
    except Exception as e:
        error_msg = f"Error validating image: {str(e)}"
        print(f"    ❌ {error_msg}")
        
        # Update subtask with error
        if job_id:
            update_subtask_validation(
                job_id=job_id,
                product_name=product_name,
                aspect_ratio=aspect_ratio,
                country=country,
                brand_compliance="bad",
                brand_compliance_comment=error_msg,
                legal_content_check="bad",
                legal_content_check_comment=error_msg
            )
        
        # Return error result
        return {
            "image_path": str(image_path),
            "product": product_name,
            "country": country,
            "aspect_ratio": aspect_ratio,
            "brand_compliance": "bad",
            "brand_compliance_comment": error_msg,
            "legal_content_check": "bad",
            "legal_content_check_comment": error_msg
        }


async def validate_localized_images(
    localized_images: List[Dict[str, Any]],
    campaign: Dict[str, Any],
    job_id: str = None
) -> List[Dict[str, Any]]:
    """
    Validate all localized images for a product
    
    Args:
        localized_images: List of localized image data
        campaign: Campaign data
        job_id: Optional job ID for tracking
        
    Returns:
        List of validation results
    """
    if not localized_images:
        return []
    
    product_name = localized_images[0]['product']
    
    print(f"\n{'─'*80}")
    print(f"🔍 Validating {len(localized_images)} localized images for: {product_name}")
    print(f"{'─'*80}")
    
    # Create validation tasks for all images
    validation_tasks = []
    for img in localized_images:
        task = validate_single_image(
            image_path=Path(img['path']),
            campaign=campaign,
            product_name=img['product'],
            country=img['country'],
            aspect_ratio=img['aspect_ratio'],
            job_id=job_id
        )
        validation_tasks.append(task)
    
    # Execute all validations in parallel
    results = await asyncio.gather(*validation_tasks, return_exceptions=True)
    
    # Process results
    validations = []
    for result in results:
        if isinstance(result, Exception):
            print(f"  ❌ Validation error: {str(result)}")
        else:
            validations.append(result)
    
    # Print summary
    good_count = sum(1 for v in validations if v['brand_compliance'] == 'good' and v['legal_content_check'] == 'good')
    bad_count = sum(1 for v in validations if v['brand_compliance'] == 'bad' or v['legal_content_check'] == 'bad')
    
    print(f"\n  📊 Validation Summary:")
    print(f"     ✅ Good: {good_count}")
    print(f"     ⚠️  Issues: {bad_count}")
    
    return validations

