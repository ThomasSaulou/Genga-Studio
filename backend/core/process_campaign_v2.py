"""
Campaign Processing Module (V2)

This is the new, simplified campaign processor that uses the workflow system.

The workflow system separates concerns:
- workflow_config.py: Defines WHAT to do and in what ORDER
- workflow_engine.py: Handles HOW to execute the workflow
- workflow_handlers.py: Implements the actual LOGIC for each step

This file is now just a simple wrapper that delegates to the workflow system.
"""

import asyncio
from typing import Dict, Any

from workflows import execute_campaign_workflow


def process_campaign(job_id: str):
    """
    Main function to process a campaign (synchronous wrapper for background tasks)
    
    Args:
        job_id: The unique identifier for the campaign job
    
    This function simply delegates to the workflow system which handles:
    - Loading campaign data
    - Creating subtasks
    - Executing workflow steps in order
    - Handling parallelization
    - Error handling and progress tracking
    - Finalizing results
    """
    # Run the async workflow in a new event loop
    asyncio.run(process_campaign_async(job_id))


async def process_campaign_async(job_id: str):
    """
    Async implementation of campaign processing
    
    This is now extremely simple - just delegate to the workflow system!
    """
    try:
        result = await execute_campaign_workflow(job_id)
        return result
    
    except Exception as e:
        # The workflow engine handles most errors, but catch any unexpected ones
        from utils.job_manager import fail_job
        error_msg = f"Unexpected error in campaign processing: {str(e)}"
        print(f"❌ {error_msg}")
        fail_job(job_id, error_msg)
        raise


# ============================================================================
# MIGRATION NOTE
# ============================================================================

"""
To migrate from the old process_campaign.py to this new version:

1. Test the new workflow system:
   - Use this file (process_campaign_v2.py) for testing
   - Compare results with the old system
   
2. Once verified, replace the old file:
   - Backup: mv process_campaign.py process_campaign_old.py
   - Replace: mv process_campaign_v2.py process_campaign.py
   
3. Update imports if needed (though the function signatures are the same)

The workflow system gives you:
- ✅ Clean separation of concerns
- ✅ Easy to modify workflow (just edit workflow_config.py)
- ✅ Easy to add new steps (add handler + config)
- ✅ Better error handling
- ✅ More maintainable code
- ✅ Same functionality as before
"""

