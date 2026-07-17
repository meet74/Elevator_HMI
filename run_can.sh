#!/bin/bash
# Launch Elevator HMI using real CAN hardware (can0 @ 500 kbps)
# STM32 controller: RX=0x100, TX=0x101

cd "$(dirname "$0")"

export ELEVATOR_CAN_CHANNEL=can0
export ELEVATOR_CAN_BITRATE=500000
export ELEVATOR_CAN_RX_ID=0x100
export ELEVATOR_CAN_TX_ID=0x101

# Production persistence: without this the code default is the in-memory
# null database and every setting (theme, language, brightness, screen
# timeout, admin password) resets on power cycle.
export ELEVATOR_DB_TYPE=sqlite
export ELEVATOR_DB_PATH=/opt/elevator_hmi/elevator.db

.venv/bin/python3 main.py
