import subprocess
import re
import json

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton,
    QLabel, QListWidgetItem, QGraphicsDropShadowEffect,
    QMessageBox, QLineEdit, QFrame, QInputDialog
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QColor
from ui.theme_manager import ThemeManager


class WiFiScanner(QThread):
    """Background thread so scanning never freezes the UI"""
    scan_complete = Signal(list)   # list of (ssid, signal_str, locked)

    def run(self):
        self.scan_complete.emit(self._scan())

    def _scan(self):
        # --- Method 1: system_profiler (macOS 14+, does a live WiFi scan) ---
        try:
            result = subprocess.run(
                ["system_profiler", "SPAirPortDataType", "-json"],
                capture_output=True, text=True, timeout=20
            )
            if result.returncode == 0 and result.stdout.strip():
                networks = self._parse_system_profiler(result.stdout)
                if networks:
                    return networks
        except Exception:
            pass

        # --- Method 2: airport utility (macOS ≤ 13) ---
        airport_path = (
            "/System/Library/PrivateFrameworks/Apple80211.framework"
            "/Versions/Current/Resources/airport"
        )
        try:
            result = subprocess.run(
                [airport_path, "-s"], capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                networks = self._parse_airport(result.stdout)
                if networks:
                    return networks
        except Exception:
            pass

        return []

    def _parse_system_profiler(self, output: str):
        """Parse system_profiler SPAirPortDataType -json scan results."""
        networks = []
        seen = set()
        try:
            data = json.loads(output)
            sp_list = data.get("SPAirPortDataType", [])
            if not sp_list:
                return networks
            interfaces = sp_list[0].get("spairport_airport_interfaces", [])
            for iface in interfaces:
                # macOS 14+ stores nearby networks in this key
                scan_results = iface.get(
                    "spairport_airport_other_local_wireless_networks",
                    iface.get("spairport_airport_scan_results", [])
                )
                for net in scan_results:
                    ssid = net.get("_name", "").strip()
                    if not ssid or ssid in seen:
                        continue
                    # Signal is "-65 dBm / -90 dBm" (signal/noise) — take first part
                    rssi_raw = str(net.get("spairport_signal_noise", "-90"))
                    try:
                        rssi = int(rssi_raw.split("/")[0].strip().split()[0])
                    except (ValueError, IndexError):
                        rssi = -90
                    security = str(net.get("spairport_security_mode", "")).lower()
                    locked = "none" not in security and security != ""
                    if rssi > -50:    sig = "●●●●●"
                    elif rssi > -60:  sig = "●●●●"
                    elif rssi > -70:  sig = "●●●"
                    elif rssi > -80:  sig = "●●"
                    else:             sig = "●"
                    networks.append((ssid, sig, locked))
                    seen.add(ssid)
        except Exception:
            pass
        return sorted(networks, key=lambda x: len(x[1]), reverse=True)

    def _parse_airport(self, output):
        networks = []
        seen = set()
        for line in output.splitlines()[1:]:
            if not line.strip():
                continue
            match = re.search(
                r'^(.*?)\s+([0-9a-fA-F:]{17})\s+(-\d+)\s+.*?\s+(.*)$', line
            )
            if not match:
                continue
            ssid = match.group(1).strip()
            if not ssid or ssid in seen:
                continue
            rssi = int(match.group(3))
            security = match.group(4).strip()
            locked = "NONE" not in security.upper() and security != ""
            if rssi > -50:    sig = "●●●●●"
            elif rssi > -60:  sig = "●●●●"
            elif rssi > -70:  sig = "●●●"
            elif rssi > -80:  sig = "●●"
            else:             sig = "●"
            networks.append((ssid, sig, locked))
            seen.add(ssid)
        return sorted(networks, key=lambda x: len(x[1]), reverse=True)


def _get_current_network():
    """Return name of currently connected WiFi network, or None."""
    try:
        result = subprocess.run(
            ["networksetup", "-getairportnetwork", "en0"],
            capture_output=True, text=True, timeout=5
        )
        line = result.stdout.strip()
        # Output: "Current Wi-Fi Network: MySSID"
        if ":" in line:
            return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return None


class WiFiDialog(QDialog):
    """Elevator-style WiFi network selection dialog"""

    def __init__(self, parent=None, db=None):
        super().__init__(parent)
        self.db = db
        theme_name = self.db.get_setting('theme') if self.db else 'roy'
        self.theme = ThemeManager.get_theme(theme_name or 'roy')
        self._scanner = None
        self._ui()
        self._start_scan()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _ui(self):
        self.setWindowTitle("WiFi Networks")
        self.setModal(True)
        self.setFixedSize(560, 680)

        bg = self.theme.get('BG', '#1a1d23')
        text_primary = self.theme.get('TEXT_PRIMARY', 'rgba(255,255,255,0.95)')
        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(180,200,220,0.75)')
        glass_bg = self.theme.get('GLASS_BG', 'rgba(35,40,48,0.85)')
        glass_border = self.theme.get('GLASS_BORDER', 'rgba(100,120,140,0.60)')
        accent = self.theme.get('ACCENT_BRIGHT', '#ffdd66')
        button_metal = self.theme.get('BUTTON_METAL', 'rgba(70,80,90,0.95)')
        button_ring = self.theme.get('BUTTON_RING', 'rgba(140,160,180,0.70)')

        self.setStyleSheet(f"QDialog {{ background: {bg}; }}")

        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(32, 32, 32, 32)

        # Title
        title = QLabel("WIFI NETWORKS")
        title.setFont(QFont("SF Pro Display", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            QLabel {{
                color: {text_primary};
                background: transparent;
                letter-spacing: 3px;
                padding: 10px;
            }}
        """)
        root.addWidget(title)

        # Currently connected label
        current = _get_current_network()
        connected_text = f"Connected: {current}" if current else "Not connected"
        self.connected_lbl = QLabel(connected_text)
        self.connected_lbl.setFont(QFont("SF Pro Text", 11))
        self.connected_lbl.setAlignment(Qt.AlignCenter)
        self.connected_lbl.setStyleSheet(f"""
            QLabel {{
                color: {text_secondary};
                background: transparent;
                padding: 4px;
            }}
        """)
        root.addWidget(self.connected_lbl)

        # Status / scanning label
        self.status_lbl = QLabel("Scanning for networks…")
        self.status_lbl.setFont(QFont("SF Pro Text", 10))
        self.status_lbl.setAlignment(Qt.AlignCenter)
        self.status_lbl.setStyleSheet(f"color: {text_secondary}; background: transparent;")
        root.addWidget(self.status_lbl)

        # Network list
        self.network_list = QListWidget()
        self.network_list.setFont(QFont("SF Pro Text", 14, QFont.Medium))
        self.network_list.setStyleSheet(f"""
            QListWidget {{
                background: {glass_bg};
                border: 2px solid {glass_border};
                border-radius: 12px;
                padding: 8px;
                color: {text_primary};
            }}
            QListWidget::item {{
                padding: 16px 18px;
                border-bottom: 1px solid rgba(100,120,140,0.25);
                background: transparent;
            }}
            QListWidget::item:last {{ border-bottom: none; }}
            QListWidget::item:hover {{
                background: rgba(80,100,120,0.40);
                border-radius: 8px;
            }}
            QListWidget::item:selected {{
                background: {accent};
                color: rgba(20,20,20,0.95);
                border-radius: 8px;
                font-weight: bold;
            }}
        """)
        self.network_list.itemDoubleClicked.connect(self._on_network_selected)
        root.addWidget(self.network_list)

        # Button row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        btn_style = f"""
            QPushButton {{
                background: {button_metal};
                border: 2px solid {button_ring};
                border-radius: 10px;
                color: {text_primary};
                letter-spacing: 2px;
                padding: 10px;
            }}
            QPushButton:hover {{
                background: rgba(80,100,120,0.50);
                border: 2px solid rgba(200,220,240,0.80);
            }}
            QPushButton:pressed {{ background: rgba(100,120,140,0.70); }}
        """

        self.refresh_btn = QPushButton("REFRESH")
        self.refresh_btn.setFont(QFont("SF Pro Display", 13, QFont.Bold))
        self.refresh_btn.setMinimumHeight(55)
        self.refresh_btn.setStyleSheet(btn_style)
        self.refresh_btn.clicked.connect(self._start_scan)
        btn_row.addWidget(self.refresh_btn)

        manual_btn = QPushButton("ADD NETWORK")
        manual_btn.setFont(QFont("SF Pro Display", 13, QFont.Bold))
        manual_btn.setMinimumHeight(55)
        manual_btn.setStyleSheet(btn_style)
        manual_btn.clicked.connect(self._manual_connect)
        btn_row.addWidget(manual_btn)

        root.addLayout(btn_row)

        # Close button
        close_btn = QPushButton("CLOSE")
        close_btn.setFont(QFont("SF Pro Display", 15, QFont.Bold))
        close_btn.setMinimumHeight(60)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(btn_style)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 120))
        close_btn.setGraphicsEffect(shadow)
        close_btn.clicked.connect(self.accept)
        root.addWidget(close_btn)

    # ------------------------------------------------------------------
    # Scanning
    # ------------------------------------------------------------------
    def _start_scan(self):
        self.network_list.clear()
        self.status_lbl.setText("Scanning for networks…")
        self.refresh_btn.setEnabled(False)

        self._scanner = WiFiScanner(self)
        self._scanner.scan_complete.connect(self._on_scan_complete)
        self._scanner.start()

    def _on_scan_complete(self, networks):
        self.refresh_btn.setEnabled(True)
        self.network_list.clear()

        if networks:
            self.status_lbl.setText(f"Found {len(networks)} network(s). Double-click to connect.")
            for ssid, signal, locked in networks:
                lock_str = "🔒" if locked else "🔓"
                item = QListWidgetItem(f"{lock_str}  {ssid}    {signal}")
                item.setData(Qt.UserRole, {"ssid": ssid, "locked": locked})
                self.network_list.addItem(item)
        else:
            self.status_lbl.setText("No networks found. Use ADD NETWORK to connect manually.")

    # ------------------------------------------------------------------
    # Connection
    # ------------------------------------------------------------------
    def _on_network_selected(self, item):
        data = item.data(Qt.UserRole)
        if not data:
            return
        self._connect(data['ssid'], data['locked'])

    def _manual_connect(self):
        ssid, ok = QInputDialog.getText(self, "Network Name", "Enter WiFi network name (SSID):")
        if not ok or not ssid.strip():
            return
        self._connect(ssid.strip(), locked=True)

    def _connect(self, ssid: str, locked: bool):
        password = ""
        if locked:
            pw, ok = QInputDialog.getText(
                self, "WiFi Password",
                f"Password for '{ssid}':",
                QLineEdit.Password
            )
            if not ok:
                return
            password = pw

        try:
            cmd = ["networksetup", "-setairportnetwork", "en0", ssid]
            if password:
                cmd.append(password)
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)

            if result.returncode != 0 or "Error" in result.stdout or "Failed" in result.stdout:
                QMessageBox.warning(
                    self, "Connection Failed",
                    f"Could not connect to {ssid}.\n{result.stdout.strip() or result.stderr.strip()}"
                )
            else:
                self.connected_lbl.setText(f"Connected: {ssid}")
                QMessageBox.information(self, "Connected", f"Successfully connected to {ssid}.")
                self.accept()
        except subprocess.TimeoutExpired:
            QMessageBox.warning(self, "Timeout", f"Connection to {ssid} timed out.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {e}")
