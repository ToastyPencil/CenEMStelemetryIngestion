from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, crud, database

# Create DB tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="CenEMS Telemetry Ingestion")

# CORS for Frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return RedirectResponse(url="/docs")

@app.post("/ingest", response_model=schemas.ReadingResponse)
def ingest_telemetry(telemetry: schemas.TelemetryIngest, db: Session = Depends(database.get_db)):
    """
    Ingests a telemetry reading.
    Calculates deltas based on previous cumulative values.
    Detects counter resets.
    """
    return crud.create_reading(db=db, telemetry=telemetry)

@app.get("/buildings", response_model=List[schemas.BuildingResponse])
def list_buildings(db: Session = Depends(database.get_db)):
    """List all available buildings."""
    return crud.get_all_buildings(db)

@app.get("/buildings/{building_id}/latest", response_model=List[schemas.ReadingResponse])
def get_latest_readings(building_id: str, db: Session = Depends(database.get_db)):
    """Get the most recent readings for a specific building."""
    return crud.get_latest_readings(db, building_id)

@app.get("/buildings/{building_id}/timeseries", response_model=List[schemas.ReadingResponse])
def get_timeseries(building_id: str, metric: str = "energy_kwh", db: Session = Depends(database.get_db)):
    """Get time-series data for charting."""
    return crud.get_timeseries(db, building_id, metric)
