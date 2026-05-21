"""
AI-powered video detection for farm monitoring.
Uses YOLO for real-time object detection from camera streams.
"""
import logging
import os
from typing import Optional

import cv2
from ultralytics import YOLO

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
RTSP_URL = os.getenv("RTSP_URL", "rtsp://camera-ip:554/stream")
MODEL_PATH = os.getenv("MODEL_PATH", "yolov8n.pt")
CONFIDENCE = float(os.getenv("CAMERA_CONFIDENCE", "0.5"))
FPS = int(os.getenv("CAMERA_FPS", "30"))
FRAME_SKIP = int(os.getenv("FRAME_SKIP", "1"))


class FarmDetector:
    """YOLO-based object detection for farm monitoring"""
    
    def __init__(self, model_path: str = MODEL_PATH, confidence: float = CONFIDENCE):
        """
        Initialize farm detector.
        
        Args:
            model_path: Path to YOLO model
            confidence: Detection confidence threshold (0-1)
        """
        try:
            logger.info(f"Loading YOLO model: {model_path}")
            self.model = YOLO(model_path)
            self.confidence = confidence
            logger.info(f"Model loaded successfully. Confidence threshold: {confidence}")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {str(e)}")
            raise
    
    def detect_objects(self, frame):
        """
        Detect objects in frame.
        
        Args:
            frame: Input image frame
        
        Returns:
            Detection results object
        """
        try:
            results = self.model(frame, conf=self.confidence)
            return results
        except Exception as e:
            logger.error(f"Error during detection: {str(e)}")
            return None
    
    def process_stream(
        self,
        source: str = RTSP_URL,
        max_frames: Optional[int] = None,
        show_video: bool = False
    ) -> None:
        """
        Process video stream from camera.
        
        Args:
            source: Video source (RTSP URL or file path)
            max_frames: Maximum frames to process (None for infinite)
            show_video: Whether to display video feed
        """
        frame_count = 0
        skip_count = 0
        
        try:
            logger.info(f"Connecting to camera: {source}")
            cap = cv2.VideoCapture(source)
            
            if not cap.isOpened():
                logger.error(f"Failed to open video source: {source}")
                return
            
            logger.info("Camera connected successfully")
            
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    break
                
                frame_count += 1
                skip_count += 1
                
                # Skip frames for performance
                if skip_count < FRAME_SKIP:
                    continue
                skip_count = 0
                
                # Run detection
                results = self.detect_objects(frame)
                
                if results:
                    # Annotate frame
                    annotated_frame = results[0].plot()
                    
                    if show_video:
                        cv2.imshow("Farm AI Detection", annotated_frame)
                        
                        # Exit on 'q' press
                        if cv2.waitKey(1) & 0xFF == ord("q"):
                            logger.info("User pressed 'q' - exiting")
                            break
                    
                    # Log detections
                    detections = results[0].boxes.cls
                    if len(detections) > 0:
                        logger.info(f"Frame {frame_count}: {len(detections)} objects detected")
                
                # Check if max frames reached
                if max_frames and frame_count >= max_frames:
                    logger.info(f"Reached maximum frame count: {max_frames}")
                    break
            
            logger.info(f"Stream processing completed. Total frames: {frame_count}")
            
        except KeyboardInterrupt:
            logger.info("Stream interrupted by user")
        except Exception as e:
            logger.error(f"Error processing stream: {str(e)}")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            logger.info("Camera resources released")


def main():
    """Main entry point for farm detection"""
    try:
        logger.info("=" * 50)
        logger.info("Farm AI Detection System Started")
        logger.info("=" * 50)
        logger.info(f"RTSP URL: {RTSP_URL}")
        logger.info(f"Model: {MODEL_PATH}")
        logger.info(f"Confidence: {CONFIDENCE}")
        logger.info(f"FPS: {FPS}")
        logger.info("=" * 50)
        
        detector = FarmDetector(confidence=CONFIDENCE)
        detector.process_stream(source=RTSP_URL, show_video=True)
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        raise


if __name__ == "__main__":
    main()
