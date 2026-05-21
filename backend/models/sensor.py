from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from database import Base

class SensorLog(Base):
    __tablename__ = "sensor_logs"

    id = Column(Integer, primary_key=True, index=True)

    farm_id = Column(Integer, ForeignKey("farms.id"))

    temperature = Column(Float)
    humidity = Column(Float)

    water_level = Column(Float)
    feed_level = Column(Float)

    created_at = Column(DateTime(timezone=True), server_default=func.now())