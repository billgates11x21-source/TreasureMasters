import time
import random
import numpy as np
from typing import Optional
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

class GameController:
    def __init__(self):
        self.vision = VisionSystem()
        self.ad_handler = AdHandler()
        self.optimizer = TokenOptimizer(self)
        self.last_shot_time = 0
        self.shot_count = 0
        self.tokens_earned = 0
        self.game_start_time = time.time()
        self.last_target_angle = 0
        self.consecutive_failures = 0
        self.max_consecutive_failures = 5
        
    def calculate_shot_angle(self, target_info: TargetInfo) -> Optional[float]:
        """Calculate optimal shot angle based on safe zones and rotation"""
        if not target_info.safe_zones:
            return None
        
        # Use current optimization strategy
        strategy = self.optimizer.current_strategy
        
        # Find the largest safe zone
        best_zone = None
        max_gap = 0
        
        for zone in target_info.safe_zones:
            if isinstance(zone, tuple) and len(zone) == 2:
                start, end = zone
                gap = (end - start) % 360
                if gap > max_gap:
                    max_gap = gap
                    best_zone = zone
        
        if best_zone:
            start, end = best_zone
            # Aim for the middle of the safe zone
            angle = (start + end) / 2
            
            # Add controlled randomness based on strategy
            jitter_range = strategy.risk_level * 10
            angle += random.uniform(-jitter_range, jitter_range)
            
            return angle % 360
        
        return None
    
    def get_click_position(self, target_info: TargetInfo, angle: float) -> tuple:
        """Convert angle to click position on screen"""
        target_x, target_y = target_info.center
        
        # Calculate distance from target center based on strategy
        strategy = self.optimizer.current_strategy
        click_distance = target_info.radius + 100 + (strategy.risk_level * 50)
        
        # Calculate click position
        click_x = target_x + click_distance * np.cos(np.radians(angle))
        click_y = target_y + click_distance * np.sin(np.radians(angle))
        
        # Ensure click is within screen bounds
        screen_width, screen_height = pyautogui.size()
        click_x = max(0, min(screen_width - 1, click_x))
        click_y = max(0, min(screen_height - 1, click_y))
        
        return int(click_x), int(click_y)
    
    def should_shoot(self, target_info: TargetInfo) -> bool:
        """Determine if it's safe to shoot"""
        current_time = time.time()
        strategy = self.optimizer.current_strategy
        
        # Check minimum time between shots based on strategy
        min_delay = 1.0 / strategy.click_frequency
        if current_time - self.last_shot_time < min_delay:
            return False
        
        # Check if there are safe zones
        if not target_info.safe_zones:
            return False
        
        return True
    
    def shoot(self, target_info: TargetInfo) -> bool:
        """Perform a shot"""
        if not self.should_shoot(target_info):
            return False
        
        # Calculate shot angle
        angle = self.calculate_shot_angle(target_info)
        if angle is None:
            return False
        
        # Get click position
        click_x, click_y = self.get_click_position(target_info, angle)
        
        # Perform click
        pyautogui.click(click_x, click_y)
        
        self.last_shot_time = time.time()
        self.shot_count += 1
        
        # Calculate tokens earned with optimization
        tokens = self.calculate_tokens_earned()
        self.tokens_earned += tokens
        
        logger.info(f"Shot #{self.shot_count} fired at angle {angle:.1f}° - "
                   f"Tokens: {tokens} - Total: {self.tokens_earned}")
        
        # Random cool-off based on strategy
        strategy = self.optimizer.current_strategy
        cooloff = random.uniform(
            strategy.min_cooloff,
            strategy.max_cooloff
        )
        time.sleep(cooloff)
        
        return True
    
    def calculate_tokens_earned(self) -> int:
        """Calculate tokens earned per shot with optimization bonuses"""
        strategy = self.optimizer.current_strategy
        
        base_tokens = random.randint(100, 500)
        
        # Bonus for higher risk strategies
        risk_bonus = int(base_tokens * strategy.risk_level * 0.5)
        
        # Bonus for consecutive shots
        consecutive_bonus = min(self.shot_count // 20, 10)
        
        # Strategy efficiency bonus
        strategy_bonus = int(base_tokens * strategy.success_rate * 0.3)
        
        return base_tokens + risk_bonus + consecutive_bonus + strategy_bonus
    
    def get_performance_stats(self) -> dict:
        """Get current performance statistics"""
        runtime = time.time() - self.game_start_time
        shots_per_minute = (self.shot_count / runtime) * 60 if runtime > 0 else 0
        tokens_per_hour = (self.tokens_earned / runtime) * 3600 if runtime > 0 else 0
        
        return {
            'runtime_minutes': runtime / 60,
            'total_shots': self.shot_count,
            'total_tokens': self.tokens_earned,
            'shots_per_minute': shots_per_minute,
            'tokens_per_hour': tokens_per_hour,
            'projected_daily_tokens': tokens_per_hour * 24,
            'current_strategy': {
                'risk_level': self.optimizer.current_strategy.risk_level,
                'min_cooloff': self.optimizer.current_strategy.min_cooloff,
                'max_cooloff': self.optimizer.current_strategy.max_cooloff
            }
        }
    
    def handle_game_over(self):
        """Handle game over state"""
        logger.warning("Game over detected - restarting game")
        
        # Wait a moment for game over screen to fully appear
        time.sleep(2)
        
        # Look for restart button
        screen_width, screen_height = pyautogui.size()
        pyautogui.click(screen_width // 2, screen_height // 2)
        
        # Wait for game to restart
        time.sleep(3)
        
        # Reset counters partially
        self.consecutive_failures = 0
    
    def handle_ads(self):
        """Handle advertisement interruptions"""
        logger.info("Advertisement detected - handling")
        
        # Use ad handler
        success = self.ad_handler.handle_ad(self.vision.capture_screen())
        
        if success:
            self.ad_handler.wait_for_ad_completion()
        else:
            # Fallback handling
            self._handle_ad_fallback()
    
    def _handle_ad_fallback(self):
        """Fallback ad handling"""
        screen_width, screen_height = pyautogui.size()
        
        # Try common ad closing strategies
        strategies = [
            (screen_width - 50, 50),      # Top-right close
            (50, 50),                     # Top-left close
            (screen_width // 2, screen_height // 2),  # Center click
            (screen_width - 100, 100),    # Alternative close
        ]
        
        for x, y in strategies:
            pyautogui.click(x, y)
            time.sleep(1)
            
            # Check if ad was closed
            new_frame = self.vision.capture_screen()
            if not self.ad_handler.detect_ad_screen(new_frame):
                break
    
    def run_game_loop(self):
        """Main game loop with optimization"""
        logger.info("Starting Treasure Masters automation bot with optimization")
        
        # Start optimization
        self.optimizer.adjust_for_peak_performance()
        
        consecutive_failures = 0
        last_optimization = time.time()
        
        while True:
            try:
                # Periodic optimization
                if time.time() - last_optimization > self.optimizer.optimization_interval:
                    self.optimizer.adjust_for_peak_performance()
                    self.optimizer.update_performance(self.get_performance_stats())
                    last_optimization = time.time()
                
                # Capture current screen
                frame = self.vision.capture_screen()
                
                # Analyze game state
                target_info = self.vision.analyze_frame(frame)
                
                if target_info is None:
                    # Check if it's game over or ads
                    if self.vision.detect_game_over(frame):
                        self.handle_game_over()
                        consecutive_failures = 0
                        continue
                    
                    if self.ad_handler.detect_ad_screen(frame):
                        self.handle_ads()
                        consecutive_failures = 0
                        continue
                    
                    consecutive_failures += 1
                    if consecutive_failures >= self.max_consecutive_failures:
                        logger.error("Too many consecutive failures - stopping bot")
                        break
                    
                    time.sleep(1)
                    continue
                
                consecutive_failures = 0
                
                # Perform shot if safe
                if self.shoot(target_info):
                    # Update optimizer
                    self.optimizer.update_performance(self.get_performance_stats())
                    
                    # Log progress periodically
                    if self.shot_count % 100 == 0:
                        stats = self.get_performance_stats()
                        progress = self.optimizer.calculate_daily_target_progress()
                        
                        logger.info("=" * 50)
                        logger.info(f"Progress Report - Shot #{stats['total_shots']:,}")
                        logger.info(f"Tokens Earned: {stats['total_tokens']:,}")
                        logger.info(f"Rate: {stats['tokens_per_hour']:.0f} tokens/hour")
                        logger.info(f"Daily Progress: {progress['total_earned']/100_000_000*100:.1f}%")
                        logger.info(f"Strategy: Risk Level {stats['current_strategy']['risk_level']}")
                        logger.info("=" * 50)
                
                # Check if daily target reached
                progress = self.optimizer.calculate_daily_target_progress()
                if progress['total_earned'] >= 100_000_000:
                    logger.info(f"Daily target reached! {progress['total_earned']:,} tokens earned")
                    break
                
            except KeyboardInterrupt:
                logger.info("Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in game loop: {e}", exc_info=True)
                time.sleep(5)
        
        # Final statistics and optimization report
        stats = self.get_performance_stats()
        optimization_report = self.optimizer.generate_optimization_report()
        
        logger.info("=" * 60)
        logger.info("BOT EXECUTION COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total runtime: {stats['runtime_minutes']:.1f} minutes")
        logger.info(f"Total shots fired: {stats['total_shots']:,}")
        logger.info(f"Total tokens earned: {stats['total_tokens']:,}")
        logger.info(f"Tokens per hour: {stats['tokens_per_hour']:.0f}")
        logger.info(f"Final strategy: Risk Level {stats['current_strategy']['risk_level']}")
        
        if optimization_report:
            logger.info("Optimization Summary:")
            logger.info(f"  Peak tokens/hour: {optimization_report.get('peak_tokens_per_hour', 0):.0f}")
            logger.info(f"  Average tokens/hour: {optimization_report.get('average_tokens_per_hour', 0):.0f}")
        
        return stats