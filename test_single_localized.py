"""
Test script for generate_single_localized_image function
Loads data from job 54af43c9-11c6-41a2-aaed-3c0d44aa6fde

Run from backend directory:
    cd backend
    python ../test_single_localized.py
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from database import SessionLocal, Campaign, Job
from core.generate_localized import generate_single_localized_image
from core.process_campaign import load_campaign_data

# Job ID to test
JOB_ID = "54af43c9-11c6-41a2-aaed-3c0d44aa6fde"

# Storage paths
STORAGE_DIR = Path(__file__).resolve().parent / "backend" / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"


async def main():
    print("=" * 80)
    print("🧪 Testing generate_single_localized_image")
    print("=" * 80)
    
    # Load campaign data from database
    db = SessionLocal()
    try:
        campaign_data = load_campaign_data(db, JOB_ID)
        
        if not campaign_data:
            print(f"❌ Campaign not found for job {JOB_ID}")
            return
        
        print(f"\n📋 Campaign: {campaign_data['campaign_name']}")
        print(f"📝 Message: {campaign_data['campaign_message']}")
        print(f"🎨 Colors: {campaign_data['brand_guidelines']['primary_color']} / {campaign_data['brand_guidelines']['secondary_color']}")
        print(f"🌍 Target markets: {len(campaign_data['target_markets'])} regions")
        print(f"📦 Products: {len(campaign_data['products'])} products")
        
        # Get first product
        if not campaign_data['products']:
            print("❌ No products found")
            return
        
        product = campaign_data['products'][0]
        product_name = product['name']
        
        print(f"\n🎯 Testing with product: {product_name}")
        
        # Get first aspect ratio
        if not campaign_data['aspect_ratios']:
            print("❌ No aspect ratios found")
            return
        
        aspect_ratio = campaign_data['aspect_ratios'][0]
        print(f"📐 Using aspect ratio: {aspect_ratio}")
        
        # Find resized image for this product and aspect ratio
        campaign_dir = OUTPUTS_DIR / JOB_ID
        resized_dir = campaign_dir / "resized"
        
        # Look for resized image
        safe_product = product_name.replace(' ', '_').replace('/', '_')
        safe_ratio = aspect_ratio.replace(':', '_')
        resized_path = resized_dir / f"{safe_product}_{safe_ratio}.png"
        
        if not resized_path.exists():
            print(f"❌ Resized image not found: {resized_path}")
            return
        
        print(f"✅ Found resized image: {resized_path.name}")
        
        # Get first target market and country
        if not campaign_data['target_markets']:
            print("❌ No target markets found")
            return
        
        target_market = campaign_data['target_markets'][0]
        if not target_market.get('countries'):
            print("❌ No countries found in target market")
            return
        
        country = target_market['countries'][0]
        region = target_market['region']
        
        print(f"🌍 Testing localization for: {country} ({region})")
        
        # Create output directory
        output_dir = campaign_dir / "localized"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\n{'=' * 80}")
        print("🚀 Starting localization...")
        print(f"{'=' * 80}\n")
        
        # Test the function
        result_path = await generate_single_localized_image(
            resized_path=resized_path,
            aspect_ratio=aspect_ratio,
            country=country,
            product_name=product_name,
            output_dir=output_dir,
            campaign=campaign_data,
            campaign_id=JOB_ID,
            job_id=JOB_ID
        )
        
        print(f"\n{'=' * 80}")
        print("✅ Test completed successfully!")
        print(f"{'=' * 80}")
        print(f"\n📁 Output: {result_path}")
        print(f"📏 Size: {result_path.stat().st_size / 1024:.1f} KB")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())

