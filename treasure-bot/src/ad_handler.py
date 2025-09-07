import cv2
import numpy as np
import time
import logging
import os
from typing import List, Tuple, Optional
from dataclasses import dataclass

# Set up headless environment for pyautogui
os.environ['DISPLAY'] = ':99'

try:
    import pyautogui
    # Disable pyautogui fail-safe for headless environment
    pyautogui.FAILSAFE = False
except Exception as e:
    logging.warning(f"PyAutoGUI initialization warning: {e}")
    # Create a mock pyautogui for dry-run mode
    class MockPyAutoGUI:
        @staticmethod
        def size():
            return (1920, 1080)
        @staticmethod 
        def click(*args, **kwargs):
            pass
        @staticmethod
        def screenshot(*args, **kwargs):
            return None
    pyautogui = MockPyAutoGUI()

@dataclass
class AdButton:
    x: int
    y: int
    button_type: str  # 'close', 'next', 'skip', etc.
    confidence: float

class AdHandler:
    """Handle advertisement interruptions automatically"""
    
    def __init__(self):
        self.close_button_templates = []
        self.skip_button_templates = []
        self.next_button_templates = []
        self.ad_indicators = []
        self._load_templates()
        
    def _load_templates(self):
        """Load template images for ad detection"""
        # This would load actual template images for button detection
        # For now, we'll use coordinate-based detection
        pass
    
    def detect_ad_screen(self, frame: np.ndarray) -> bool:
        """Detect if current screen is an advertisement"""
        # Multiple detection methods
        
        # Method 1: Check for close buttons
        close_buttons = self._find_close_buttons(frame)
        if close_buttons:
            return True
        
        # Method 2: Check for ad text indicators
        if self._detect_ad_text(frame):
            return True
        
        # Method 3: Check for unusual screen changes
        if self._detect_screen_change(frame):
            return True
        
        return False
    
    def _find_close_buttons(self, frame: np.ndarray) -> List[AdButton]:
        """Find close buttons on ad screens"""
        buttons = []
        height, width = frame.shape[:2]
        
        # Check common close button locations
        locations = [
            (width - 50, 50),    # Top-right corner
            (50, 50),            # Top-left corner
            (width - 50, height - 50),  # Bottom-right
            (50, height - 50),   # Bottom-left
        ]
        
        # Check each location for close button characteristics
        for x, y in locations:
            region = frame[max(0, y-20):min(height, y+20), 
                          max(0, x-20):min(width, x+20)]
            
            if self._is_close_button(region):
                buttons.append(AdButton(x, y, 'close', 0.8))
        
        return buttons
    
    def _is_close_button(self, region: np.ndarray) -> bool:
        """Determine if region contains a close button"""
        # Check for red colors (common for close buttons)
        hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
        
        # Red color ranges
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([179, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        
        red_pixels = cv2.countNonZero(mask1) + cv2.countNonZero(mask2)
        total_pixels = region.shape[0] * region.shape[1]
        
        return red_pixels / total_pixels > 0.1
    
    def _detect_ad_text(self, frame: np.ndarray) -> bool:
        """Detect ad-related text on screen"""
        # Convert to grayscale for text detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Look for common ad keywords
        ad_keywords = ['ad', 'advertisement', 'skip', 'close', 'x']
        
        # This is a simplified version - in practice, you'd use OCR
        # For now, we'll use basic text detection
        
        # Check for high contrast areas that might indicate text
        edges = cv2.Canny(gray, 50, 150)
        edge_density = cv2.countNonZero(edges) / (gray.shape[0] * gray.shape[1])
        
        return edge_density > 0.05
    
    def _detect_screen_change(self, frame: np.ndarray) -> bool:
        """Detect if screen has changed significantly from game screen"""
        # This would compare current frame with reference game screen
        # For now, we'll use a simple brightness check
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        
        # Ads often have different brightness patterns
        return brightness < 100 or brightness > 200
    
    def handle_ad(self, frame: np.ndarray) -> bool:
        """Handle detected advertisement"""
        logging.info("Handling advertisement...")
        
        # Find close buttons
        close_buttons = self._find_close_buttons(frame)
        
        # Click close buttons in order of confidence
        for button in sorted(close_buttons, key=lambda x: x.confidence, reverse=True):
            try:
                pyautogui.click(button.x, button.y)
                time.sleep(1)
                
                # Check if ad was closed
                new_frame = self._capture_screen()
                if not self.detect_ad_screen(new_frame):
                    logging.info("Ad successfully closed")
                    return True
                    
            except Exception as e:
                logging.error(f"Error clicking close button: {e}")
        
        # Fallback strategies
        return self._handle_ad_fallback()
    
    def _handle_ad_fallback(self) -> bool:
        """Fallback ad handling strategies"""
        screen_width, screen_height = pyautogui.size()
        
        strategies = [
            # Click top-right corner
            (screen_width - 30, 30),
            # Click top-left corner
            (30, 30),
            # Click center of screen
            (screen_width // 2, screen_height // 2),
            # Click bottom-right corner
            (screen_width - 30, screen_height - 30),
            # Try pressing escape key
            lambda: pyautogui.press('escape'),
            # Try pressing space key
            lambda: pyautogui.press('space'),
        ]
        
        for strategy in strategies:
            try:
                if callable(strategy):
                    strategy()
                else:
                    pyautogui.click(*strategy)
                
                time.sleep(2)
                
                # Check if ad was closed
                new_frame = self._capture_screen()
                if not self.detect_ad_screen(new_frame):
                    logging.info("Ad closed using fallback strategy")
                    return True
                    
            except Exception as e:
                logging.error(f"Error in fallback strategy: {e}")
        
        return False
    
    def _capture_screen(self):
        """Capture current screen for ad detection"""
        import mss
        import numpy as np
        
        with mss.mss() as sct:
            monitor = sct.monitors[0]
            screenshot = sct.grab(monitor)
            return np.array(screenshot)
    
    def wait_for_ad_completion(self, max_wait: int = 30) -> bool:
        """Wait for ad to complete with timeout"""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            frame = self._capture_screen()
            
            if not self.detect_ad_screen(frame):
                logging.info("Ad completed or closed")
                return True
            
            time.sleep(1)
        
        logging.warning(f"Ad handling timeout after {max_wait} seconds")
        return False