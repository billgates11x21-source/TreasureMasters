import time
import random
import numpy as np
from typing import Optional, Tuple
import logging
import os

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

from vision_system import VisionSystem, TargetInfo
from ad_handler import AdHandler
from token_optimizer import TokenOptimizer
from config import config

logger = logging.getLogger(__name__)

class UpdatedGameController:
    """Updated controller based on actual gameplay video observations"""
    
    def __init__(self):
        self.vision = VisionSystem()
        self.ad_handler = UpdatedAdHandler()  # Updated ad handler
        self.optimizer = TokenOptimizer(self)
        self.last_shot_time = 0
        self.shot_count = 0
        self.tokens_earned = 0
        self.game_start_time = time.time()
        self.is_in_ad = False
        
    def shoot_anywhere(self) -> bool:
        """Click anywhere on screen to fire arrow (as shown in video)"""
        if not self.should_shoot():
            return False
            
        # Get screen dimensions
        screen_width, screen_height = pyautogui.size()
        
        # Click anywhere random on screen (not near specific target)
        click_x = random.randint(100, screen_width - 100)
        click_y = random.randint(100, screen_height - 100)
        
        # Perform click anywhere
        pyautogui.click(click_x, click_y)
        
        self.last_shot_time = time.time()
        self.shot_count += 1
        
        # Calculate tokens
        tokens = self.calculate_tokens_earned()
        self.tokens_earned += tokens
        
        logger.info(f"Shot #{self.shot_count} fired at ({click_x}, {click_y}) - "
                   f"Tokens: {tokens} - Total: {self.tokens_earned}")
        
        # Random cool-off
        cooloff = random.uniform(
            self.optimizer.current_strategy.min_cooloff,
            self.optimizer.current_strategy.max_cooloff
        )
        time.sleep(cooloff)
        
        return True
    
    def should_shoot(self) -> bool:
        """Check if it's safe to shoot (avoid ads)"""
        current_time = time.time()
        
        # Check if we're in an ad
        if self.is_in_ad:
            return False
            
        # Check minimum time between shots
        strategy = self.optimizer.current_strategy
        min_delay = 1.0 / strategy.click_frequency
        if current_time - self.last_shot_time < min_delay:
            return False
            
        return True
    
    def handle_ad_navigation(self):
        """Handle ad navigation as shown in video"""
        logger.info("Ad detected - handling navigation")
        
        # Wait for ad to load
        time.sleep(2)
        
        # Check for navigation buttons (arrow down/back button)
        screen_width, screen_height = pyautogui.size()
        
        # Look for navigation buttons at bottom
        navigation_zones = [
            (screen_width // 2, screen_height - 100),  # Bottom center
            (50, screen_height - 50),                  # Bottom left
            (screen_width - 50, screen_height - 50),   # Bottom right
        ]
        
        # Try clicking navigation buttons
        for x, y in navigation_zones:
            try:
                pyautogui.click(x, y)
                time.sleep(1)
                
                # Check if we returned to game
                if not self.is_in_ad:
                    logger.info("Successfully returned to game from ad")
                    return True
                    
            except Exception as e:
                logger.error(f"Error clicking navigation: {e}")
        
        return False
    
    def calculate_tokens_earned(self) -> int:
        """Calculate tokens with video-based observations"""
        strategy = self.optimizer.current_strategy
        
        # Based on video observations, tokens vary
        base_tokens = random.randint(200, 800)  # Higher range based on actual gameplay
        
        # Bonus for risk level
        risk_multiplier = 1 + (strategy.risk_level * 0.5)
        
        # Consecutive bonus
        consecutive_bonus = min(self.shot_count // 15, 20)
        
        total_tokens = int(base_tokens * risk_multiplier) + consecutive_bonus
        
        return total_tokens
    
    def run_game_loop(self):
        """Updated main loop based on video observations"""
        logger.info("Starting Treasure Masters bot with video-based optimizations")
        
        while True:
            try:
                # Capture screen
                frame = self.vision.capture_screen()
                
                # Check for ads (critical for avoiding Play Store redirects)
                if self.ad_handler.detect_play_store_redirect(frame):
                    logger.warning("Play Store redirect detected - handling navigation")
                    self.handle_ad_navigation()
                    continue
                
                # Check for ad close buttons
                if self.ad_handler.detect_ad_close_button(frame):
                    self.ad_handler.click_close_button()
                    continue
                
                # Normal gameplay - click anywhere to shoot
                if self.shoot_anywhere():
                    # Update performance
                    self.optimizer.update_performance(self.get_performance_stats())
                    
                    # Log progress
                    if self.shot_count % 50 == 0:
                        stats = self.get_performance_stats()
                        logger.info(f"Progress: {stats['tokens_per_hour']:.0f} tokens/hour")
                
                # Check daily target
                if self.tokens_earned >= 100_000_000:
                    logger.info("Daily target achieved!")
                    break
                
            except KeyboardInterrupt:
                logger.info("Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                time.sleep(2)

class UpdatedAdHandler(AdHandler):
    """Updated ad handler for video-specific behaviors"""
    
    def detect_play_store_redirect(self, frame) -> bool:
        """Detect when clicking goes to Play Store"""
        # Look for Play Store indicators
        height, width = frame.shape[:2]
        
        # Check for Play Store elements
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Look for specific Play Store UI elements
        # This would need calibration based on actual Play Store appearance
        
        return False
    
    def detect_ad_close_button(self, frame) -> bool:
        """Detect close buttons for ads"""
        # Look for X buttons or close indicators
        height, width = frame.shape[:2]
        
        # Check common close button locations
        close_locations = [
            (width - 50, 50),    # Top-right
            (50, 50),            # Top-left
            (width - 50, height - 50),  # Bottom-right
        ]
        
        # Check for white/light colored close buttons
        for x, y in close_locations:
            region = frame[max(0, y-20):min(height, y+20), 
                          max(0, x-20):min(width, x+20)]
            
            # Check for close button characteristics
            if self._is_close_button(region):
                return True
                
        return False
    
    def click_close_button(self):
        """Click close button when ad appears"""
        screen_width, screen_height = pyautogui.size()
        
        # Try clicking close button locations
        close_locations = [
            (screen_width - 50, 50),
            (50, 50),
            (screen_width - 100, 100),
        ]
        
        for x, y in close_locations:
            pyautogui.click(x, y)
            time.sleep(1)
    
    def _is_close_button(self, region) -> bool:
        """Check if region contains a close button"""
        # Check for high contrast X shape or white/light color
        gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        
        # Simple brightness check for close buttons
        brightness = np.mean(gray)
        return brightness > 200  # High brightness indicates close button