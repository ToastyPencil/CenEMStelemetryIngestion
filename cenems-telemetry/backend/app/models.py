from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Building(Base):
    __tablename__ = "buildings"

    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    
    readings = relationship("Reading", back_populates="building")

class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)
    building_id = Column(String, ForeignKey("buildings.id"))
    device_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    metric_name = Column(String, index=True)
    unit = Column(String)
    
    # Raw cumulative value received from device
    value = Column(Float)
    
    # Computed fields
    delta = Column(Float, default=0.0)
    is_reset = Column(Boolean, default=False)

    building = relationship("Building", back_populates="readings")
