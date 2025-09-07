#!/bin/bash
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
