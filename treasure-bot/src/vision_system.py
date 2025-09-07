import cv2
import numpy as np
import time
from typing import Tuple, List, Optional
import logging
from dataclasses import dataclass
from config import config
import os

# Set up headless environment
os.environ['DISPLAY'] = ':99'

# Create a mock MSS for headless/dry-run mode
class MockMSS:
    def grab(self, monitor):
        # Return a dummy screenshot as numpy array
        return np.zeros((1080, 1920, 3), dtype=np.uint8)
    @property
    def monitors(self):
        return [{"top": 0, "left": 0, "width": 1920, "height": 1080}]

try:
    import mss
    _mss_available = True
except Exception as e:
    logging.warning(f"MSS initialization warning: {e}")
    _mss_available = False
    # Create a mock module
    class MockMSSModule:
        @staticmethod
        def mss():
            return MockMSS()
    mss = MockMSSModule()

logger = logging.getLogger(__name__)

@dataclass
class TargetInfo:
    center: Tuple[int, int]
    radius: int
    rotation_angle: float
    arrows: List[Tuple[int, int]]
    obstacles: List[Tuple[int, int]]
    safe_zones: List[Tuple[int, int]]

class VisionSystem:
    def __init__(self):
        try:
            self.sct = mss.mss()
        except Exception as e:
            logging.warning(f"Using mock MSS due to: {e}")
            self.sct = MockMSS()
        self.target_center = None
        self.target_radius = None
        self.last_frame = None
        
    def capture_screen(self) -> np.ndarray:
        """Capture current screen"""
        monitor = self.sct.monitors[0]  # Primary monitor
        screenshot = self.sct.grab(monitor)
        return np.array(screenshot)
    
    def detect_target(self, frame: np.ndarray) -> Optional[Tuple[int, int, int]]:
        """Detect the circular target in the frame"""
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Use Hough circle transform to detect circles
        circles = cv2.HoughCircles(
            gray, 
            cv2.HOUGH_GRADIENT, 
            dp=1, 
            minDist=100,
            param1=50, 
            param2=30, 
            minRadius=50, 
            maxRadius=200
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles))
            # Find the most central circle (likely the target)
            height, width = frame.shape[:2]
            center_x, center_y = width // 2, height // 2
            
            best_circle = None
            min_distance = float('inf')
            
            for circle in circles[0, :]:
                x, y, r = circle
                distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                if distance < min_distance:
                    min_distance = distance
                    best_circle = (x, y, r)
            
            if best_circle and min_distance < 100:  # Reasonably close to center
                return best_circle
        
        return None
    
    def detect_arrows(self, frame: np.ndarray, target_center: Tuple[int, int], 
                     target_radius: int) -> List[Tuple[int, int]]:
        """Detect arrows embedded in the target"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define color ranges for arrows (adjust based on actual colors)
        # Typically arrows are bright colors like yellow/orange
        lower_arrow = np.array([20, 100, 100])
        upper_arrow = np.array([30, 255, 255])
        
        mask = cv2.inRange(hsv, lower_arrow, upper_arrow)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        arrows = []
        for contour in contours:
            # Filter by size and shape
            area = cv2.contourArea(contour)
            if area > 50:  # Minimum arrow size
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Check if arrow is on/near target circle
                    distance = np.sqrt((cx - target_center[0])**2 + (cy - target_center[1])**2)
                    if abs(distance - target_radius) < 20:  # Close to target edge
                        arrows.append((cx, cy))
        
        return arrows
    
    def detect_obstacles(self, frame: np.ndarray, target_center: Tuple[int, int], 
                        target_radius: int) -> List[Tuple[int, int]]:
        """Detect obstacles on the target"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define color ranges for obstacles (typically darker colors)
        lower_obstacle = np.array([0, 0, 0])
        upper_obstacle = np.array([180, 255, 50])
        
        mask = cv2.inRange(hsv, lower_obstacle, upper_obstacle)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        obstacles = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 100 < area < 1000:  # Reasonable obstacle size
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Check if obstacle is on target circle
                    distance = np.sqrt((cx - target_center[0])**2 + (cy - target_center[1])**2)
                    if abs(distance - target_radius) < 15:
                        obstacles.append((cx, cy))
        
        return obstacles
    
    def calculate_safe_zones(self, target_center: Tuple[int, int], 
                           target_radius: int, 
                           arrows: List[Tuple[int, int]], 
                           obstacles: List[Tuple[int, int]]) -> List[float]:
        """Calculate safe angles for firing arrows"""
        if not arrows and not obstacles:
            return [0, 360]  # All angles are safe
        
        # Combine all blocking positions
        blocking_positions = arrows + obstacles
        
        # Calculate angles for each blocking position
        angles = []
        for x, y in blocking_positions:
            angle = np.degrees(np.arctan2(y - target_center[1], x - target_center[0]))
            angles.append(angle % 360)
        
        # Sort angles
        angles = sorted(angles)
        
        # Find safe zones between blocking positions
        safe_zones = []
        
        if len(angles) == 1:
            # Single blocking position
            angle = angles[0]
            safe_zones.extend([(angle + 10) % 360, (angle - 10) % 360])
        else:
            # Multiple blocking positions - find gaps
            for i in range(len(angles)):
                current = angles[i]
                next_angle = angles[(i + 1) % len(angles)]
                
                if next_angle < current:
                    next_angle += 360
                
                gap = next_angle - current
                if gap > 20:  # Minimum safe gap
                    safe_start = (current + 10) % 360
                    safe_end = (next_angle - 10) % 360
                    safe_zones.append((safe_start, safe_end))
        
        return safe_zones
    
    def detect_game_over(self, frame: np.ndarray) -> bool:
        """Detect if game over screen is present"""
        # Look for game over indicators
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Simple template matching for game over text/buttons
        # This would need to be calibrated based on actual game over screen
        template_height, template_width = gray.shape
        
        # Look for dark areas that might indicate game over
        dark_pixels = np.sum(gray < 50)
        total_pixels = gray.size
        
        if dark_pixels / total_pixels > 0.3:  # Significant dark area
            return True
        
        return False
    
    def detect_ads(self, frame: np.ndarray) -> bool:
        """Detect if advertisements are present"""
        # Look for ad indicators like close buttons, ad text, etc.
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Check for common ad colors and patterns
        # Ads often have bright, contrasting colors
        
        # Check for close buttons (typically red X in corner)
        height, width = frame.shape[:2]
        
        # Check top-right corner for close button
        corner_region = frame[0:100, width-100:width]
        
        # Look for red colors
        lower_red = np.array([0, 100, 100])
        upper_red = np.array([10, 255, 255])
        mask1 = cv2.inRange(hsv, lower_red, upper_red)
        
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([179, 255, 255])
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        
        red_mask = mask1 + mask2
        
        red_pixels = np.sum(red_mask > 0)
        if red_pixels > 100:  # Significant red area
            return True
        
        return False
    
    def analyze_frame(self, frame: np.ndarray) -> Optional[TargetInfo]:
        """Complete frame analysis"""
        # Detect target
        target_data = self.detect_target(frame)
        if not target_data:
            logger.warning("Target not detected")
            return None
        
        x, y, radius = target_data
        
        # Detect arrows and obstacles
        arrows = self.detect_arrows(frame, (x, y), radius)
        obstacles = self.detect_obstacles(frame, (x, y), radius)
        
        # Calculate safe zones
        safe_zones = self.calculate_safe_zones((x, y), radius, arrows, obstacles)
        
        return TargetInfo(
            center=(x, y),
            radius=radius,
            rotation_angle=0,  # Will be calculated based on arrow positions
            arrows=arrows,
            obstacles=obstacles,
            safe_zones=safe_zones
        )
    
    def save_debug_image(self, frame: np.ndarray, target_info: TargetInfo, 
                        filename: str = "debug.png"):
        """Save debug image with detected elements"""
        debug_frame = frame.copy()
        
        # Draw target circle
        cv2.circle(debug_frame, target_info.center, target_info.radius, (0, 255, 0), 2)
        
        # Draw arrows
        for arrow in target_info.arrows:
            cv2.circle(debug_frame, arrow, 5, (0, 0, 255), -1)
        
        # Draw obstacles
        for obstacle in target_info.obstacles:
            cv2.circle(debug_frame, obstacle, 5, (255, 0, 0), -1)
        
        # Draw safe zones
        for zone in target_info.safe_zones:
            if isinstance(zone, tuple) and len(zone) == 2:
                start_angle, end_angle = zone
                # Convert angles to coordinates for visualization
                start_rad = np.radians(start_angle)
                end_rad = np.radians(end_angle)
                
                start_x = int(target_info.center[0] + target_info.radius * np.cos(start_rad))
                start_y = int(target_info.center[1] + target_info.radius * np.sin(start_rad))
                end_x = int(target_info.center[0] + target_info.radius * np.cos(end_rad))
                end_y = int(target_info.center[1] + target_info.radius * np.sin(end_rad))
                
                cv2.line(debug_frame, target_info.center, (start_x, start_y), (255, 255, 0), 2)
                cv2.line(debug_frame, target_info.center, (end_x, end_y), (255, 255, 0), 2)
        
        cv2.imwrite(filename, debug_frame)