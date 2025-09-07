# 🎮 Treasure Masters Bot - Usage Instructions

## What This Bot Does
This is an automation bot that plays the mobile game "Treasure Masters" for you automatically to earn tokens.

## How To Use (Step by Step)

### Step 1: Install the Game
- Download and install "Treasure Masters" game on your device
- Make sure the game runs properly

### Step 2: Run the Bot
```bash
# From the treasure-bot directory
python src/main.py
```

### Step 3: Position Your Game
- Open Treasure Masters on your screen
- Make sure the game window is visible
- The bot will automatically detect the game and start playing

## Important Notes

### ⚠️ This Bot Requires:
1. **The actual Treasure Masters game** installed and running
2. **A desktop environment** with display (Windows/Mac/Linux with GUI)
3. **Screen access** for the bot to see and click the game

### 🖥️ Why No Dashboard in Replit?
This is a **desktop automation tool**, not a web application. It:
- Takes screenshots of your screen
- Analyzes the game visually
- Automatically clicks to play

**Replit's cloud environment** doesn't have:
- A real display to show games
- Access to external mobile games
- Desktop interaction capabilities

## Recommended Setup

### For Real Usage:
1. **Download this project** to your local computer
2. **Install Python** and dependencies locally
3. **Install Treasure Masters** game
4. **Run the bot** from your desktop

### Commands:
```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot (make sure game is open)
cd treasure-bot
python src/main.py

# Run in debug mode
python src/main.py --debug

# Test run (no clicking)
python src/main.py --dry-run
```

## What The Bot Does Automatically
- 🎯 Detects targets in the game
- 🏹 Calculates optimal shooting angles  
- 🤖 Clicks automatically to fire arrows
- 📊 Optimizes strategy for maximum tokens
- 📺 Handles advertisements automatically
- 📈 Tracks performance and earnings

## Troubleshooting
- **"Target not detected"** = Game not visible or not running
- **"No display"** = Needs desktop environment, not cloud
- **"Permission denied"** = Enable accessibility permissions for screen capture