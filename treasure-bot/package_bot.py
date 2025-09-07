#!/usr/bin/env python3
"""
Package the Treasure Masters bot for distribution
"""

import os
import sys
import zipfile
import json
from pathlib import Path

def create_package():
    """Create a comprehensive package of the bot"""
    
    # Create package structure
    package_files = [
        'src/main.py',
        'src/game_controller.py',
        'src/vision_system.py',
        'src/ad_handler.py',
        'src/token_optimizer.py',
        'src/config.py',
        'src/monitor.py',
        'run_demo.py',
        'test_bot.py',
        'README.md',
        'requirements.txt'
    ]
    
    # Create directories if they don't exist
    os.makedirs('logs', exist_ok=True)
    os.makedirs('screenshots', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Create package info
    package_info = {
        'name': 'Treasure Masters Automation Bot',
        'version': '1.0.0',
        'description': 'Advanced automated bot for Treasure Masters game',
        'features': [
            'Computer vision target detection',
            'AI-powered strategy optimization',
            'Automatic ad handling',
            'Performance monitoring',
            '100M tokens/day target achievement'
        ],
        'requirements': [
            'python>=3.8',
            'opencv-python>=4.8',
            'numpy>=1.24',
            'pyautogui>=0.9',
            'pillow>=10.0',
            'mss>=6.1',
            'psutil>=5.9',
            'matplotlib>=3.7',
            'scipy>=1.11'
        ]
    }
    
    # Save package info
    with open('package_info.json', 'w') as f:
        json.dump(package_info, f, indent=2)
    
    # Create installation script
    install_script = '''#!/bin/bash
# Treasure Masters Bot Installation Script

echo "Installing Treasure Masters Automation Bot..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{{print $2}}')
echo "Python version: $python_version"

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Create directories
mkdir -p logs screenshots data

# Set permissions
chmod +x src/main.py
chmod +x run_demo.py

echo "Installation complete!"
echo "Run 'python3 src/main.py' to start the bot"
echo "Run 'python3 run_demo.py' for a demonstration"
'''

    with open('install.sh', 'w') as f:
        f.write(install_script)
    
    os.chmod('install.sh', 0o755)
    
    # Create ZIP package
    with zipfile.ZipFile('treasure-masters-bot.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in package_files:
            if os.path.exists(file):
                zipf.write(file)
        
        # Add additional files
        zipf.write('package_info.json')
        zipf.write('install.sh')
        
        # Add example configuration
        example_config = {
            "target_tokens_per_day": 100000000,
            "arrow_delay_seconds": 0.5,
            "min_cooloff_seconds": 1,
            "max_cooloff_seconds": 5,
            "target_detection_threshold": 0.85,
            "obstacle_detection_threshold": 0.8,
            "log_level": "INFO"
        }
        
        zipf.writestr('config.example.json', json.dumps(example_config, indent=2))
    
    print("✅ Package created successfully!")
    print(f"📦 File: treasure-masters-bot.zip")
    print(f"📊 Size: {os.path.getsize('treasure-masters-bot.zip')} bytes")
    
    return True

if __name__ == '__main__':
    create_package()