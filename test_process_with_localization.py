"""
Test script to verify localization is integrated into process_campaign
Tests that subtasks are created correctly at the start

Run from root directory:
    python test_process_with_localization.py
"""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from database import SessionLocal
from core.process_campaign import load_campaign_data
from utils.subtask_manager import get_subtasks_by_product

# Job ID to test
JOB_ID = "54af43c9-11c6-41a2-aaed-3c0d44aa6fde"


def main():
    print("=" * 80)
    print("🧪 Testing Localization Integration in process_campaign")
    print("=" * 80)
    
    # Load campaign data from database
    db = SessionLocal()
    try:
        campaign_data = load_campaign_data(db, JOB_ID)
        
        if not campaign_data:
            print(f"❌ Campaign not found for job {JOB_ID}")
            return
        
        print(f"\n📋 Campaign: {campaign_data['campaign_name']}")
        print(f"📦 Products: {len(campaign_data['products'])} products")
        print(f"📐 Aspect ratios: {', '.join(campaign_data['aspect_ratios'])}")
        
        # Get all countries
        all_countries = []
        for market in campaign_data['target_markets']:
            all_countries.extend(market.get('countries', []))
        print(f"📍 Countries: {', '.join(all_countries)}")
        
        # Check subtasks for first product
        if not campaign_data['products']:
            print("❌ No products found")
            return
        
        product = campaign_data['products'][0]
        product_name = product['name']
        
        print(f"\n🔍 Checking subtasks for product: {product_name}")
        print("=" * 80)
        
        subtasks = get_subtasks_by_product(JOB_ID, product_name)
        
        if not subtasks:
            print("❌ No subtasks found")
            return
        
        print(f"\n✅ Found {len(subtasks)} subtasks")
        
        # Group by type
        hero_tasks = []
        resize_tasks = []
        localization_tasks = []
        
        for task in subtasks:
            task_name = task['task_name']
            if 'Resize to' in task_name:
                resize_tasks.append(task)
            elif 'Localize' in task_name:
                localization_tasks.append(task)
            else:
                hero_tasks.append(task)
        
        print(f"\n📊 Subtask Breakdown:")
        print(f"  🎨 Hero tasks: {len(hero_tasks)}")
        for task in hero_tasks:
            print(f"    - {task['task_name']} (order: {task['task_order']}, status: {task['status']})")
        
        print(f"\n  📐 Resize tasks: {len(resize_tasks)}")
        for task in resize_tasks:
            print(f"    - {task['task_name']} (order: {task['task_order']}, status: {task['status']})")
        
        print(f"\n  🌍 Localization tasks: {len(localization_tasks)}")
        for task in localization_tasks[:5]:  # Show first 5
            print(f"    - {task['task_name']} (order: {task['task_order']}, status: {task['status']})")
        if len(localization_tasks) > 5:
            print(f"    ... and {len(localization_tasks) - 5} more")
        
        # Verify expected counts
        expected_hero = 4  # Standard hero tasks
        expected_resize = len(campaign_data['aspect_ratios'])
        expected_localization = len(campaign_data['aspect_ratios']) * len(all_countries)
        
        print(f"\n📈 Expected vs Actual:")
        print(f"  Hero: {expected_hero} expected, {len(hero_tasks)} actual {'✅' if len(hero_tasks) == expected_hero else '❌'}")
        print(f"  Resize: {expected_resize} expected, {len(resize_tasks)} actual {'✅' if len(resize_tasks) == expected_resize else '❌'}")
        print(f"  Localization: {expected_localization} expected, {len(localization_tasks)} actual {'✅' if len(localization_tasks) == expected_localization else '❌'}")
        
        if (len(hero_tasks) == expected_hero and 
            len(resize_tasks) == expected_resize and 
            len(localization_tasks) == expected_localization):
            print(f"\n{'=' * 80}")
            print("✅ All subtasks created correctly!")
            print(f"{'=' * 80}")
        else:
            print(f"\n{'=' * 80}")
            print("⚠️ Subtask counts don't match expected values")
            print(f"{'=' * 80}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

