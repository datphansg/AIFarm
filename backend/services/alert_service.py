"""
Alert service for farm condition monitoring.
Generates alerts based on sensor thresholds.
"""
import logging
from typing import List, Dict, Any

from config import get_settings

logger = logging.getLogger("farm_ai")
settings = get_settings()


def check_alert(sensor: Any) -> Dict[str, Any]:
    """
    Check sensor readings against thresholds and generate alerts.
    
    Args:
        sensor: Sensor object or dict with sensor data
    
    Returns:
        Dict containing:
        - alerts: List of alert strings
        - risk_level: 'LOW', 'MEDIUM', or 'HIGH'
        - data: Original sensor data
    """
    try:
        alerts = []
        risk_score = 0
        
        # Temperature checks
        if hasattr(sensor, 'temperature'):
            temp = sensor.temperature
        else:
            temp = sensor.get('temperature', 0)
        
        if temp >= settings.temp_threshold_high:
            alerts.append(f"🔴 Nhiệt độ quá cao ({temp}°C)")
            risk_score += 40
        elif temp <= settings.temp_threshold_low:
            alerts.append(f"🔵 Nhiệt độ quá thấp ({temp}°C)")
            risk_score += 30
        
        # Water level checks
        if hasattr(sensor, 'water_level'):
            water = sensor.water_level
        else:
            water = sensor.get('water_level', 0)
        
        if water < settings.water_level_threshold:
            alerts.append(f"💧 Thiếu nước ({water}%)")
            risk_score += 30
        
        # Feed level checks
        if hasattr(sensor, 'feed_level'):
            feed = sensor.feed_level
        else:
            feed = sensor.get('feed_level', 0)
        
        if feed < settings.feed_level_threshold:
            alerts.append(f"🌾 Thiếu thức ăn ({feed}%)")
            risk_score += 25
        
        # Determine risk level
        if risk_score > 60:
            risk_level = "HIGH"
        elif risk_score > 30:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        logger.info(f"Alert check: risk_level={risk_level}, alerts_count={len(alerts)}")
        
        return {
            "alerts": alerts,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "data": sensor
        }
    except Exception as e:
        logger.error(f"Error checking alerts: {str(e)}")
        return {
            "alerts": ["❌ Lỗi kiểm tra cảnh báo"],
            "risk_level": "UNKNOWN",
            "risk_score": 0,
            "data": sensor,
            "error": str(e)
        }
