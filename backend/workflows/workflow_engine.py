"""
Workflow Engine

This module executes workflows defined in workflow_config.py.
It handles step execution, dependency management, parallelization, and error handling.

Python Best Practices Applied:
- Protocol for type-safe handler registration
- Context manager for database sessions
- Dependency injection for testability
- Immutable data structures where possible
- Proper error handling with context
- Type hints throughout
"""

import asyncio
from typing import Dict, Any, List, Optional, Protocol, runtime_checkable
from pathlib import Path
from datetime import datetime
from collections import defaultdict

from workflows.workflow_config import (
    WorkflowConfig,
    WorkflowStep,
    ExecutionStrategy,
    get_subtasks_for_step,
    calculate_base_order_for_step,
    DEFAULT_CONFIG
)
from database import SessionLocal, Campaign, Job, Subtask, SubtaskStatusEnum
from utils.job_manager import update_job_progress, complete_job, fail_job


# ============================================================================
# PROTOCOLS (Type-safe interfaces)
# ============================================================================

@runtime_checkable
class WorkflowHandler(Protocol):
    """Protocol for workflow step handlers"""
    
    async def __call__(
        self,
        step: WorkflowStep,
        product: Dict[str, Any],
        context: 'WorkflowContext'
    ) -> Any:
        """Handle a workflow step for a single product"""
        ...


# ============================================================================
# CONTEXT CLASSES
# ============================================================================

class WorkflowContext:
    """
    Context object passed through workflow execution.
    
    Follows the context pattern - holds state and provides
    convenient access to workflow data and results.
    """
    
    def __init__(
        self,
        job_id: str,
        campaign_data: Dict[str, Any],
        config: WorkflowConfig = DEFAULT_CONFIG
    ):
        self.job_id = job_id
        self.campaign_data = campaign_data
        self.config = config
        self._results: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self._errors: List[str] = []
        self._start_time = datetime.now()
        
        # Setup directories
        self._setup_directories()
    
    def _setup_directories(self) -> None:
        """Setup output directories"""
        storage_dir = Path(__file__).resolve().parent.parent / "storage"
        outputs_dir = storage_dir / "outputs"
        self.campaign_dir = outputs_dir / self.campaign_data['id']
        self.heroes_dir = self.campaign_dir / "heroes"
        self.resized_dir = self.campaign_dir / "resized"
        self.localized_dir = self.campaign_dir / "localized"
        self.base_materials_dir = self.campaign_dir / self.config.intermediate_files_dir
        
        # Create directories
        for directory in [
            self.heroes_dir,
            self.resized_dir,
            self.localized_dir,
            self.base_materials_dir
        ]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def add_result(self, step_id: str, product_name: str, result: Any) -> None:
        """Add a result for a step and product"""
        self._results[step_id][product_name] = result
    
    def get_result(self, step_id: str, product_name: str) -> Optional[Any]:
        """Get a result for a step and product"""
        return self._results.get(step_id, {}).get(product_name)
    
    def get_all_results(self, step_id: str) -> Dict[str, Any]:
        """Get all results for a step"""
        return dict(self._results.get(step_id, {}))
    
    def add_error(self, error: str) -> None:
        """Add an error to the context"""
        self._errors.append(error)
    
    @property
    def errors(self) -> List[str]:
        """Get all errors"""
        return list(self._errors)
    
    @property
    def has_errors(self) -> bool:
        """Check if there are any errors"""
        return len(self._errors) > 0
    
    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds"""
        return (datetime.now() - self._start_time).total_seconds()


# ============================================================================
# WORKFLOW ENGINE
# ============================================================================

class WorkflowEngine:
    """
    Engine that executes workflows.
    
    Uses dependency injection for testability and follows
    the single responsibility principle.
    """
    
    def __init__(self, config: WorkflowConfig = DEFAULT_CONFIG):
        self.config = config
        self._handlers: Dict[str, WorkflowHandler] = {}
    
    def register_handler(self, name: str, handler: WorkflowHandler) -> None:
        """
        Register a step handler
        
        Args:
            name: Handler name (e.g., "handle_generate_heroes")
            handler: Callable that implements WorkflowHandler protocol
            
        Raises:
            TypeError: If handler doesn't match WorkflowHandler protocol
        """
        if not isinstance(handler, WorkflowHandler):
            raise TypeError(f"Handler {name} must implement WorkflowHandler protocol")
        self._handlers[name] = handler
    
    async def execute_workflow(self, job_id: str) -> Dict[str, Any]:
        """
        Execute the complete workflow for a campaign
        
        Args:
            job_id: Campaign job ID
            
        Returns:
            Dictionary with execution results
            
        Raises:
            ValueError: If campaign not found
            RuntimeError: If workflow execution fails
        """
        # Load campaign data
        campaign_data = await self._load_campaign_data(job_id)
        if not campaign_data:
            raise ValueError(f"Campaign not found for job_id: {job_id}")
        
        # Create workflow context
        context = WorkflowContext(job_id, campaign_data, self.config)
        
        try:
            # Print workflow info
            self._print_workflow_header(campaign_data)
            
            # Update job status
            update_job_progress(job_id, 0, "Initializing workflow...", 0)
            
            # Create all subtasks upfront
            await self._create_all_subtasks(context)
            
            # Execute workflow steps
            await self._execute_steps(context)
            
            # Finalize workflow
            return await self._finalize_workflow(context)
        
        except Exception as e:
            error_msg = f"Workflow execution failed: {str(e)}"
            context.add_error(error_msg)
            fail_job(job_id, error_msg)
            raise RuntimeError(error_msg) from e
    
    async def _execute_steps(self, context: WorkflowContext) -> None:
        """Execute all workflow steps in order"""
        steps = self.config.get_execution_order()
        
        for step_idx, step in enumerate(steps, 1):
            print(f"\n{'='*80}")
            print(f"📍 Step {step_idx}/{len(steps)}: {step.name}")
            print(f"{'='*80}")
            
            try:
                await self._execute_step(step, context)
                
                # Update progress
                progress = int((step_idx / len(steps)) * 90)  # 0-90%, leave 10% for finalization
                update_job_progress(
                    context.job_id,
                    progress,
                    f"Completed: {step.name}",
                    0
                )
            
            except Exception as e:
                error_msg = f"Error in step '{step.name}': {str(e)}"
                print(f"❌ {error_msg}")
                context.add_error(error_msg)
                # Continue to next step to collect all errors
    
    async def _execute_step(self, step: WorkflowStep, context: WorkflowContext) -> None:
        """Execute a single workflow step"""
        
        # Get handler
        handler_name = step.get_handler_name()
        if handler_name not in self._handlers:
            raise ValueError(f"Handler '{handler_name}' not registered for step '{step.id}'")
        
        handler = self._handlers[handler_name]
        
        # Execute based on strategy
        if step.execution_strategy == ExecutionStrategy.PARALLEL_BY_PRODUCT:
            await self._execute_parallel_by_product(step, handler, context)
        elif step.execution_strategy == ExecutionStrategy.SEQUENTIAL:
            await self._execute_sequential(step, handler, context)
        else:
            raise NotImplementedError(
                f"Execution strategy '{step.execution_strategy}' not implemented"
            )
    
    async def _execute_parallel_by_product(
        self,
        step: WorkflowStep,
        handler: WorkflowHandler,
        context: WorkflowContext
    ) -> None:
        """Execute a step in parallel for all products"""
        products = context.campaign_data['products']
        
        print(f"🚀 Processing {len(products)} products in parallel...")
        
        # Create tasks for all products
        tasks = [
            (product['name'], handler(step, product, context))
            for product in products
        ]
        
        # Execute all tasks in parallel
        results = await asyncio.gather(
            *[task for _, task in tasks],
            return_exceptions=True
        )
        
        # Process results
        for (product_name, _), result in zip(tasks, results):
            if isinstance(result, Exception):
                error_msg = f"Error processing product '{product_name}': {str(result)}"
                print(f"  ❌ {error_msg}")
                context.add_error(error_msg)
            else:
                context.add_result(step.id, product_name, result)
                print(f"  ✅ Completed product: {product_name}")
    
    async def _execute_sequential(
        self,
        step: WorkflowStep,
        handler: WorkflowHandler,
        context: WorkflowContext
    ) -> None:
        """Execute a step sequentially for all products"""
        products = context.campaign_data['products']
        
        print(f"🔄 Processing {len(products)} products sequentially...")
        
        for product in products:
            product_name = product['name']
            try:
                result = await handler(step, product, context)
                context.add_result(step.id, product_name, result)
                print(f"  ✅ Completed product: {product_name}")
            
            except Exception as e:
                error_msg = f"Error processing product '{product_name}': {str(e)}"
                print(f"  ❌ {error_msg}")
                context.add_error(error_msg)
    
    async def _create_all_subtasks(self, context: WorkflowContext) -> None:
        """Create all subtasks for all products upfront"""
        print("\n📋 Creating all subtasks for tracking...")
        
        steps = self.config.get_workflow_steps()
        
        for product in context.campaign_data['products']:
            product_name = product['name']
            
            try:
                for step in steps:
                    # Calculate base order for this step
                    base_order = calculate_base_order_for_step(
                        step,
                        context.campaign_data,
                        self.config
                    )
                    
                    # Get subtasks for this step and product
                    subtasks = get_subtasks_for_step(
                        step,
                        product_name,
                        context.campaign_data,
                        base_order
                    )
                    
                    # Create subtasks in database
                    await self._create_subtasks_in_db(
                        context.job_id,
                        product_name,
                        subtasks
                    )
                
                print(f"  ✅ Created subtasks for {product_name}")
            
            except Exception as e:
                print(f"  ⚠️ Error creating subtasks for {product_name}: {str(e)}")
        
        print("✅ All subtasks created!\n")
    
    async def _create_subtasks_in_db(
        self,
        job_id: str,
        product_name: str,
        subtasks: List[Dict[str, Any]]
    ) -> None:
        """Create subtasks in database"""
        # Run in thread pool to avoid blocking
        await asyncio.to_thread(
            self._create_subtasks_sync,
            job_id,
            product_name,
            subtasks
        )
    
    @staticmethod
    def _create_subtasks_sync(
        job_id: str,
        product_name: str,
        subtasks: List[Dict[str, Any]]
    ) -> None:
        """Synchronous subtask creation (runs in thread pool)"""
        db = SessionLocal()
        
        try:
            for subtask_def in subtasks:
                subtask = Subtask(
                    job_id=job_id,
                    product_name=product_name,
                    task_name=subtask_def['name'],
                    task_order=subtask_def['order'],
                    status=SubtaskStatusEnum.PENDING
                )
                db.add(subtask)
            
            db.commit()
        
        except Exception:
            db.rollback()
            raise
        
        finally:
            db.close()
    
    async def _load_campaign_data(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Load campaign data from database"""
        # Run in thread pool to avoid blocking
        return await asyncio.to_thread(self._load_campaign_data_sync, job_id)
    
    @staticmethod
    def _load_campaign_data_sync(job_id: str) -> Optional[Dict[str, Any]]:
        """Synchronous campaign data loading (runs in thread pool)"""
        db = SessionLocal()
        
        try:
            campaign = db.query(Campaign).filter(Campaign.id == job_id).first()
            
            if not campaign:
                return None
            
            job = db.query(Job).filter(Job.job_id == job_id).first()
            
            return {
                "id": campaign.id,
                "campaign_name": campaign.campaign_name,
                "products": campaign.products,
                "target_markets": campaign.target_markets,
                "target_audience": campaign.target_audience,
                "campaign_message": campaign.campaign_message,
                "brand_guidelines": campaign.brand_guidelines,
                "aspect_ratios": campaign.aspect_ratios,
                "additional_information": campaign.additional_information,
                "total_creatives": job.total_creatives if job else 0
            }
        
        finally:
            db.close()
    
    def _print_workflow_header(self, campaign_data: Dict[str, Any]) -> None:
        """Print workflow execution header"""
        print(f"\n{'='*80}")
        print(f"🚀 Executing Workflow: {self.config.workflow_name}")
        print(f"{'='*80}")
        print(f"📦 Campaign: {campaign_data['campaign_name']}")
        print(f"📦 Products: {len(campaign_data['products'])}")
        print(f"🌍 Markets: {len(campaign_data['target_markets'])}")
        print(f"📐 Aspect Ratios: {len(campaign_data['aspect_ratios'])}")
        print(f"🎯 Total Creatives: {campaign_data['total_creatives']}")
        
        # Print workflow steps
        steps = self.config.get_execution_order()
        print(f"\n📋 Workflow Steps ({len(steps)}):")
        for idx, step in enumerate(steps, 1):
            print(f"  {idx}. {step.name} ({step.execution_strategy.value})")
        
        print(f"{'='*80}\n")
    
    async def _finalize_workflow(self, context: WorkflowContext) -> Dict[str, Any]:
        """Finalize workflow execution"""
        print("\n" + "=" * 80)
        print("🏁 Finalizing Workflow")
        print("=" * 80)
        
        # Collect all outputs
        outputs = self._collect_outputs(context)
        
        # Print summary
        elapsed = context.get_elapsed_time()
        print(f"✅ Workflow completed in {elapsed:.2f} seconds")
        print(f"   Generated {len([o for o in outputs if o['type'] == 'hero'])} hero images")
        print(f"   Generated {len([o for o in outputs if o['type'] == 'resized'])} resized images")
        print(f"   Generated {len([o for o in outputs if o['type'] == 'localized'])} localized images")
        
        if context.has_errors:
            print(f"⚠️  {len(context.errors)} errors occurred")
            for error in context.errors[:5]:  # Show first 5 errors
                print(f"     - {error}")
        
        print("=" * 80 + "\n")
        
        # Update job status
        complete_job(context.job_id, outputs)
        
        status_msg = (
            f"⚠️ Workflow completed with {len(context.errors)} errors"
            if context.has_errors
            else "✅ Workflow completed successfully"
        )
        print(status_msg)
        
        return {
            "status": "completed_with_errors" if context.has_errors else "completed",
            "outputs": outputs,
            "errors": context.errors,
            "elapsed_seconds": elapsed
        }
    
    @staticmethod
    def _collect_outputs(context: WorkflowContext) -> List[Dict[str, Any]]:
        """Collect all outputs from workflow execution"""
        outputs = []
        
        # Heroes
        for product_name, heroes in context.get_all_results("generate_heroes").items():
            if heroes:
                for hero in heroes:
                    outputs.append({
                        "type": "hero",
                        "path": hero['path'],
                        "product": product_name
                    })
        
        # Resized
        for product_name, resized_list in context.get_all_results("resize_heroes").items():
            if resized_list:
                for resized in resized_list:
                    outputs.append({
                        "type": "resized",
                        "path": resized['path'],
                        "product": product_name,
                        "aspect_ratio": resized['aspect_ratio']
                    })
        
        # Localized
        for product_name, localized_list in context.get_all_results("localize_images").items():
            if localized_list:
                for localized in localized_list:
                    outputs.append({
                        "type": "localized",
                        "path": localized['path'],
                        "product": product_name,
                        "country": localized.get('country', 'unknown')
                    })
        
        return outputs
