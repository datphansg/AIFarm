"""
Sensor data management API routes.
Endpoints for creating and retrieving sensor log data.
"""
from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.farm import Farm
from models.sensor import SensorLog
from schemas import SensorLogCreate, SensorLogResponse
from logger import logger

router = APIRouter()


@router.get("/{farm_id}", response_model=List[SensorLogResponse], summary="Get sensor logs for farm")
def get_farm_sensors(
    farm_id: int,
    hours: int = 24,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Retrieve sensor logs for a specific farm.
    
    **Parameters:**
    - farm_id: The farm ID
    - hours: Number of hours to look back (default: 24)
    - skip: Number of records to skip (default: 0)
    - limit: Maximum records to return (default: 100)
    
    **Returns:**
    - List of sensor log objects
    
    **Raises:**
    - 404: Farm not found
    """
    try:
        logger.info(f"Fetching sensors for farm: id={farm_id}, hours={hours}")
        
        # Verify farm exists
        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        if not farm:
            logger.warning(f"Farm not found: id={farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farm with id {farm_id} not found"
            )
        
        # Get sensor logs from last X hours
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        sensors = db.query(SensorLog).filter(
            SensorLog.farm_id == farm_id,
            SensorLog.created_at >= cutoff_time
        ).order_by(SensorLog.created_at.desc()).offset(skip).limit(limit).all()
        
        logger.info(f"Retrieved {len(sensors)} sensor logs for farm {farm_id}")
        return sensors
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sensors for farm {farm_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving sensor data"
        )


@router.post("/", response_model=SensorLogResponse, status_code=status.HTTP_201_CREATED, summary="Create sensor log")
def create_sensor_log(
    sensor: SensorLogCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new sensor log entry.
    
    **Request Body:**
    - farm_id: The farm ID (required)
    - temperature: Temperature in Celsius (required, -50 to 50)
    - humidity: Humidity percentage (required, 0 to 100)
    - water_level: Water level percentage (required, 0 to 100)
    - feed_level: Feed level percentage (required, 0 to 100)
    
    **Returns:**
    - Created sensor log object
    
    **Raises:**
    - 404: Farm not found
    - 422: Invalid sensor data
    """
    try:
        logger.info(f"Creating sensor log for farm: id={sensor.farm_id}")
        
        # Verify farm exists
        farm = db.query(Farm).filter(Farm.id == sensor.farm_id).first()
        if not farm:
            logger.warning(f"Farm not found for sensor: id={sensor.farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farm with id {sensor.farm_id} not found"
            )
        
        # Create sensor log
        db_sensor = SensorLog(**sensor.dict())
        db.add(db_sensor)
        db.commit()
        db.refresh(db_sensor)
        
        logger.info(f"Sensor log created: id={db_sensor.id}, farm_id={sensor.farm_id}")
        return db_sensor
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating sensor log: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating sensor log"
        )


@router.get("/{farm_id}/{sensor_id}", response_model=SensorLogResponse, summary="Get specific sensor log")
def get_sensor_log(farm_id: int, sensor_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific sensor log entry.
    
    **Parameters:**
    - farm_id: The farm ID
    - sensor_id: The sensor log ID
    
    **Returns:**
    - Sensor log object
    
    **Raises:**
    - 404: Sensor log not found
    """
    try:
        logger.info(f"Fetching sensor log: id={sensor_id}, farm_id={farm_id}")
        
        sensor = db.query(SensorLog).filter(
            SensorLog.id == sensor_id,
            SensorLog.farm_id == farm_id
        ).first()
        
        if not sensor:
            logger.warning(f"Sensor log not found: id={sensor_id}, farm_id={farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sensor log with id {sensor_id} not found"
            )
        
        return sensor
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sensor log {sensor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving sensor log"
        )

