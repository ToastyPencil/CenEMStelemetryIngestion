from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from ..database import Base, get_db
from ..main import app
import pytest
from datetime import datetime, timedelta

# Use in-memory SQLite for tests with StaticPool to maintain connection
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def run_around_tests():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_ingest_endpoint_validity():
    """
    Test that the ingestion endpoint accepts valid data and returns 200.
    """
    payload = {
        "building_id": "test-bld-1",
        "device_id": "test-dev-1",
        "timestamp": datetime.now().isoformat(),
        "metric_name": "energy_kwh",
        "value": 100.0,
        "unit": "kWh"
    }
    response = client.post("/ingest", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["building_id"] == "test-bld-1"
    assert data["value"] == 100.0
    assert data["delta"] == 0.0

def test_delta_calculation():
    """
    Test that ingesting two sequential readings calculates the delta correctly.
    """
    # Reading 1: Value 100
    client.post("/ingest", json={
        "building_id": "b1", "device_id": "d1", 
        "timestamp": datetime.now().isoformat(), 
        "metric_name": "energy_kwh", "value": 100.0, "unit": "kWh"
    })

    # Reading 2: Value 110 (Delta should be 10)
    response = client.post("/ingest", json={
        "building_id": "b1", "device_id": "d1", 
        "timestamp": (datetime.now() + timedelta(minutes=15)).isoformat(), 
        "metric_name": "energy_kwh", "value": 110.0, "unit": "kWh"
    })
    
    assert response.status_code == 200
    assert response.json()["delta"] == 10.0
    assert response.json()["is_reset"] is False

def test_reset_detection():
    """
    Test that a drop in cumulative value is flagged as a reset.
    """
    # Reading 1: Value 100
    client.post("/ingest", json={
        "building_id": "b1", "device_id": "d1", 
        "timestamp": datetime.now().isoformat(), 
        "metric_name": "energy_kwh", "value": 100.0, "unit": "kWh"
    })

    # Reading 2: Value 5 (Reset happened)
    response = client.post("/ingest", json={
        "building_id": "b1", "device_id": "d1", 
        "timestamp": (datetime.now() + timedelta(minutes=15)).isoformat(), 
        "metric_name": "energy_kwh", "value": 5.0, "unit": "kWh"
    })
    
    assert response.status_code == 200
    assert response.json()["is_reset"] is True
    assert response.json()["delta"] == 5.0