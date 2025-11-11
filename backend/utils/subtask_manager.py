"""
Subtask Management Utilities

Manages subtasks for hero generation process
"""
from datetime import datetime
from typing import List, Dict, Any
from database import SessionLocal, Subtask, SubtaskStatusEnum

# Define subtask types for hero generation
HERO_SUBTASKS = [
    {"name": "Initial Prompt Creation", "order": 1},
    {"name": "Create Background 1:1", "order": 2},
    {"name": "Generate Product Image", "order": 3},
    {"name": "Insert Product in Background", "order": 4}
]

# Define subtask for resize flow (one per aspect ratio)
RESIZE_SUBTASK_TEMPLATE = {"name": "Resize to {aspect_ratio}"}

# Starting order for resize tasks (after hero tasks)
RESIZE_TASK_START_ORDER = len(HERO_SUBTASKS) + 1  # Starts at 5

# Define subtask templates for localization flow
LOCALIZATION_SUBTASK_TEMPLATE = {"name": "Localize {aspect_ratio} to {country}"}

def create_subtasks_for_product(job_id: str, product_name: str) -> List[int]:
    """
    Create all subtasks for a product's hero generation
    
    Args:
        job_id: Campaign job ID
        product_name: Name of the product
        
    Returns:
        List of created subtask IDs
    """
    print(f"🔧 Creating subtasks for job_id={job_id}, product={product_name}")
    db = SessionLocal()
    subtask_ids = []
    
    try:
        for subtask_def in HERO_SUBTASKS:
            print(f"  - Creating subtask: {subtask_def['name']}")
            subtask = Subtask(
                job_id=job_id,
                product_name=product_name,
                task_name=subtask_def["name"],
                task_order=subtask_def["order"],
                status=SubtaskStatusEnum.PENDING
            )
            db.add(subtask)
            db.flush()  # Get the ID
            subtask_ids.append(subtask.id)
            print(f"    ✓ Created with ID: {subtask.id}")
        
        db.commit()
        print(f"✅ Created {len(subtask_ids)} subtasks for product: {product_name}")
        return subtask_ids
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating subtasks for {product_name}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


def create_resize_subtasks_for_product(
    job_id: str,
    product_name: str,
    aspect_ratios: List[str]
) -> List[int]:
    """
    Create resize subtasks for a product across all aspect ratios
    
    Args:
        job_id: Campaign job ID
        product_name: Name of the product
        aspect_ratios: List of aspect ratios to resize to (e.g., ["1:1", "9:16", "4:5"])
        
    Returns:
        List of created subtask IDs
    """
    print(f"🔧 Creating resize subtasks for job_id={job_id}, product={product_name}")
    print(f"   Aspect ratios: {aspect_ratios}")
    db = SessionLocal()
    subtask_ids = []
    
    try:
        for order, aspect_ratio in enumerate(aspect_ratios, start=RESIZE_TASK_START_ORDER):
            task_name = RESIZE_SUBTASK_TEMPLATE["name"].format(aspect_ratio=aspect_ratio)
            print(f"  - Creating subtask: {task_name}")
            
            subtask = Subtask(
                job_id=job_id,
                product_name=product_name,
                task_name=task_name,
                task_order=order,
                status=SubtaskStatusEnum.PENDING
            )
            db.add(subtask)
            db.flush()  # Get the ID
            subtask_ids.append(subtask.id)
            print(f"    ✓ Created with ID: {subtask.id}")
        
        db.commit()
        print(f"✅ Created {len(subtask_ids)} resize subtasks for product: {product_name}")
        return subtask_ids
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating resize subtasks for {product_name}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


def create_localization_subtasks_for_product(
    job_id: str,
    product_name: str,
    target_markets: List[Dict[str, Any]],
    aspect_ratios: List[str]
) -> List[int]:
    """
    Create localization subtasks for a product
    
    Creates one subtask per aspect_ratio × country combination
    
    Args:
        job_id: Campaign job ID
        product_name: Name of the product
        target_markets: List of target markets with countries
        aspect_ratios: List of aspect ratios
        
    Returns:
        List of created subtask IDs
    """
    # Get all countries from target markets
    all_countries = []
    for market in target_markets:
        all_countries.extend(market.get('countries', []))
    
    print(f"🔧 Creating localization subtasks for job_id={job_id}, product={product_name}")
    print(f"   Countries: {all_countries}")
    print(f"   Aspect ratios: {aspect_ratios}")
    
    db = SessionLocal()
    subtask_ids = []
    
    try:
        # Calculate starting order (after hero + resize tasks)
        num_resize_tasks = len(aspect_ratios)
        localization_start_order = RESIZE_TASK_START_ORDER + num_resize_tasks
        
        current_order = localization_start_order
        
        # Create localization tasks (one per aspect_ratio × country)
        for aspect_ratio in aspect_ratios:
            for country in all_countries:
                task_name = LOCALIZATION_SUBTASK_TEMPLATE["name"].format(
                    aspect_ratio=aspect_ratio,
                    country=country
                )
                print(f"  - Creating subtask: {task_name}")
                
                subtask = Subtask(
                    job_id=job_id,
                    product_name=product_name,
                    task_name=task_name,
                    task_order=current_order,
                    status=SubtaskStatusEnum.PENDING
                )
                db.add(subtask)
                db.flush()
                subtask_ids.append(subtask.id)
                print(f"    ✓ Created with ID: {subtask.id}")
                current_order += 1
        
        db.commit()
        print(f"✅ Created {len(subtask_ids)} localization subtasks for product: {product_name}")
        return subtask_ids
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating localization subtasks for {product_name}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


def update_subtask_validation(
    job_id: str,
    product_name: str,
    aspect_ratio: str,
    country: str,
    brand_compliance: str,
    brand_compliance_comment: str,
    legal_content_check: str,
    legal_content_check_comment: str
):
    """
    Update validation fields for a localization subtask
    
    Args:
        job_id: Campaign job ID
        product_name: Product name
        aspect_ratio: Aspect ratio
        country: Country
        brand_compliance: "good" or "bad"
        brand_compliance_comment: Comment about brand compliance
        legal_content_check: "good" or "bad"
        legal_content_check_comment: Comment about legal content
    """
    db = SessionLocal()
    
    try:
        # Find the localization subtask
        task_name = LOCALIZATION_SUBTASK_TEMPLATE["name"].format(
            aspect_ratio=aspect_ratio,
            country=country
        )
        
        subtask = db.query(Subtask).filter(
            Subtask.job_id == job_id,
            Subtask.product_name == product_name,
            Subtask.task_name == task_name
        ).first()
        
        if not subtask:
            print(f"⚠️ Localization subtask not found for {product_name} {aspect_ratio} {country}")
            return
        
        # Update validation fields
        subtask.brand_compliance = brand_compliance
        subtask.brand_compliance_comment = brand_compliance_comment
        subtask.legal_content_check = legal_content_check
        subtask.legal_content_check_comment = legal_content_check_comment
        subtask.updated_at = datetime.now()
        
        db.commit()
        
        brand_emoji = "✅" if brand_compliance == "good" else "⚠️"
        legal_emoji = "✅" if legal_content_check == "good" else "⚠️"
        print(f"Validation updated for subtask {subtask.id}: Brand {brand_emoji} Legal {legal_emoji}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating subtask validation: {str(e)}")
        raise
    finally:
        db.close()


def update_subtask_status(
    subtask_id: int,
    status: SubtaskStatusEnum,
    result_path: str = None,
    error: str = None
):
    """
    Update subtask status
    
    Args:
        subtask_id: Subtask ID
        status: New status
        result_path: Path to generated image (if completed)
        error: Error message (if failed)
    """
    db = SessionLocal()
    
    try:
        subtask = db.query(Subtask).filter(Subtask.id == subtask_id).first()
        
        if not subtask:
            print(f"⚠️ Subtask {subtask_id} not found")
            return
        
        now = datetime.now()
        subtask.status = status
        subtask.updated_at = now
        
        # Track start time when processing begins
        if status == SubtaskStatusEnum.PROCESSING and not subtask.started_at:
            subtask.started_at = now
        
        if result_path:
            subtask.result_path = result_path
        
        if error:
            subtask.error = error
        
        # Calculate duration when task completes or fails
        if status == SubtaskStatusEnum.COMPLETED or status == SubtaskStatusEnum.FAILED:
            subtask.completed_at = now
            if subtask.started_at:
                duration = (now - subtask.started_at).total_seconds()
                subtask.duration_seconds = round(duration, 2)
        
        db.commit()
        
        status_emoji = "✅" if status == SubtaskStatusEnum.COMPLETED else "⏳" if status == SubtaskStatusEnum.PROCESSING else "❌"
        duration_str = f" ({subtask.duration_seconds}s)" if subtask.duration_seconds else ""
        print(f"{status_emoji} Subtask {subtask_id} ({subtask.task_name}): {status.value}{duration_str}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating subtask: {str(e)}")
        raise
    finally:
        db.close()


def get_subtasks_by_job(job_id: str) -> List[Dict[str, Any]]:
    """
    Get all subtasks for a job, grouped by product
    
    Args:
        job_id: Campaign job ID
        
    Returns:
        List of subtasks with their details
    """
    db = SessionLocal()
    
    try:
        subtasks = db.query(Subtask).filter(
            Subtask.job_id == job_id
        ).order_by(
            Subtask.product_name,
            Subtask.task_order
        ).all()
        
        result = []
        for subtask in subtasks:
            subtask_data = {
                "id": subtask.id,
                "product_name": subtask.product_name,
                "task_name": subtask.task_name,
                "task_order": subtask.task_order,
                "status": subtask.status.value,
                "result_path": subtask.result_path,
                "error": subtask.error,
                "created_at": subtask.created_at.isoformat() if subtask.created_at else None,
                "updated_at": subtask.updated_at.isoformat() if subtask.updated_at else None,
                "started_at": subtask.started_at.isoformat() if subtask.started_at else None,
                "completed_at": subtask.completed_at.isoformat() if subtask.completed_at else None,
                "duration_seconds": subtask.duration_seconds
            }
            
            # Add validation fields if present
            if subtask.brand_compliance or subtask.legal_content_check:
                subtask_data["validation"] = {
                    "brand_compliance": subtask.brand_compliance,
                    "brand_compliance_comment": subtask.brand_compliance_comment,
                    "legal_content_check": subtask.legal_content_check,
                    "legal_content_check_comment": subtask.legal_content_check_comment
                }
            
            result.append(subtask_data)
        
        return result
        
    finally:
        db.close()


def get_subtasks_by_product(job_id: str, product_name: str) -> List[Dict[str, Any]]:
    """
    Get all subtasks for a specific product
    
    Args:
        job_id: Campaign job ID
        product_name: Name of the product
        
    Returns:
        List of subtasks for the product
    """
    db = SessionLocal()
    
    try:
        subtasks = db.query(Subtask).filter(
            Subtask.job_id == job_id,
            Subtask.product_name == product_name
        ).order_by(Subtask.task_order).all()
        
        result = []
        for subtask in subtasks:
            subtask_data = {
                "id": subtask.id,
                "task_name": subtask.task_name,
                "task_order": subtask.task_order,
                "status": subtask.status.value,
                "result_path": subtask.result_path,
                "error": subtask.error,
                "created_at": subtask.created_at.isoformat() if subtask.created_at else None,
                "updated_at": subtask.updated_at.isoformat() if subtask.updated_at else None,
                "started_at": subtask.started_at.isoformat() if subtask.started_at else None,
                "completed_at": subtask.completed_at.isoformat() if subtask.completed_at else None,
                "duration_seconds": subtask.duration_seconds
            }
            
            # Add validation fields if present
            if subtask.brand_compliance or subtask.legal_content_check:
                subtask_data["validation"] = {
                    "brand_compliance": subtask.brand_compliance,
                    "brand_compliance_comment": subtask.brand_compliance_comment,
                    "legal_content_check": subtask.legal_content_check,
                    "legal_content_check_comment": subtask.legal_content_check_comment
                }
            
            result.append(subtask_data)
        
        return result
        
    finally:
        db.close()

