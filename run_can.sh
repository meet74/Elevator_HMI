#!/bin/bash
# Launch Elevator HMI using real CAN hardware (can0 @ 500 kbps)
# STM32 controller: RX=0x100, TX=0x101

cd "$(dirname "$0")"

export ELEVATOR_CAN_CHANNEL=can0
export ELEVATOR_CAN_BITRATE=500000
export ELEVATOR_CAN_RX_ID=0x100
export ELEVATOR_CAN_TX_ID=0x101

.venv/bin/python3 main.py
