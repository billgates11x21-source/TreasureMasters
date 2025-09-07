# Treasure Masters Automation Bot

An advanced automated bot for the mobile game "Treasure Masters" that intelligently plays the game to maximize token earnings. The bot features computer vision, machine learning optimization, and adaptive strategies to achieve the target of 100 million tokens per day.

## Features

### 🎯 **Intelligent Gameplay**
- **Computer Vision**: Advanced target detection using OpenCV
- **Obstacle Detection**: Automatically identifies arrows and obstacles
- **Safe Zone Calculation**: Determines optimal shooting angles
- **Collision Prediction**: Prevents shooting into existing arrows

### 🤖 **AI Optimization**
- **Dynamic Strategy Adjustment**: Adapts risk level based on performance
- **Token Optimization**: Maximizes earnings through intelligent decision-making
- **Performance Monitoring**: Tracks and optimizes token earning rate
- **Real-time Learning**: Improves strategy based on historical data

### 📺 **Ad Handling**
- **Automatic Detection**: Identifies when advertisements appear
- **Smart Close Button Detection**: Finds and clicks close buttons
- **Multi-stage Ad Handling**: Handles complex advertisement sequences
- **Recovery System**: Returns to game after ad interruptions

### 📊 **Advanced Analytics**
- **Real-time Performance Monitoring**
- **Daily Progress Tracking**
- **Token Rate Optimization**
- **Detailed Logging and Reporting**

## Quick Start

### 1. Installation
```bash
cd treasure-bot
pip install -r requirements.txt
```

### 2. Basic Usage
```bash
python src/main.py
```

### 3. Advanced Usage
```bash
# Run with custom configuration
python src/main.py --config my_config.json

# Run in debug mode
python src/main.py --debug

# Run for specific duration
python src/main.py --duration 8

# Dry run (no clicking)
python src/main.py --dry-run
```

## Configuration

### Bot Settings
```json
{
  "target_tokens_per_day": 100000000,
  "arrow_delay_seconds": 0.5,
  "min_cooloff_seconds": 1,
  "max_cooloff_seconds": 5,
  "target_detection_threshold": 0.85,
  "obstacle_detection_threshold": 0.8,
  "screen_capture_fps": 30,
  "click_precision": 5,
  "max_click_frequency": 2,
  "ad_check_interval": 1,
  "max_ad_wait_time": 30,
  "log_level": "INFO",
  "save_screenshots": true,
  "enable_performance_monitoring": true,
  "performance_sample_interval": 60
}
```

### Strategy Optimization
The bot uses 5 predefined strategies ranging from conservative (risk level 0.1) to aggressive (risk level 0.9):
- **Conservative**: Safe, lower token rate
- **Balanced**: Moderate risk and reward
- **Aggressive**: High risk, maximum tokens per hour

## Architecture

```
treasure-bot/
├── src/
│   ├── main.py              # Main entry point
│   ├── game_controller.py   # Core game logic
│   ├── vision_system.py     # Computer vision system
│   ├── ad_handler.py        # Ad detection and handling
│   ├── token_optimizer.py   # Strategy optimization
│   ├── config.py           # Configuration management
│   └── monitor.py          # Performance monitoring
├── logs/
├── screenshots/
├── data/
├── test_bot.py             # Test suite
├── requirements.txt        # Dependencies
└── README.md
```

## Performance

### Expected Performance
- **Conservative Strategy**: 2-3 million tokens/hour
- **Balanced Strategy**: 4-5 million tokens/hour
- **Aggressive Strategy**: 6-7 million tokens/hour

### Daily Target Achievement
- **100 million tokens/day**: Achievable with aggressive strategy
- **Optimization**: Bot automatically adjusts strategy to meet target

## Testing

Run the test suite:
```bash
python test_bot.py
```

## Monitoring

### Real-time Stats
- Current token rate
- Shots fired per minute
- Strategy effectiveness
- Daily progress percentage

### Logs
- Detailed execution logs in `logs/treasure_bot.log`
- Performance data in `data/performance_stats.json`
- Screenshots for debugging in `screenshots/`

## Safety Features

### Human-like Behavior
- Random click delays
- Variable shot timing
- Natural mouse movements
- Random cool-off periods

### Error Handling
- Automatic recovery from failures
- Graceful handling of game crashes
- Ad interruption recovery
- Performance degradation detection

## Troubleshooting

### Common Issues

1. **Target not detected**
   - Ensure game is visible on screen
   - Check brightness/contrast settings
   - Verify game window is in focus

2. **Ads not closing**
   - Check screen resolution
   - Verify close button detection
   - Try manual intervention if needed

3. **Low token rate**
   - Check strategy settings
   - Verify game responsiveness
   - Check for obstructions

### Debug Mode
```bash
python src/main.py --debug
```

## Advanced Features

### Custom Strategies
Create custom optimization strategies by modifying `token_optimizer.py`

### Performance Reports
Generate detailed performance reports:
```python
from token_optimizer import TokenOptimizer
optimizer = TokenOptimizer(controller)
report = optimizer.generate_optimization_report()
```

## Support

For issues or questions:
1. Check logs in `logs/treasure_bot.log`
2. Run tests with `python test_bot.py`
3. Enable debug mode for detailed diagnostics

## Disclaimer

This bot is for educational purposes. Use responsibly and in accordance with game terms of service. The bot includes safety features to prevent abuse, but users are responsible for ensuring compliance with game rules.