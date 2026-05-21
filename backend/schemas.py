"""
Pydantic models for request/response validation.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ==================== Farm Schemas ====================

class FarmBase(BaseModel):
    """Base farm schema with common fields"""
    name: str = Field(..., min_length=1, max_length=255)
    location: str = Field(..., min_length=1, max_length=255)
    total_chicken: int = Field(default=0, ge=0)
    manager_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None


class FarmCreate(FarmBase):
    """Schema for creating a new farm"""
    pass


class FarmUpdate(BaseModel):
    """Schema for updating a farm"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    location: Optional[str] = Field(None, min_length=1, max_length=255)
    total_chicken: Optional[int] = Field(None, ge=0)
    manager_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None


class FarmResponse(FarmBase):
    """Schema for farm response"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Sensor Schemas ====================

class SensorLogBase(BaseModel):
    """Base sensor log schema"""
    farm_id: int = Field(..., gt=0)
    temperature: float = Field(..., ge=-50, le=50)
    humidity: float = Field(..., ge=0, le=100)
    water_level: float = Field(..., ge=0, le=100)
    feed_level: float = Field(..., ge=0, le=100)


class SensorLogCreate(SensorLogBase):
    """Schema for creating a new sensor log"""
    pass


class SensorLogResponse(SensorLogBase):
    """Schema for sensor log response"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Alert Schemas ====================

class AlertResponse(BaseModel):
    """Schema for alert response"""
    farm_id: int
    risk_level: str = Field(..., pattern="^(LOW|MEDIUM|HIGH)$")
    alerts: list[str]
    temperature: float
    humidity: float
    water_level: float
    feed_level: float
    timestamp: datetime
