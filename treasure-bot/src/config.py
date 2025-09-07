import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, Any
import logging

@dataclass
class BotConfig:
    # Game settings
    target_tokens_per_day: int = 100_000_000
    arrow_delay_seconds: float = 0.5
    min_cooloff_seconds: int = 1
    max_cooloff_seconds: int = 5
    
    # Vision settings
    target_detection_threshold: float = 0.85
    obstacle_detection_threshold: float = 0.8
    screen_capture_fps: int = 30
    
    # Clicking settings
    click_precision: int = 5  # pixels
    max_click_frequency: int = 2  # clicks per second
    
    # Ad handling
    ad_check_interval: int = 1  # seconds
    max_ad_wait_time: int = 30  # seconds
    
    # Logging
    log_level: str = "INFO"
    save_screenshots: bool = True
    
    # Performance
    enable_performance_monitoring: bool = True
    performance_sample_interval: int = 60  # seconds
    
    def save(self, filename: str = "config.json"):
        """Save configuration to file"""
        with open(filename, 'w') as f:
            json.dump(asdict(self), f, indent=2)
    
    @classmethod
    def load(cls, filename: str = "config.json"):
        """Load configuration from file"""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data = json.load(f)
            return cls(**data)
        return cls()

# Global configuration
config = BotConfig.load()

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)