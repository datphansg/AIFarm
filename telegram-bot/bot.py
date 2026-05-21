"""
Telegram Bot for AI Farm notifications.
Sends alerts and notifications to Telegram chat.
"""
import logging
import os
from typing import Optional

import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

logger = logging.getLogger("farm_ai")

# Configuration from environment
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
TIMEOUT = 10  # seconds


class TelegramBot:
    """Telegram bot for sending farm notifications"""
    
    def __init__(self, token: Optional[str] = None, chat_id: Optional[str] = None):
        """
        Initialize Telegram bot.
        
        Args:
            token: Telegram bot token (uses env var if not provided)
            chat_id: Telegram chat ID (uses env var if not provided)
        """
        self.token = token or BOT_TOKEN
        self.chat_id = chat_id or CHAT_ID
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        
        if not self.token or not self.chat_id:
            logger.warning(
                "Telegram bot not properly configured. "
                "Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables."
            )
    
    def send_message(self, message: str, parse_mode: str = "HTML") -> bool:
        """
        Send a message to the configured chat.
        
        Args:
            message: Message text to send
            parse_mode: Telegram parse mode ('HTML' or 'Markdown')
        
        Returns:
            True if successful, False otherwise
        """
        if not self.token or not self.chat_id:
            logger.error("Telegram bot not configured")
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode,
            }
            
            response = requests.post(
                url,
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                logger.info("Message sent to Telegram successfully")
                return True
            else:
                logger.error(
                    f"Failed to send Telegram message. "
                    f"Status: {response.status_code}, "
                    f"Response: {response.text}"
                )
                return False
                
        except Timeout:
            logger.error("Telegram API request timeout")
            return False
        except ConnectionError as e:
            logger.error(f"Failed to connect to Telegram API: {str(e)}")
            return False
        except RequestException as e:
            logger.error(f"Error sending message to Telegram: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error in Telegram bot: {str(e)}")
            return False
    
    def send_alert(self, alert_data: dict) -> bool:
        """
        Send a formatted alert message.
        
        Args:
            alert_data: Dictionary with alert information
                {
                    'farm_name': str,
                    'risk_level': str,
                    'alerts': list,
                    'temperature': float,
                    'water_level': float,
                    'feed_level': float
                }
        
        Returns:
            True if successful, False otherwise
        """
        try:
            farm = alert_data.get('farm_name', 'Unknown Farm')
            risk = alert_data.get('risk_level', 'UNKNOWN')
            alerts = alert_data.get('alerts', [])
            
            # Format risk level with emoji
            emoji = {
                'HIGH': '🔴',
                'MEDIUM': '🟡',
                'LOW': '🟢',
            }.get(risk, '❓')
            
            # Build message
            message = f"""
<b>{emoji} Cảnh báo trại gà: {farm}</b>

<b>Mức độ rủi ro:</b> {risk}

<b>Chi tiết cảm biến:</b>
- Nhiệt độ: {alert_data.get('temperature', 'N/A')}°C
- Mực nước: {alert_data.get('water_level', 'N/A')}%
- Mực thức ăn: {alert_data.get('feed_level', 'N/A')}%
- Độ ẩm: {alert_data.get('humidity', 'N/A')}%

<b>Cảnh báo:</b>
{chr(10).join([f"• {alert}" for alert in alerts]) if alerts else "✅ Không có cảnh báo"}

<i>Thời gian: {alert_data.get('timestamp', 'N/A')}</i>
"""
            
            return self.send_message(message)
        except Exception as e:
            logger.error(f"Error formatting alert message: {str(e)}")
            return False


def send_alert(message: str) -> bool:
    """
    Convenience function to send alert message.
    
    Args:
        message: Alert message
    
    Returns:
        True if successful
    """
    bot = TelegramBot()
    return bot.send_message(message)


def send_farm_alert(alert_data: dict) -> bool:
    """
    Convenience function to send formatted farm alert.
    
    Args:
        alert_data: Alert data dictionary
    
    Returns:
        True if successful
    """
    bot = TelegramBot()
    return bot.send_alert(alert_data)


# Legacy function for backwards compatibility
def send_alert_legacy(message: str) -> bool:
    """
    Legacy alert function (kept for compatibility).
    
    Args:
        message: Message to send
    
    Returns:
        True if successful
    """
    if not BOT_TOKEN or not CHAT_ID:
        logger.error("Telegram credentials not configured")
        return False
    
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": CHAT_ID,
            "text": message
        }
        
        response = requests.post(url, data=data, timeout=TIMEOUT)
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Error sending alert: {str(e)}")
        return False
