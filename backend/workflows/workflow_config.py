"""
Workflow Configuration System

This module defines the campaign processing workflow in a clean, declarative way.
All workflow steps, their order, dependencies, and execution logic are defined here.

To modify the workflow:
1. Edit the WORKFLOW_STEPS list to add/remove/reorder steps
2. Update step dependencies in the 'depends_on' field
3. Adjust parallelization strategy in 'execution_strategy' field
4. Implement step handlers in workflow_handlers.py
"""

from typing import List, Dict, Any, Optional
from enum import Enum
from dataclasses import dataclass, field


class StepType(Enum):
    """Types of workflow steps"""
    HERO_GENERATION = "hero_generation"
    RESIZE = "resize"
    LOCALIZATION = "localization"
    CUSTOM = "custom"


class ExecutionStrategy(Enum):
    """How to execute steps"""
    SEQUENTIAL = "sequential"  # One at a time
    PARALLEL_BY_PRODUCT = "parallel_by_product"  # All products in parallel
    PARALLEL_BY_ASPECT_RATIO = "parallel_by_aspect_ratio"  # All aspect ratios in parallel
    PARALLEL_BY_MARKET = "parallel_by_market"  # All markets in parallel
    PARALLEL_ALL = "parallel_all"  # Everything in parallel


@dataclass(frozen=True)  # Immutable
class SubtaskDefinition:
    """Definition of a subtask within a step"""
    name: str
    order: int
    description: str = ""
    
    def format_name(self, **kwargs) -> str:
        """Format the subtask name with variables"""
        return self.name.format(**kwargs)


@dataclass(frozen=True)  # Immutable
class WorkflowStep:
    """Definition of a single workflow step"""
    id: str
    name: str
    step_type: StepType
    handler: str  # Name of the handler function in workflow_handlers.py
    execution_strategy: ExecutionStrategy
    depends_on: tuple[str, ...] = field(default_factory=tuple)  # IDs of steps this depends on
    subtasks: tuple[SubtaskDefinition, ...] = field(default_factory=tuple)
    enabled: bool = True
    description: str = ""
    
    def get_handler_name(self) -> str:
        """Get the full handler function name"""
        return f"handle_{self.handler}"


# ============================================================================
# WORKFLOW DEFINITION
# ============================================================================

# Define subtasks for each step type
HERO_SUBTASKS = (
    SubtaskDefinition(
        name="Initial Prompt Creation",
        order=1,
        description="Generate creative direction using AI"
    ),
    SubtaskDefinition(
        name="Create Background 1:1",
        order=2,
        description="Generate background image"
    ),
    SubtaskDefinition(
        name="Generate Product Image",
        order=3,
        description="Enhance product image with AI"
    ),
    SubtaskDefinition(
        name="Insert Product in Background",
        order=4,
        description="Compose final hero image"
    ),
)

RESIZE_SUBTASK_TEMPLATE = SubtaskDefinition(
    name="Resize to {aspect_ratio}",
    order=0,  # Will be calculated dynamically
    description="Resize hero image to {aspect_ratio}"
)

LOCALIZATION_SUBTASK_TEMPLATE = SubtaskDefinition(
    name="Localize {aspect_ratio} to {country}",
    order=0,  # Will be calculated dynamically
    description="Add localized text overlay for {country}"
)


# ============================================================================
# MAIN WORKFLOW CONFIGURATION
# ============================================================================

WORKFLOW_STEPS: tuple[WorkflowStep, ...] = (
    # Step 1: Generate Hero Images
    WorkflowStep(
        id="generate_heroes",
        name="Generate Hero Images",
        step_type=StepType.HERO_GENERATION,
        handler="generate_heroes",
        execution_strategy=ExecutionStrategy.PARALLEL_BY_PRODUCT,
        depends_on=(),
        subtasks=HERO_SUBTASKS,
        description="Generate base hero images for each product (1:1 ratio)"
    ),
    
    # Step 2: Resize Heroes
    WorkflowStep(
        id="resize_heroes",
        name="Resize to Aspect Ratios",
        step_type=StepType.RESIZE,
        handler="resize_heroes",
        execution_strategy=ExecutionStrategy.PARALLEL_BY_PRODUCT,
        depends_on=("generate_heroes",),
        subtasks=(RESIZE_SUBTASK_TEMPLATE,),
        description="Resize hero images to all target aspect ratios"
    ),
    
    # Step 3: Localize Images
    WorkflowStep(
        id="localize_images",
        name="Localize for Markets",
        step_type=StepType.LOCALIZATION,
        handler="localize_images",
        execution_strategy=ExecutionStrategy.PARALLEL_BY_PRODUCT,
        depends_on=("resize_heroes",),
        subtasks=(LOCALIZATION_SUBTASK_TEMPLATE,),
        description="Add localized text overlays for each target market"
    ),
)


# ============================================================================
# WORKFLOW CONFIGURATION
# ============================================================================

@dataclass(frozen=True)  # Immutable configuration
class WorkflowConfig:
    """Central workflow configuration"""
    
    # Workflow metadata
    workflow_name: str = "Campaign Generation Pipeline"
    workflow_version: str = "1.0.0"
    
    # Execution settings
    max_parallel_products: Optional[int] = None  # None = unlimited
    max_parallel_aspect_ratios: Optional[int] = None
    max_parallel_markets: Optional[int] = None
    
    # Retry settings
    max_retries: int = 3
    retry_delay_seconds: float = 2.0
    
    # Progress tracking
    enable_subtask_tracking: bool = True
    enable_progress_updates: bool = True
    progress_update_interval_seconds: float = 1.0
    
    # Output settings
    save_intermediate_files: bool = True
    intermediate_files_dir: str = "base_materials"
    
    def get_workflow_steps(self) -> tuple[WorkflowStep, ...]:
        """Get all enabled workflow steps"""
        return tuple(step for step in WORKFLOW_STEPS if step.enabled)
    
    def get_step_by_id(self, step_id: str) -> Optional[WorkflowStep]:
        """Get a workflow step by its ID"""
        for step in self.get_workflow_steps():
            if step.id == step_id:
                return step
        return None
    
    def get_step_dependencies(self, step_id: str) -> tuple[WorkflowStep, ...]:
        """Get all dependencies for a step"""
        step = self.get_step_by_id(step_id)
        if not step:
            return ()
        
        dependencies = []
        for dep_id in step.depends_on:
            dep_step = self.get_step_by_id(dep_id)
            if dep_step:
                dependencies.append(dep_step)
        return tuple(dependencies)
    
    def get_execution_order(self) -> tuple[WorkflowStep, ...]:
        """Get steps in execution order (topological sort)"""
        steps = self.get_workflow_steps()
        ordered = []
        processed = set()
        
        def add_step(step: WorkflowStep):
            if step.id in processed:
                return
            
            # Add dependencies first
            for dep_id in step.depends_on:
                dep_step = self.get_step_by_id(dep_id)
                if dep_step:
                    add_step(dep_step)
            
            ordered.append(step)
            processed.add(step.id)
        
        for step in steps:
            add_step(step)
        
        return tuple(ordered)
    
    def calculate_total_subtasks(self, campaign_data: Dict[str, Any]) -> int:
        """Calculate total number of subtasks for a campaign"""
        num_products = len(campaign_data.get('products', []))
        num_aspect_ratios = len(campaign_data.get('aspect_ratios', []))
        
        # Count countries from target markets
        num_countries = sum(
            len(market.get('countries', []))
            for market in campaign_data.get('target_markets', [])
        )
        
        total = 0
        
        for step in self.get_workflow_steps():
            if step.step_type == StepType.HERO_GENERATION:
                # Hero subtasks: num_products × len(hero_subtasks)
                total += num_products * len(step.subtasks)
            
            elif step.step_type == StepType.RESIZE:
                # Resize subtasks: num_products × num_aspect_ratios
                total += num_products * num_aspect_ratios
            
            elif step.step_type == StepType.LOCALIZATION:
                # Localization subtasks: num_products × num_aspect_ratios × num_countries
                total += num_products * num_aspect_ratios * num_countries
        
        return total
    
    def get_workflow_summary(self) -> Dict[str, Any]:
        """Get a summary of the workflow configuration"""
        steps = self.get_execution_order()
        
        return {
            "name": self.workflow_name,
            "version": self.workflow_version,
            "total_steps": len(steps),
            "steps": [
                {
                    "id": step.id,
                    "name": step.name,
                    "type": step.step_type.value,
                    "execution_strategy": step.execution_strategy.value,
                    "depends_on": list(step.depends_on),
                    "subtasks_count": len(step.subtasks),
                    "description": step.description
                }
                for step in steps
            ]
        }


# Default configuration instance
DEFAULT_CONFIG = WorkflowConfig()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_subtasks_for_step(
    step: WorkflowStep,
    product_name: str,
    campaign_data: Dict[str, Any],
    base_order: int = 0
) -> List[Dict[str, Any]]:
    """
    Generate subtask definitions for a specific step and product
    
    Args:
        step: Workflow step
        product_name: Name of the product
        campaign_data: Campaign data with aspect ratios, markets, etc.
        base_order: Starting order number for subtasks
        
    Returns:
        List of subtask definitions with formatted names and orders
    """
    subtasks = []
    current_order = base_order
    
    if step.step_type == StepType.HERO_GENERATION:
        # Hero subtasks are static
        for subtask_def in step.subtasks:
            subtasks.append({
                "name": subtask_def.name,
                "order": current_order + subtask_def.order,
                "description": subtask_def.description
            })
    
    elif step.step_type == StepType.RESIZE:
        # Generate one subtask per aspect ratio
        for idx, aspect_ratio in enumerate(campaign_data.get('aspect_ratios', [])):
            template = step.subtasks[0]
            subtasks.append({
                "name": template.format_name(aspect_ratio=aspect_ratio),
                "order": current_order + idx + 1,
                "description": template.description.format(aspect_ratio=aspect_ratio)
            })
    
    elif step.step_type == StepType.LOCALIZATION:
        # Generate one subtask per aspect_ratio × country
        template = step.subtasks[0]
        order = current_order + 1
        
        for aspect_ratio in campaign_data.get('aspect_ratios', []):
            for market in campaign_data.get('target_markets', []):
                for country in market.get('countries', []):
                    subtasks.append({
                        "name": template.format_name(
                            aspect_ratio=aspect_ratio,
                            country=country
                        ),
                        "order": order,
                        "description": template.description.format(
                            aspect_ratio=aspect_ratio,
                            country=country
                        )
                    })
                    order += 1
    
    return subtasks


def calculate_base_order_for_step(
    step: WorkflowStep,
    campaign_data: Dict[str, Any],
    config: WorkflowConfig = DEFAULT_CONFIG
) -> int:
    """
    Calculate the starting order number for a step's subtasks
    
    Args:
        step: Workflow step
        campaign_data: Campaign data
        config: Workflow configuration
        
    Returns:
        Starting order number
    """
    base_order = 0
    steps = config.get_execution_order()
    
    for s in steps:
        if s.id == step.id:
            break
        
        # Add subtasks from previous steps
        if s.step_type == StepType.HERO_GENERATION:
            base_order += len(s.subtasks)
        elif s.step_type == StepType.RESIZE:
            base_order += len(campaign_data.get('aspect_ratios', []))
        elif s.step_type == StepType.LOCALIZATION:
            num_countries = sum(
                len(m.get('countries', []))
                for m in campaign_data.get('target_markets', [])
            )
            base_order += len(campaign_data.get('aspect_ratios', [])) * num_countries
    
    return base_order
