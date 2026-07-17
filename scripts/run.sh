#!/bin/bash
cd /opt/elevator_hmi
source .venv/bin/activate
export QT_QPA_PLATFORM=eglfs
python3 main.py