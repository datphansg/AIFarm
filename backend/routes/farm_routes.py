"""
Farm management API routes.
Endpoints for CRUD operations on farm entities.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.farm import Farm
from schemas import FarmCreate, FarmResponse, FarmUpdate
from logger import logger

router = APIRouter()


@router.get("/", response_model=List[FarmResponse], summary="List all farms")
def get_farms(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieve all farms with pagination support.
    
    **Query Parameters:**
    - skip: Number of farms to skip (default: 0)
    - limit: Maximum number of farms to return (default: 100)
    
    **Returns:**
    - List of farm objects
    """
    try:
        logger.info(f"Fetching farms: skip={skip}, limit={limit}")
        farms = db.query(Farm).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(farms)} farms")
        return farms
    except Exception as e:
        logger.error(f"Error fetching farms: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving farms"
        )


@router.get("/{farm_id}", response_model=FarmResponse, summary="Get farm details")
def get_farm(farm_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific farm by ID.
    
    **Parameters:**
    - farm_id: The farm ID
    
    **Returns:**
    - Farm object
    
    **Raises:**
    - 404: Farm not found
    """
    try:
        logger.info(f"Fetching farm: id={farm_id}")
        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        
        if not farm:
            logger.warning(f"Farm not found: id={farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farm with id {farm_id} not found"
            )
        
        return farm
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching farm {farm_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving farm"
        )


@router.post("/", response_model=FarmResponse, status_code=status.HTTP_201_CREATED, summary="Create new farm")
def create_farm(farm: FarmCreate, db: Session = Depends(get_db)):
    """
    Create a new farm.
    
    **Request Body:**
    - name: Farm name (required)
    - location: Farm location (required)
    - total_chicken: Number of chickens (optional)
    - manager_name: Manager's name (optional)
    - description: Farm description (optional)
    
    **Returns:**
    - Created farm object
    """
    try:
        logger.info(f"Creating new farm: {farm.name}")
        
        # Check if farm with same name already exists
        existing = db.query(Farm).filter(Farm.name == farm.name).first()
        if existing:
            logger.warning(f"Farm already exists: {farm.name}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Farm '{farm.name}' already exists"
            )
        
        db_farm = Farm(**farm.dict())
        db.add(db_farm)
        db.commit()
        db.refresh(db_farm)
        
        logger.info(f"Farm created successfully: id={db_farm.id}, name={db_farm.name}")
        return db_farm
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating farm: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={str(e)}
        )


@router.put("/{farm_id}", response_model=FarmResponse, summary="Update farm")
def update_farm(farm_id: int, farm_update: FarmUpdate, db: Session = Depends(get_db)):
    """
    Update an existing farm.
    
    **Parameters:**
    - farm_id: The farm ID
    
    **Request Body:**
    - Any fields from the Farm model
    
    **Returns:**
    - Updated farm object
    """
    try:
        logger.info(f"Updating farm: id={farm_id}")
        
        db_farm = db.query(Farm).filter(Farm.id == farm_id).first()
        if not db_farm:
            logger.warning(f"Farm not found for update: id={farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farm with id {farm_id} not found"
            )
        
        # Update only provided fields
        update_data = farm_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_farm, field, value)
        
        db.commit()
        db.refresh(db_farm)
        
        logger.info(f"Farm updated successfully: id={farm_id}")
        return db_farm
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating farm {farm_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating farm"
        )


@router.delete("/{farm_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete farm")
def delete_farm(farm_id: int, db: Session = Depends(get_db)):
    """
    Delete a farm by ID.
    
    **Parameters:**
    - farm_id: The farm ID
    
    **Returns:**
    - No content (204 status)
    """
    try:
        logger.info(f"Deleting farm: id={farm_id}")
        
        db_farm = db.query(Farm).filter(Farm.id == farm_id).first()
        if not db_farm:
            logger.warning(f"Farm not found for deletion: id={farm_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farm with id {farm_id} not found"
            )
        
        db.delete(db_farm)
        db.commit()
        
        logger.info(f"Farm deleted successfully: id={farm_id}")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting farm {farm_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting farm"
        )
