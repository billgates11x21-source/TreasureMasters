# Overview

The Treasure Masters Automation Bot is a sophisticated computer vision and machine learning-powered system designed to automatically play the mobile game "Treasure Masters" to maximize token earnings. The bot targets earning 100 million tokens per day through intelligent gameplay automation, featuring advanced obstacle detection, ad handling, and performance optimization.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Components

**Game Controller Architecture**: The system uses a controller-based pattern with two implementations - a standard `GameController` for basic gameplay and an `UpdatedGameController` that incorporates actual gameplay observations. The controller manages the main game loop, coordinates all subsystems, and maintains game state including shot timing, token tracking, and failure recovery.

**Computer Vision System**: Built on OpenCV, the vision system handles real-time screen capture using MSS (Multi-Screen Capture), target detection through Hough circle transforms, obstacle and arrow detection, and safe zone calculation for optimal shooting angles. The system processes game frames to identify circular targets, existing arrows, and potential collision paths.

**Ad Handling System**: A dedicated subsystem detects and automatically handles game advertisements that interrupt gameplay. It includes template matching for close buttons, Play Store redirect detection and avoidance, multi-stage ad sequence handling, and automatic recovery to return to normal gameplay after ad interactions.

**Token Optimization Engine**: An AI-powered optimization system that dynamically adjusts gameplay strategies based on performance metrics. It manages multiple optimization strategies with different risk levels, monitors success rates and tokens per hour, automatically switches between strategies based on performance, and implements cooldown periods to avoid detection.

**Configuration Management**: A centralized configuration system using dataclasses that supports JSON serialization for persistent settings, runtime parameter adjustment, and separate configurations for different deployment environments.

**Performance Monitoring**: Real-time system monitoring tracks CPU and memory usage, bot performance metrics, token earning rates, and success/failure ratios. The monitoring system runs in a separate thread and provides comprehensive logging and statistics.

## Design Patterns

**Strategy Pattern**: Multiple optimization strategies (safe, moderate, aggressive) that can be dynamically switched based on performance metrics and detection risk.

**Observer Pattern**: Performance monitoring system that observes game controller state and provides real-time feedback for optimization decisions.

**Template Method**: Game controller defines the main gameplay loop structure while allowing specific implementations to customize behavior for different gameplay scenarios.

**Factory Pattern**: Vision system creates different types of detection objects (targets, obstacles, arrows) based on screen analysis results.

## Data Flow

The bot follows a continuous cycle: screen capture → computer vision analysis → decision making → action execution → performance monitoring → strategy optimization. The vision system captures and analyzes game screens, the controller processes this information to make shooting decisions, actions are executed through PyAutoGUI, and the monitoring system tracks results to inform future optimizations.

## Error Handling and Recovery

The system implements robust error handling with automatic recovery from game interruptions, graceful degradation when vision detection fails, comprehensive logging for debugging and analysis, and automatic strategy adjustment when performance drops below thresholds.

# External Dependencies

**Computer Vision**: OpenCV (opencv-python) for image processing and target detection, NumPy for numerical operations and array manipulation, MSS for efficient screen capture across multiple platforms.

**Automation**: PyAutoGUI for mouse clicking and screen interaction, PynInput for advanced input control and event handling.

**System Monitoring**: psutil for system resource monitoring and performance tracking, providing CPU, memory, and process statistics.

**Scientific Computing**: SciPy for advanced mathematical operations in trajectory calculations, Matplotlib for performance visualization and reporting.

**Core Python**: Pillow (PIL) for image format handling and manipulation, ensuring compatibility with various image formats and providing additional image processing capabilities.

**Development Tools**: The system includes logging, JSON configuration management, threading for concurrent operations, and comprehensive error handling throughout all components.