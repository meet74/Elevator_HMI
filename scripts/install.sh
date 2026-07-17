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


# =============================================================
# CAN interface setup (MCP2515 HAT on SPI)
# =============================================================
# IMPORTANT: oscillator frequency (8 vs 16 MHz) and interrupt GPIO depend
# on the specific HAT - verify against the HAT datasheet. Defaults below
# can be overridden with ELEVATOR_MCP2515_OSC / ELEVATOR_MCP2515_INT.
MCP2515_OSC="${ELEVATOR_MCP2515_OSC:-16000000}"
MCP2515_INT="${ELEVATOR_MCP2515_INT:-25}"

BOOT_CONFIG=/boot/firmware/config.txt
if [ ! -f "$BOOT_CONFIG" ]; then
    BOOT_CONFIG=/boot/config.txt   # older Raspberry Pi OS
fi

echo "[INSTALL] Configuring MCP2515 overlay in $BOOT_CONFIG"
echo "[INSTALL] WARNING: using oscillator=$MCP2515_OSC interrupt=$MCP2515_INT"
echo "[INSTALL]          - verify these against your CAN HAT's datasheet"
echo "[INSTALL]          (override: ELEVATOR_MCP2515_OSC / ELEVATOR_MCP2515_INT)"

REBOOT_NEEDED=0
if ! grep -q "^dtparam=spi=on" "$BOOT_CONFIG"; then
    echo "dtparam=spi=on" | sudo tee -a "$BOOT_CONFIG" >/dev/null
    REBOOT_NEEDED=1
fi
if ! grep -q "^dtoverlay=mcp2515-can0" "$BOOT_CONFIG"; then
    echo "dtoverlay=mcp2515-can0,oscillator=${MCP2515_OSC},interrupt=${MCP2515_INT}" \
        | sudo tee -a "$BOOT_CONFIG" >/dev/null
    REBOOT_NEEDED=1
fi

# can0 must be up on boot BEFORE the app: oneshot unit ordered ahead of
# elevator-ui.service (which now Requires= it).
sudo cp systemd/can0-setup.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable can0-setup.service

if [ "$REBOOT_NEEDED" = "1" ]; then
    echo "[INSTALL] NOTE: reboot required for the MCP2515 dtoverlay change"
    echo "[INSTALL]       to take effect before can0 can come up."
fi

echo "[INSTALL] Complete"