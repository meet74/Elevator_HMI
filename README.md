# Elevator HMI

Luxury elevator Human-Machine Interface built with PySide6 for The Bentley residential building.

## Features

- 4-floor control system with 2x2 grid layout
- Multiple theme support (Roy Purple, Bentley Teal, Luxury Automotive)
- Real-time state machine with elevator simulator
- Smooth animations for button states
- Configurable database backend (SQLite or Null)
- Comprehensive logging system
- Type-safe core modules

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Configure the application using environment variables or `.env` file:

```bash
# Database
# Default is 'null' (in-memory, dev only): ALL settings reset on restart.
# Production MUST use sqlite - run_can.sh (the production launcher)
# exports ELEVATOR_DB_TYPE=sqlite and
# ELEVATOR_DB_PATH=/opt/elevator_hmi/elevator.db for exactly this reason.
ELEVATOR_DB_TYPE=null          # Options: null, sqlite
ELEVATOR_DB_PATH=elevator.db   # Path to SQLite database

# Logging
ELEVATOR_LOG_LEVEL=INFO        # DEBUG, INFO, WARNING, ERROR, CRITICAL
ELEVATOR_LOG_TO_FILE=false     # Log to file in addition to console
ELEVATOR_LOG_DIR=logs          # Directory for log files

# Simulator
ELEVATOR_SIMULATOR=true        # Enable/disable simulator
ELEVATOR_FLOOR_TIME=1.5        # Seconds per floor
ELEVATOR_DOOR_TIME=1.5         # Seconds for door operation

# UI
ELEVATOR_THEME=roy             # roy, bentley, luxury
ELEVATOR_FULLSCREEN=true       # Start in fullscreen mode
```

## Running

```bash
python main.py
```

## Architecture

```
elevator/
├── core/
│   ├── logging_config.py    # Centralized logging
│   ├── state_machine.py     # Elevator state machine
│   └── simulator.py         # Elevator simulator
├── db/
│   ├── database.py          # SQLite database
│   └── null_database.py     # No-op database
├── hardware/
│   ├── binary_protocol.py   # Binary protocol encoder
│   └── io_driver.py         # Hardware I/O driver
├── ui/
│   ├── components/          # Reusable UI components
│   │   ├── top_bar.py
│   │   ├── floor_display.py
│   │   ├── floor_control_panel.py
│   │   └── info_bar.py
│   ├── animations.py        # Animation utilities
│   ├── theme_manager.py     # Theme system
│   └── main_screen.py       # Main UI
├── config.py                # Configuration management
└── main.py                  # Application entry point
```

## Development

### Type Checking

```bash
mypy core/
```

### Log Levels

- **DEBUG**: Detailed state transitions, door operations
- **INFO**: Major events (floor arrival, simulator start)
- **WARNING**: Cannot perform action (button press in wrong state)
- **ERROR**: Emergency stops, critical errors

### Adding New Components

1. Create component in `ui/components/`
2. Inherit from QWidget/QFrame
3. Accept `theme` parameter in `__init__`
4. Implement `update_theme()` method
5. Export in `ui/components/__init__.py`

### Adding Animations

Use `AnimationMixin` from `ui/animations.py`:

```python
from ui.animations import AnimationMixin

# Fade animation
animation = AnimationMixin.create_fade_animation(widget, duration=300)
animation.start()

# Glow animation
glow = AnimationMixin.create_glow_animation(widget, start_blur=15, end_blur=30)
glow.start()
```

## Testing

### Manual Testing

1. Start app: `python main.py`
2. Click floor buttons to verify state machine
3. Test theme switching in Settings
4. Verify animations on floor buttons
5. Check logging output

### Testing Different Configurations

```bash
# Test with SQLite database
ELEVATOR_DB_TYPE=sqlite python main.py

# Test with debug logging
ELEVATOR_LOG_LEVEL=DEBUG python main.py

# Test without simulator
ELEVATOR_SIMULATOR=false python main.py

# Test different themes
ELEVATOR_THEME=bentley python main.py
ELEVATOR_THEME=luxury python main.py
```

## License

Proprietary - The Bentley
