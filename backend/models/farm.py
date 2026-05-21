"""
Farm model definition for database schema.
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from sqlalchemy.sql import func

from database import Base


class Farm(Base):
    """Farm entity model"""
    
    __tablename__ = "farms"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(255), nullable=False)
    
    # Farm Details
    total_chicken = Column(Integer, default=0)
    manager_name = Column(String(255))
    
    # Metadata
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    def __repr__(self) -> str:
        return f"<Farm(id={self.id}, name={self.name}, location={self.location})>"
