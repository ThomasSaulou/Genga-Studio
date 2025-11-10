"""
Test script for generate_localized_images function
Tests the complete localization flow for all aspect ratios and countries

Run from root directory:
    python test_localized_all.py
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from database import SessionLocal
from core.generate_localized import generate_localized_images
from core.process_campaign import load_campaign_data

# Job ID to test
JOB_ID = "54af43c9-11c6-41a2-aaed-3c0d44aa6fde"


async def main():
    print("=" * 80)
    print("🧪 Testing generate_localized_images (Complete Flow)")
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
        print(f"🌍 Target markets: {len(campaign_data['target_markets'])} regions")
        print(f"📦 Products: {len(campaign_data['products'])} products")
        print(f"📐 Aspect ratios: {', '.join(campaign_data['aspect_ratios'])}")
        
        # Get all countries
        all_countries = []
        for market in campaign_data['target_markets']:
            all_countries.extend(market.get('countries', []))
        print(f"📍 Countries: {', '.join(all_countries)}")
        
        # Get first product
        if not campaign_data['products']:
            print("❌ No products found")
            return
        
        product = campaign_data['products'][0]
        
        print(f"\n{'=' * 80}")
        print("🚀 Starting complete localization flow...")
        print(f"{'=' * 80}")
        
        # Test the function
        localized_images = await generate_localized_images(
            job_id=JOB_ID,
            campaign=campaign_data,
            product=product
        )
        
        print(f"\n{'=' * 80}")
        print("✅ Test completed successfully!")
        print(f"{'=' * 80}")
        
        print(f"\n📊 Summary:")
        print(f"  Total localized images: {len(localized_images)}")
        
        # Group by aspect ratio
        by_ratio = {}
        for img in localized_images:
            ratio = img['aspect_ratio']
            if ratio not in by_ratio:
                by_ratio[ratio] = []
            by_ratio[ratio].append(img)
        
        print(f"\n📐 By Aspect Ratio:")
        for ratio, images in by_ratio.items():
            print(f"  {ratio}: {len(images)} images")
            for img in images:
                print(f"    - {img['country']}: {Path(img['path']).name}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())

