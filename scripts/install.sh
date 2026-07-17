# =============================================================
# scripts/install.sh
# =============================================================
#!/bin/bash
set -e


echo "[INSTALL] Elevator HMI setup started"


ARCH=$(uname -m)
if [[ "$ARCH" != "armv7l" && "$ARCH" != "aarch64" ]]; then
    echo "ERROR: Must be run on Raspberry Pi"
    exit 1
fi


sudo apt-get update
sudo apt-get install -y \
    python3 python3-venv python3-dev sqlite3 \
    libgl1 libegl1 libxkbcommon0 libdbus-1-3 \
    libxcb-xinerama0 libxcb-cursor0


# Single canonical venv path: .venv (matches run_can.sh and scripts/run.sh)
if [ ! -d .venv ]; then
    python3 -m venv .venv
fi


source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt


if [ ! -f elevator.db ]; then
python3 - <<EOF
from db.database import Database
Database("elevator.db")
print("DB initialized")
EOF
fi


echo "[INSTALL] Complete"