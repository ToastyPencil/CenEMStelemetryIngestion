from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional

class TelemetryIngest(BaseModel):
    building_id: str
    device_id: str
    timestamp: datetime
    metric_name: str
    value: float
    unit: str

class ReadingResponse(BaseModel):
    id: int
    building_id: str
    device_id: str
    timestamp: datetime
    metric_name: str
    value: float
    unit: str
    delta: float
    is_reset: bool

    model_config = ConfigDict(from_attributes=True)

class BuildingResponse(BaseModel):
    id: str
    name: str

    model_config = ConfigDict(from_attributes=True)

class TimeSeriesPoint(BaseModel):
    timestamp: datetime
    value: float
    delta: float
