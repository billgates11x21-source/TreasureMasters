import time
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any
import threading
import psutil
import os

class BotMonitor:
    """Monitor bot performance and system resources"""
    
    def __init__(self, controller):
        self.controller = controller
        self.running = False
        self.monitor_thread = None
        self.stats_file = "data/performance_stats.json"
        self.last_stats = {}
        
    def start_monitoring(self):
        """Start performance monitoring"""
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join()
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                # Collect system stats
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                
                # Collect bot stats
                bot_stats = self.controller.get_performance_stats()
                
                # Combine stats
                current_stats = {
                    'timestamp': datetime.now().isoformat(),
                    'cpu_percent': cpu_percent,
                    'memory_percent': memory.percent,
                    'memory_available_gb': memory.available / (1024**3),
                    **bot_stats
                }
                
                # Save to file
                self._save_stats(current_stats)
                self.last_stats = current_stats
                
                time.sleep(60)  # Monitor every minute
                
            except Exception as e:
                logging.error(f"Error in monitoring: {e}")
    
    def _save_stats(self, stats: Dict[str, Any]):
        """Save stats to file"""
        try:
            # Load existing stats
            all_stats = []
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r') as f:
                    all_stats = json.load(f)
            
            # Add new stats
            all_stats.append(stats)
            
            # Keep only last 24 hours of data
            cutoff_time = datetime.now() - timedelta(hours=24)
            all_stats = [
                s for s in all_stats 
                if datetime.fromisoformat(s['timestamp']) > cutoff_time
            ]
            
            # Save back to file
            with open(self.stats_file, 'w') as f:
                json.dump(all_stats, f, indent=2)
                
        except Exception as e:
            logging.error(f"Error saving stats: {e}")
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate performance report"""
        if not os.path.exists(self.stats_file):
            return {}
        
        try:
            with open(self.stats_file, 'r') as f:
                stats = json.load(f)
            
            if not stats:
                return {}
            
            # Calculate averages
            cpu_avg = sum(s['cpu_percent'] for s in stats) / len(stats)
            memory_avg = sum(s['memory_percent'] for s in stats) / len(stats)
            tokens_avg = sum(s['tokens_per_hour'] for s in stats) / len(stats)
            
            # Find peak performance
            peak_tokens = max(s['tokens_per_hour'] for s in stats)
            
            return {
                'total_runtime_hours': len(stats) / 60,
                'average_cpu_percent': cpu_avg,
                'average_memory_percent': memory_avg,
                'average_tokens_per_hour': tokens_avg,
                'peak_tokens_per_hour': peak_tokens,
                'total_tokens_earned': stats[-1]['total_tokens'] if stats else 0,
                'shots_fired': stats[-1]['total_shots'] if stats else 0,
                'efficiency_ratio': tokens_avg / 1000  # tokens per 1000 shots
            }
            
        except Exception as e:
            logging.error(f"Error generating report: {e}")
            return {}