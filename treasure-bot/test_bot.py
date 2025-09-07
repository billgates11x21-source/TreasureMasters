#!/usr/bin/env python3
"""
Test suite for Treasure Masters Bot
"""

import unittest
import numpy as np
from pathlib import Path
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from vision_system import VisionSystem, TargetInfo
from game_controller import GameController
from ad_handler import AdHandler
from token_optimizer import TokenOptimizer, OptimizationStrategy

class TestVisionSystem(unittest.TestCase):
    def setUp(self):
        self.vision = VisionSystem()
    
    def test_target_detection(self):
        """Test target detection with synthetic data"""
        # Create synthetic frame with target
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw target circle
        cv2 = __import__('cv2')
        cv2.circle(frame, (320, 240), 100, (255, 255, 255), 5)
        
        target = self.vision.detect_target(frame)
        self.assertIsNotNone(target)
        self.assertEqual(target[0], 320)
        self.assertEqual(target[1], 240)
        self.assertEqual(target[2], 100)
    
    def test_safe_zone_calculation(self):
        """Test safe zone calculation logic"""
        target_center = (320, 240)
        target_radius = 100
        
        # Create some blocking positions
        arrows = [(320 + 100, 240)]  # Arrow at 0 degrees
        obstacles = [(320, 240 + 100)]  # Obstacle at 90 degrees
        
        safe_zones = self.vision.calculate_safe_zones(
            target_center, target_radius, arrows, obstacles
        )
        
        self.assertIsInstance(safe_zones, list)
        self.assertTrue(len(safe_zones) > 0)

class TestGameController(unittest.TestCase):
    def setUp(self):
        self.controller = GameController()
    
    def test_shot_angle_calculation(self):
        """Test shot angle calculation"""
        target_info = TargetInfo(
            center=(320, 240),
            radius=100,
            rotation_angle=0,
            arrows=[],
            obstacles=[],
            safe_zones=[(45, 135)]
        )
        
        angle = self.controller.calculate_shot_angle(target_info)
        self.assertIsNotNone(angle)
        self.assertAlmostEqual(angle, 90, delta=10)
    
    def test_performance_stats(self):
        """Test performance statistics calculation"""
        stats = self.controller.get_performance_stats()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_shots', stats)
        self.assertIn('tokens_per_hour', stats)

class TestAdHandler(unittest.TestCase):
    def setUp(self):
        self.handler = AdHandler()
    
    def test_close_button_detection(self):
        """Test close button detection"""
        # Create synthetic frame with close button
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw red close button
        cv2 = __import__('cv2')
        cv2.circle(frame, (600, 40), 20, (0, 0, 255), -1)
        
        buttons = self.handler._find_close_buttons(frame)
        self.assertTrue(len(buttons) > 0)

class TestTokenOptimizer(unittest.TestCase):
    def setUp(self):
        self.controller = GameController()
        self.optimizer = TokenOptimizer(self.controller)
    
    def test_strategy_loading(self):
        """Test strategy loading"""
        self.assertTrue(len(self.optimizer.strategies) > 0)
        self.assertIsInstance(self.optimizer.strategies[0], OptimizationStrategy)
    
    def test_daily_progress_calculation(self):
        """Test daily target progress calculation"""
        progress = self.optimizer.calculate_daily_target_progress()
        self.assertIsInstance(progress, dict)
        self.assertIn('total_earned', progress)
        self.assertIn('remaining', progress)

class TestIntegration(unittest.TestCase):
    def test_full_pipeline(self):
        """Test full bot pipeline"""
        # This would be a more comprehensive test
        pass

def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTest(loader.loadTestsFromTestCase(TestVisionSystem))
    suite.addTest(loader.loadTestsFromTestCase(TestGameController))
    suite.addTest(loader.loadTestsFromTestCase(TestAdHandler))
    suite.addTest(loader.loadTestsFromTestCase(TestTokenOptimizer))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    print("Running Treasure Masters Bot Tests...")
    success = run_tests()
    
    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)