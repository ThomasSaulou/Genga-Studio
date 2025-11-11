from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, JSON, Enum as SQLEnum, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum

Base = declarative_base()

class JobStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class SubtaskStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Campaign(Base):
    """Store complete campaign data"""
    __tablename__ = "campaigns"
    
    id = Column(String, primary_key=True)  # Same as job_id
    campaign_name = Column(String, nullable=False)
    
    # Campaign data (stored as JSON)
    products = Column(JSON, nullable=False)
    target_markets = Column(JSON, nullable=False)
    target_audience = Column(JSON, nullable=False)
    campaign_message = Column(Text, nullable=False)
    brand_guidelines = Column(JSON, nullable=False)
    aspect_ratios = Column(JSON, nullable=False)
    additional_information = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationship
    job = relationship("Job", back_populates="campaign", uselist=False)

class Job(Base):
    """Track job processing status"""
    __tablename__ = "jobs"
    
    job_id = Column(String, primary_key=True)
    campaign_id = Column(String, ForeignKey('campaigns.id'), nullable=False)
    campaign_name = Column(String, nullable=False)
    status = Column(SQLEnum(JobStatusEnum), default=JobStatusEnum.PENDING)
    progress = Column(Integer, default=0)
    total_creatives = Column(Integer, nullable=False)
    completed_creatives = Column(Integer, default=0)
    current_task = Column(String, nullable=True)
    outputs = Column(JSON, default=list)
    error = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationship
    campaign = relationship("Campaign", back_populates="job")
    subtasks = relationship("Subtask", back_populates="job", cascade="all, delete-orphan")

class Subtask(Base):
    """Track individual subtasks for hero generation"""
    __tablename__ = "subtasks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey('jobs.job_id'), nullable=False)
    product_name = Column(String, nullable=False)
    task_name = Column(String, nullable=False)  # e.g., "Create Background", "Generate Product Image"
    task_order = Column(Integer, nullable=False)  # Order of execution
    status = Column(SQLEnum(SubtaskStatusEnum), default=SubtaskStatusEnum.PENDING)
    result_path = Column(String, nullable=True)  # Path to the generated image
    error = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    started_at = Column(DateTime, nullable=True)  # When task actually started processing
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)  # Task duration in seconds
    
    # Validation fields (for localized images only)
    brand_compliance = Column(String, nullable=True)  # "good", "bad"
    brand_compliance_comment = Column(Text, nullable=True)
    legal_content_check = Column(String, nullable=True)  # "good", "bad"
    legal_content_check_comment = Column(Text, nullable=True)
    
    # Relationship
    job = relationship("Job", back_populates="subtasks")

# Create engine (SQLite file in storage folder)
import os
from pathlib import Path

# Get the directory where this file is located
BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"

# Create storage directory if it doesn't exist
STORAGE_DIR.mkdir(exist_ok=True)

# Database path
DB_PATH = STORAGE_DIR / "campaigns.db"

engine = create_engine(f'sqlite:///{DB_PATH}', echo=False)

# Create tables
Base.metadata.create_all(engine)

# Session factory
SessionLocal = sessionmaker(bind=engine)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

