"""
AI Decision making service for farm risk evaluation.
Evaluates sensor data and determines risk levels.
"""
import logging
from typing import Dict, Any, Literal

logger = logging.getLogger("farm_ai")


def evaluate_risk(sensor: Any) -> Literal["LOW", "MEDIUM", "HIGH"]:
    """
    Evaluate farm risk based on sensor readings.
    
    Risk Score Calculation:
    - Temperature > 34°C: +40 points
    - Water level < 20%: +30 points
    - Feed level < 20%: +20 points
    
    Risk Levels:
    - HIGH: score > 60
    - MEDIUM: score > 30
    - LOW: score <= 30
    
    Args:
        sensor: Sensor object or dict with temperature, water_level, feed_level
    
    Returns:
        Risk level: 'LOW', 'MEDIUM', or 'HIGH'
    """
    try:
        score = 0
        
        # Extract values from object or dict
        if hasattr(sensor, 'temperature'):
            temperature = sensor.temperature
        else:
            temperature = sensor.get('temperature', 0) if isinstance(sensor, dict) else 0
        
        if hasattr(sensor, 'water_level'):
            water_level = sensor.water_level
        else:
            water_level = sensor.get('water_level', 100) if isinstance(sensor, dict) else 100
        
        if hasattr(sensor, 'feed_level'):
            feed_level = sensor.feed_level
        else:
            feed_level = sensor.get('feed_level', 100) if isinstance(sensor, dict) else 100
        
        # Temperature evaluation
        if temperature > 34:
            score += 40
            logger.warning(f"High temperature detected: {temperature}°C")
        elif temperature < 20:
            score += 20
            logger.warning(f"Low temperature detected: {temperature}°C")
        
        # Water level evaluation
        if water_level < 20:
            score += 30
            logger.warning(f"Low water level detected: {water_level}%")
        
        # Feed level evaluation
        if feed_level < 20:
            score += 20
            logger.warning(f"Low feed level detected: {feed_level}%")
        
        # Determine risk level
        if score > 60:
            risk_level = "HIGH"
            logger.error(f"HIGH RISK detected - Risk score: {score}")
        elif score > 30:
            risk_level = "MEDIUM"
            logger.warning(f"MEDIUM RISK detected - Risk score: {score}")
        else:
            risk_level = "LOW"
            logger.info(f"LOW RISK - Risk score: {score}")
        
        return risk_level
    except Exception as e:
        logger.error(f"Error evaluating risk: {str(e)}")
        return "MEDIUM"  # Default to medium on error


def get_risk_details(sensor: Any) -> Dict[str, Any]:
    """
    Get detailed risk evaluation including score and factors.
    
    Args:
        sensor: Sensor object or dict
    
    Returns:
        Dict with risk_level, risk_score, and contributing_factors
    """
    try:
        score = 0
        factors = []
        
        # Extract values
        if hasattr(sensor, 'temperature'):
            temperature = sensor.temperature
        else:
            temperature = sensor.get('temperature', 0) if isinstance(sensor, dict) else 0
        
        if hasattr(sensor, 'water_level'):
            water_level = sensor.water_level
        else:
            water_level = sensor.get('water_level', 100) if isinstance(sensor, dict) else 100
        
        if hasattr(sensor, 'feed_level'):
            feed_level = sensor.feed_level
        else:
            feed_level = sensor.get('feed_level', 100) if isinstance(sensor, dict) else 100
        
        if hasattr(sensor, 'humidity'):
            humidity = sensor.humidity
        else:
            humidity = sensor.get('humidity', 50) if isinstance(sensor, dict) else 50
        
        # Analyze each factor
        if temperature > 34:
            score += 40
            factors.append(f"Nhiệt độ quá cao: {temperature}°C (> 34°C)")
        elif temperature < 20:
            score += 20
            factors.append(f"Nhiệt độ quá thấp: {temperature}°C (< 20°C)")
        
        if water_level < 20:
            score += 30
            factors.append(f"Mực nước thấp: {water_level}% (< 20%)")
        
        if feed_level < 20:
            score += 20
            factors.append(f"Mực thức ăn thấp: {feed_level}% (< 20%)")
        
        if humidity > 80:
            score += 10
            factors.append(f"Độ ẩm cao: {humidity}% (> 80%)")
        
        # Determine level
        if score > 60:
            risk_level = "HIGH"
        elif score > 30:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "risk_level": risk_level,
            "risk_score": score,
            "contributing_factors": factors,
            "raw_data": {
                "temperature": temperature,
                "humidity": humidity,
                "water_level": water_level,
                "feed_level": feed_level
            }
        }
    except Exception as e:
        logger.error(f"Error getting risk details: {str(e)}")
        return {
            "risk_level": "UNKNOWN",
            "risk_score": 0,
            "contributing_factors": [f"Error: {str(e)}"],
            "raw_data": {}
        }
