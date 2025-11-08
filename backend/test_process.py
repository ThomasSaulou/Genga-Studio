#!/usr/bin/env python3
"""
Test script for process_campaign function
"""

import asyncio
import sys
sys.path.append('/Users/thomassaulou/Documents/perso/Genga-Studio/backend')

from core.process_campaign import process_campaign

async def test():
    """Test the campaign processing"""
    # You need to provide a valid job_id from your database
    job_id = input("Enter a job_id to test (or press Enter to skip): ").strip()
    
    if not job_id:
        print("No job_id provided. Skipping test.")
        return
    
    try:
        await process_campaign(job_id)
        print("\n✅ Test completed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test())

