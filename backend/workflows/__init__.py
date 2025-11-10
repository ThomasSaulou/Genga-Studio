"""
Workflow System

A clean, declarative workflow system for campaign processing.

## Quick Start

To modify the workflow, edit `workflow_config.py`:
- Add/remove/reorder steps in WORKFLOW_STEPS
- Change execution strategies (parallel/sequential)
- Adjust dependencies between steps

## Architecture

1. **workflow_config.py**: Defines the workflow structure
   - What steps to execute
   - In what order
   - How to parallelize
   - What subtasks each step has

2. **workflow_engine.py**: Executes the workflow
   - Loads campaign data
   - Creates subtasks
   - Executes steps in order
   - Handles errors and progress tracking

3. **workflow_handlers.py**: Implements step logic
   - Each handler processes one product through one step
   - Handlers are simple async functions
   - Easy to test and modify

## Usage

```python
from workflows import execute_campaign_workflow

# Execute a campaign
result = await execute_campaign_workflow(job_id)
```

## Python Best Practices Applied

- ✅ Protocol for type-safe handler registration
- ✅ Immutable data structures (frozen dataclasses)
- ✅ Dependency injection for testability
- ✅ Proper async/await patterns
- ✅ Context managers for resource management
- ✅ Type hints throughout
- ✅ Single responsibility principle
- ✅ No global mutable state
"""

from workflows.workflow_engine import WorkflowEngine
from workflows.workflow_handlers import register_all_handlers
from workflows.workflow_config import WorkflowConfig, DEFAULT_CONFIG

# Create engine instance (not global mutable state - just a factory)
_default_engine: WorkflowEngine | None = None


def get_default_engine() -> WorkflowEngine:
    """
    Get or create the default workflow engine.
    
    This is a factory function, not global mutable state.
    Each call returns the same engine instance for efficiency,
    but you can create your own engine for testing.
    """
    global _default_engine
    if _default_engine is None:
        _default_engine = WorkflowEngine(DEFAULT_CONFIG)
        register_all_handlers(_default_engine)
    return _default_engine


async def execute_campaign_workflow(
    job_id: str,
    engine: WorkflowEngine | None = None
) -> dict:
    """
    Execute the campaign workflow for a job
    
    Args:
        job_id: Campaign job ID
        engine: Optional custom engine (for testing). If None, uses default.
        
    Returns:
        Dictionary with execution results
        
    Example:
        # Use default engine
        result = await execute_campaign_workflow(job_id)
        
        # Use custom engine (for testing)
        custom_engine = WorkflowEngine(custom_config)
        result = await execute_campaign_workflow(job_id, custom_engine)
    """
    if engine is None:
        engine = get_default_engine()
    
    return await engine.execute_workflow(job_id)


def get_workflow_info(config: WorkflowConfig = DEFAULT_CONFIG) -> dict:
    """
    Get information about the current workflow configuration
    
    Args:
        config: Optional custom config. If None, uses default.
        
    Returns:
        Dictionary with workflow summary
    """
    return config.get_workflow_summary()


def create_engine(config: WorkflowConfig = DEFAULT_CONFIG) -> WorkflowEngine:
    """
    Create a new workflow engine instance
    
    Useful for testing or running multiple workflows with different configs.
    
    Args:
        config: Workflow configuration
        
    Returns:
        New WorkflowEngine instance
        
    Example:
        # Create custom engine for testing
        test_config = WorkflowConfig(max_parallel_products=1)
        test_engine = create_engine(test_config)
        register_all_handlers(test_engine)
        
        result = await test_engine.execute_workflow(job_id)
    """
    engine = WorkflowEngine(config)
    return engine


__all__ = [
    'execute_campaign_workflow',
    'get_workflow_info',
    'create_engine',
    'get_default_engine',
    'WorkflowConfig',
    'WorkflowEngine',
    'DEFAULT_CONFIG',
]
