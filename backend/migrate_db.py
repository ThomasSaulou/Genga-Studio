"""
Database Migration Script

Adds validation fields to the Subtask table.
"""

from database import engine, Base
from sqlalchemy import text

def migrate():
    """Add validation columns to subtasks table"""
    
    with engine.connect() as conn:
        # Check if columns already exist
        result = conn.execute(text("PRAGMA table_info(subtasks)"))
        columns = [row[1] for row in result]
        
        if 'brand_compliance' not in columns:
            print("Adding validation columns to subtasks table...")
            
            # Add new columns
            conn.execute(text("ALTER TABLE subtasks ADD COLUMN brand_compliance VARCHAR"))
            conn.execute(text("ALTER TABLE subtasks ADD COLUMN brand_compliance_comment TEXT"))
            conn.execute(text("ALTER TABLE subtasks ADD COLUMN legal_content_check VARCHAR"))
            conn.execute(text("ALTER TABLE subtasks ADD COLUMN legal_content_check_comment TEXT"))
            
            conn.commit()
            print("✅ Migration completed!")
        else:
            print("✅ Validation columns already exist, no migration needed.")

if __name__ == "__main__":
    migrate()

