"""
GPT Agent service for advanced farm analysis.
Uses OpenAI API to analyze farm conditions and provide recommendations.
"""
import logging
from typing import Dict, Any, Optional

from openai import OpenAI, APIError, APIConnectionError, RateLimitError

from config import get_settings

logger = logging.getLogger("farm_ai")
settings = get_settings()


class GPTAgent:
    """GPT-based farm analysis agent"""
    
    def __init__(self):
        """Initialize GPT agent with OpenAI client"""
        if not settings.openai_api_key:
            logger.warning("OpenAI API key not configured")
            self.client = None
        else:
            self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
    
    def analyze_farm(self, farm_data: Dict[str, Any]) -> Optional[str]:
        """
        Analyze farm data using GPT model.
        
        Args:
            farm_data: Dictionary containing farm and sensor information
                {
                    "farm_name": str,
                    "location": str,
                    "total_chicken": int,
                    "sensor_data": {...},
                    "recent_alerts": [...]
                }
        
        Returns:
            Analysis text from GPT model or error message
        """
        try:
            if not self.client:
                logger.error("GPT client not initialized - missing API key")
                return "❌ GPT phân tích không khả dụng - chưa cấu hình API key"
            
            # Format farm data for prompt
            farm_summary = self._format_farm_data(farm_data)
            
            # Create prompt
            prompt = f"""
Bạn là một chuyên gia quản lý trại gà AI. Phân tích dữ liệu trại sau:

{farm_summary}

Hãy:
1. Đánh giá tình trạng hiện tại của trại
2. Xác định các vấn đề chính (nếu có)
3. Đưa ra cảnh báo ưu tiên
4. Đề xuất các biện pháp xử lý ngay lập tức
5. Khuyến nghị dài hạn để cải thiện

Phản hồi ngắn gọn, thực tiễn và có thể thực hiện được.
"""
            
            logger.info(f"Analyzing farm with GPT: {farm_data.get('farm_name', 'unknown')}")
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert farm management AI. Provide analysis in Vietnamese."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500,
            )
            
            analysis = response.choices[0].message.content
            logger.info("GPT analysis completed successfully")
            return analysis
            
        except RateLimitError:
            logger.error("OpenAI API rate limit exceeded")
            return "❌ Quá nhiều yêu cầu đến OpenAI, vui lòng thử lại sau"
        except APIConnectionError as e:
            logger.error(f"OpenAI connection error: {str(e)}")
            return "❌ Không thể kết nối đến OpenAI API"
        except APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return f"❌ Lỗi OpenAI: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error in GPT analysis: {str(e)}")
            return f"❌ Lỗi phân tích: {str(e)}"
    
    def _format_farm_data(self, data: Dict[str, Any]) -> str:
        """Format farm data for readability in prompt"""
        return f"""
Trại: {data.get('farm_name', 'N/A')}
Địa điểm: {data.get('location', 'N/A')}
Số gà: {data.get('total_chicken', 0)}

Dữ liệu cảm biến:
- Nhiệt độ: {data.get('sensor_data', {}).get('temperature', 'N/A')}°C
- Độ ẩm: {data.get('sensor_data', {}).get('humidity', 'N/A')}%
- Mực nước: {data.get('sensor_data', {}).get('water_level', 'N/A')}%
- Mực thức ăn: {data.get('sensor_data', {}).get('feed_level', 'N/A')}%

Cảnh báo gần đây:
{chr(10).join([f"- {alert}" for alert in data.get('recent_alerts', ['Không có cảnh báo'])])}
"""


# Create singleton instance
gpt_agent = GPTAgent()


def analyze_farm(farm_data: Dict[str, Any]) -> Optional[str]:
    """
    Convenience function to analyze farm data.
    
    Args:
        farm_data: Farm information and sensor data
    
    Returns:
        Analysis text or error message
    """
    return gpt_agent.analyze_farm(farm_data)
