import time
import random
import logging
from typing import Dict, List, Tuple
from dataclasses import dataclass
import json
import os

@dataclass
class OptimizationStrategy:
    min_cooloff: float
    max_cooloff: float
    click_frequency: float
    risk_level: float  # 0.0 = very safe, 1.0 = aggressive
    success_rate: float = 0.0
    tokens_per_hour: float = 0.0

class TokenOptimizer:
    """Optimize token earning strategies based on performance"""
    
    def __init__(self, controller):
        self.controller = controller
        self.strategies = self._load_strategies()
        self.current_strategy = self.strategies[0]  # Start with safest
        self.performance_history = []
        self.optimization_interval = 300  # 5 minutes
        
    def _load_strategies(self) -> List[OptimizationStrategy]:
        """Load predefined optimization strategies"""
        return [
            OptimizationStrategy(
                min_cooloff=2.0,
                max_cooloff=5.0,
                click_frequency=1.0,
                risk_level=0.1
            ),
            OptimizationStrategy(
                min_cooloff=1.5,
                max_cooloff=4.0,
                click_frequency=1.5,
                risk_level=0.3
            ),
            OptimizationStrategy(
                min_cooloff=1.0,
                max_cooloff=3.0,
                click_frequency=2.0,
                risk_level=0.5
            ),
            OptimizationStrategy(
                min_cooloff=0.5,
                max_cooloff=2.0,
                click_frequency=2.5,
                risk_level=0.7
            ),
            OptimizationStrategy(
                min_cooloff=0.3,
                max_cooloff=1.5,
                click_frequency=3.0,
                risk_level=0.9
            )
        ]
    
    def update_performance(self, stats: Dict):
        """Update performance tracking"""
        self.performance_history.append({
            'timestamp': time.time(),
            'tokens_per_hour': stats.get('tokens_per_hour', 0),
            'shots_per_minute': stats.get('shots_per_minute', 0),
            'success_rate': stats.get('shots_per_minute', 0) / 60  # Simplified
        })
        
        # Keep only last hour of data
        cutoff_time = time.time() - 3600
        self.performance_history = [
            h for h in self.performance_history 
            if h['timestamp'] > cutoff_time
        ]
        
        # Save to file
        self._save_performance()
    
    def _save_performance(self):
        """Save performance data to file"""
        try:
            with open('data/performance_data.json', 'w') as f:
                json.dump(self.performance_history, f, indent=2)
        except Exception as e:
            logging.error(f"Error saving performance data: {e}")
    
    def optimize_strategy(self) -> OptimizationStrategy:
        """Select best strategy based on performance"""
        if not self.performance_history:
            return self.strategies[0]
        
        # Calculate average performance for each strategy
        strategy_performance = {}
        
        for strategy in self.strategies:
            relevant_history = [
                h for h in self.performance_history
                if abs(h.get('risk_level', 0) - strategy.risk_level) < 0.1
            ]
            
            if relevant_history:
                avg_tokens = sum(h['tokens_per_hour'] for h in relevant_history) / len(relevant_history)
                strategy_performance[strategy.risk_level] = avg_tokens
        
        # Select best performing strategy
        if strategy_performance:
            best_risk = max(strategy_performance, key=strategy_performance.get)
            best_strategy = next(s for s in self.strategies if abs(s.risk_level - best_risk) < 0.1)
            
            logging.info(f"Optimized strategy: risk level {best_strategy.risk_level}")
            return best_strategy
        
        return self.current_strategy
    
    def calculate_daily_target_progress(self) -> Dict:
        """Calculate progress toward daily target"""
        current_stats = self.controller.get_performance_stats()
        tokens_per_hour = current_stats.get('tokens_per_hour', 0)
        total_tokens = current_stats.get('total_tokens', 0)
        
        # Calculate remaining tokens needed
        remaining_tokens = max(0, 100_000_000 - total_tokens)
        
        # Calculate estimated completion time
        if tokens_per_hour > 0:
            hours_remaining = remaining_tokens / tokens_per_hour
        else:
            hours_remaining = float('inf')
        
        # Calculate optimal strategy needed
        hours_in_day = 24
        required_rate = remaining_tokens / max(hours_in_day - current_stats.get('runtime_minutes', 0) / 60, 1)
        
        return {
            'total_earned': total_tokens,
            'remaining': remaining_tokens,
            'current_rate': tokens_per_hour,
            'required_rate': required_rate,
            'hours_remaining': hours_remaining,
            'completion_probability': min(1.0, tokens_per_hour / required_rate if required_rate > 0 else 0)
        }
    
    def adjust_for_peak_performance(self):
        """Adjust strategy for peak token earning"""
        progress = self.calculate_daily_target_progress()
        
        # If we're behind target, increase aggression
        if progress['required_rate'] > progress['current_rate']:
            # Move to more aggressive strategy
            current_index = self.strategies.index(self.current_strategy)
            if current_index < len(self.strategies) - 1:
                self.current_strategy = self.strategies[current_index + 1]
                logging.info(f"Increased aggression: {self.current_strategy.risk_level}")
        
        # If we're ahead, can afford to be safer
        elif progress['current_rate'] > progress['required_rate'] * 1.2:
            current_index = self.strategies.index(self.current_strategy)
            if current_index > 0:
                self.current_strategy = self.strategies[current_index - 1]
                logging.info(f"Decreased aggression: {self.current_strategy.risk_level}")
    
    def generate_optimization_report(self) -> Dict:
        """Generate comprehensive optimization report"""
        if not self.performance_history:
            return {}
        
        # Calculate statistics
        tokens_per_hour = [h['tokens_per_hour'] for h in self.performance_history]
        success_rates = [h['success_rate'] for h in self.performance_history]
        
        return {
            'total_sessions': len(self.performance_history),
            'peak_tokens_per_hour': max(tokens_per_hour) if tokens_per_hour else 0,
            'average_tokens_per_hour': sum(tokens_per_hour) / len(tokens_per_hour) if tokens_per_hour else 0,
            'average_success_rate': sum(success_rates) / len(success_rates) if success_rates else 0,
            'current_strategy': {
                'risk_level': self.current_strategy.risk_level,
                'min_cooloff': self.current_strategy.min_cooloff,
                'max_cooloff': self.current_strategy.max_cooloff,
                'click_frequency': self.current_strategy.click_frequency
            },
            'daily_progress': self.calculate_daily_target_progress()
        }