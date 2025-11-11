"""
Pytest configuration and shared fixtures
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, Campaign, Job
from models import (
    CampaignData, Product, TargetMarket, TargetAudience,
    BrandGuidelines
)
import uuid


@pytest.fixture(scope="function")
def temp_storage_dir():
    """Create a temporary storage directory for tests"""
    temp_dir = tempfile.mkdtemp()
    storage_path = Path(temp_dir) / "storage"
    storage_path.mkdir(exist_ok=True)
    
    # Create subdirectories
    (storage_path / "inputs" / "products").mkdir(parents=True, exist_ok=True)
    (storage_path / "inputs" / "logos").mkdir(parents=True, exist_ok=True)
    (storage_path / "outputs").mkdir(parents=True, exist_ok=True)
    
    yield storage_path
    
    # Cleanup
    shutil.rmtree(temp_dir)


@pytest.fixture(scope="function")
def test_db():
    """Create a test database in memory"""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    
    yield SessionLocal
    
    # Cleanup
    Base.metadata.drop_all(engine)


@pytest.fixture
def sample_campaign_data():
    """Sample campaign data for testing"""
    return CampaignData(
        campaign_name="Test Campaign",
        products=[
            Product(name="Product A", image="inputs/products/product_a.png"),
            Product(name="Product B", image="inputs/products/product_b.png")
        ],
        target_markets=[
            TargetMarket(region="Europe", countries=["France", "Germany"]),
            TargetMarket(region="Asia", countries=["Japan"])
        ],
        target_audience=TargetAudience(
            age="25-45",
            profile="Tech-savvy professionals",
            interests="Technology, Innovation"
        ),
        campaign_message="Innovative products for modern life",
        brand_guidelines=BrandGuidelines(
            primary_color="#FF5733",
            secondary_color="#33FF57",
            logo_placement="top-right",
            logo_path="inputs/logos/logo.png"
        ),
        aspect_ratios=["1:1", "9:16", "4:5"],
        additional_information="Focus on sustainability"
    )


@pytest.fixture
def sample_product():
    """Sample product for testing"""
    return Product(
        name="Test Product",
        image="inputs/products/test_product.png"
    )


@pytest.fixture
def sample_target_market():
    """Sample target market for testing"""
    return TargetMarket(
        region="Europe",
        countries=["France", "Germany", "Spain"]
    )


@pytest.fixture
def mock_image_base64():
    """Mock base64 encoded image (1x1 red pixel PNG)"""
    return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="


@pytest.fixture
def create_test_image(temp_storage_dir):
    """Factory fixture to create test images"""
    def _create_image(relative_path: str, content: bytes = b"fake_image_data"):
        full_path = temp_storage_dir / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_bytes(content)
        return full_path
    return _create_image


@pytest.fixture
def db_session(test_db):
    """Create a database session for testing"""
    session = test_db()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def sample_job_id():
    """Generate a sample job ID"""
    return str(uuid.uuid4())


@pytest.fixture
def create_test_campaign(db_session, sample_campaign_data, sample_job_id):
    """Factory fixture to create a test campaign in the database"""
    def _create_campaign(campaign_data=None, job_id=None):
        if campaign_data is None:
            campaign_data = sample_campaign_data
        if job_id is None:
            job_id = sample_job_id
            
        campaign = Campaign(
            id=job_id,
            campaign_name=campaign_data.campaign_name,
            products=[p.dict() for p in campaign_data.products],
            target_markets=[m.dict() for m in campaign_data.target_markets],
            target_audience=campaign_data.target_audience.dict(),
            campaign_message=campaign_data.campaign_message,
            brand_guidelines=campaign_data.brand_guidelines.dict(),
            aspect_ratios=campaign_data.aspect_ratios,
            additional_information=campaign_data.additional_information
        )
        db_session.add(campaign)
        db_session.commit()
        return campaign
    
    return _create_campaign


@pytest.fixture
def create_test_job(db_session, sample_job_id):
    """Factory fixture to create a test job in the database"""
    def _create_job(job_id=None, campaign_id=None, total_creatives=6):
        if job_id is None:
            job_id = sample_job_id
        if campaign_id is None:
            campaign_id = job_id
            
        from database import JobStatusEnum
        job = Job(
            job_id=job_id,
            campaign_id=campaign_id,
            campaign_name="Test Campaign",
            status=JobStatusEnum.PENDING,
            total_creatives=total_creatives,
            progress=0,
            completed_creatives=0,
            outputs=[]
        )
        db_session.add(job)
        db_session.commit()
        return job
    
    return _create_job

