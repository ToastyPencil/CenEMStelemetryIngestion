from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy import desc

def get_building(db: Session, building_id: str):
    return db.query(models.Building).filter(models.Building.id == building_id).first()

def create_building_if_not_exists(db: Session, building_id: str):
    building = get_building(db, building_id)
    if not building:
        # For simplicity, using ID as name if not provided
        building = models.Building(id=building_id, name=f"Building {building_id}")
        db.add(building)
        db.commit()
        db.refresh(building)
    return building

def get_last_reading(db: Session, device_id: str, metric_name: str):
    """
    Retrieves the most recent reading for a specific device and metric
    to calculate deltas.
    """
    return db.query(models.Reading)\
        .filter(models.Reading.device_id == device_id)\
        .filter(models.Reading.metric_name == metric_name)\
        .order_by(desc(models.Reading.timestamp))\
        .first()

def create_reading(db: Session, telemetry: schemas.TelemetryIngest):
    # Ensure building exists
    create_building_if_not_exists(db, telemetry.building_id)

    # Normalize metric name (lowercase)
    normalized_metric = telemetry.metric_name.lower().strip()
    
    # Logic for Delta Calculation and Reset Detection
    last_reading = get_last_reading(db, telemetry.device_id, normalized_metric)
    
    delta = 0.0
    is_reset = False

    if last_reading:
        # Calculate difference from previous cumulative counter
        raw_diff = telemetry.value - last_reading.value
        
        if raw_diff < 0:
            # Negative delta implies a counter reset (e.g., meter replacement or rollover)
            is_reset = True
            # In case of reset, we assume the current value is the delta from 0
            delta = telemetry.value
        else:
            delta = raw_diff
    else:
        # First reading ever for this device
        delta = 0.0

    db_reading = models.Reading(
        building_id=telemetry.building_id,
        device_id=telemetry.device_id,
        timestamp=telemetry.timestamp,
        metric_name=normalized_metric,
        unit=telemetry.unit,
        value=telemetry.value,
        delta=delta,
        is_reset=is_reset
    )
    
    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)
    return db_reading

def get_all_buildings(db: Session):
    return db.query(models.Building).all()

def get_latest_readings(db: Session, building_id: str):
    # This query fetches the latest reading per device/metric for a building
    # In a larger system, this would be optimized via a view or window function
    # Here we just fetch the last 20 readings for the building
    return db.query(models.Reading)\
        .filter(models.Reading.building_id == building_id)\
        .order_by(desc(models.Reading.timestamp))\
        .limit(20)\
        .all()

def get_timeseries(db: Session, building_id: str, metric_name: str):
    return db.query(models.Reading)\
        .filter(models.Reading.building_id == building_id)\
        .filter(models.Reading.metric_name == metric_name)\
        .order_by(models.Reading.timestamp)\
        .all()
