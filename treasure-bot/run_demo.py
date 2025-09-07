#!/usr/bin/env python3
"""
Treasure Masters Bot - Demo Mode
Runs a safe demonstration without actual clicking
"""

import os
import sys
import time
import logging
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import config
from game_controller import GameController

def setup_demo():
    """Setup demo configuration"""
    config.target_tokens_per_day = 1000000  # Lower for demo
    config.log_level = "DEBUG"
    config.save_screenshots = True
    
    # Create demo directories
    Path("logs").mkdir(exist_ok=True)
    Path("screenshots").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    
    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/demo.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def run_demo():
    """Run bot in demo mode"""
    print("=" * 60)
    print("TREASURE MASTERS BOT - DEMO MODE")
    print("=" * 60)
    print()
    print("This demo shows the bot architecture without actual clicking.")
    print("The bot will simulate the treasure masters gameplay.")
    print()
    
    setup_demo()
    
    # Create controller
    controller = GameController()
    
    # Show configuration
    print("Configuration:")
    print(f"  Target tokens per day: {config.target_tokens_per_day:,}")
    print(f"  Arrow delay: {config.arrow_delay_seconds}s")
    print(f"  Cool-off range: {config.min_cooloff_seconds}s - {config.max_cooloff_seconds}s")
    print()
    
    # Show strategies
    print("Available Strategies:")
    strategies = controller.optimizer.strategies
    for i, strategy in enumerate(strategies, 1):
        print(f"  {i}. Risk Level {strategy.risk_level} - "
              f"Cool-off: {strategy.min_cooloff}-{strategy.max_cooloff}s")
    print()
    
    # Show current stats
    stats = controller.get_performance_stats()
    print("Current Performance:")
    print(f"  Strategy: Risk Level {stats['current_strategy']['risk_level']}")
    print(f"  Projected tokens/hour: {stats['tokens_per_hour']:.0f}")
    print()
    
    # Simulate some shots
    print("Simulating bot operation...")
    for i in range(10):
        tokens = controller.calculate_tokens_earned()
        controller.tokens_earned += tokens
        controller.shot_count += 1
        
        print(f"Shot {i+1}: +{tokens} tokens (Total: {controller.tokens_earned})")
        time.sleep(0.5)
    
    # Final report
    stats = controller.get_performance_stats()
    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print(f"Total shots simulated: {stats['total_shots']}")
    print(f"Total tokens earned: {stats['total_tokens']}")
    print(f"Tokens per hour: {stats['tokens_per_hour']:.0f}")
    print()
    print("Bot is ready for actual use!")
    print("Run: python src/main.py")

if __name__ == '__main__':
    run_demo()