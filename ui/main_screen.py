from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QGraphicsDropShadowEffect, QApplication
)
from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QFont, QColor, QPixmap, QPalette, QBrush
from datetime import datetime
from typing import Callable, Optional
from pathlib import Path
import os

LOGO_PATH = str(Path(__file__).parent.parent / 'volt_infotech_logo.png')

from core.logging_config import get_logger
from ui.theme_manager import ThemeManager
from ui.i18n import t, set_language
from ui.components import (
    TopBar, FloorDisplay, FloorControlPanel, InfoBar,
    DoorControls, DoorIndicator
)

logger = get_logger('ui.main_screen')


class MainScreen(QWidget):
    """
    4-Floor Roy-Style Elevator UI for The Bentley
    Features: Settings, WiFi, Time/Temp, Announcements
    """

    def __init__(
        self,
        sm,
        db,
        settings_callback: Callable[[], None],
        wifi_callback: Callable[[], None],
        io_manager=None
    ):
        super().__init__()
        self.sm = sm
        self.db = db
        self.settings_callback = settings_callback
        self.wifi_callback = wifi_callback
        self.io_manager = io_manager

        # Get theme from database
        theme_name = self.db.get_setting('theme') or 'roy'
        self.theme = ThemeManager.get_theme(theme_name)

        # Component references
        self.top_bar: Optional[TopBar] = None
        self.floor_display: Optional[FloorDisplay] = None
        self.floor_control_panel: Optional[FloorControlPanel] = None
        self.info_bar: Optional[InfoBar] = None
        self.door_controls: Optional[DoorControls] = None
        self.door_indicator: Optional[DoorIndicator] = None

        # Announcement widget references (set in _create_announcements)
        self.announce_btn: Optional[QPushButton] = None
        self.welcome_lbl: Optional[QLabel] = None
        self.emergency_btn_widget: Optional[QPushButton] = None

        # Overlay references (set in _setup_overlays)
        self._brightness_overlay: Optional[QWidget] = None
        self._timeout_overlay: Optional[QWidget] = None
        self._inactivity_timer: Optional[QTimer] = None

        # Per-button (enabled, visual-state) cache so _refresh() - which runs
        # on a 200ms QTimer - only rebuilds a button's QGraphicsDropShadowEffect
        # and stylesheet when something about it actually changed, instead of
        # reallocating 4 new GPU-backed shadow effects every single tick
        # forever. That churn was cheap to miss on a dev desktop but exhausts
        # compositor/GPU resources on the embedded target after some minutes
        # of 24/7 runtime.
        self._button_visual_state: dict[int, tuple] = {}

        self._ui()
        self._setup_overlays()
        self.refresh_settings()
        self._timer()

    def _ui(self):
        # Background loading
        current_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(current_dir, 'background.jpg')

        if os.path.exists(bg_path):
            pixmap = QPixmap(bg_path)
            if not pixmap.isNull():
                img_width = pixmap.width()
                img_height = pixmap.height()

                crop_x = int(img_width * 0.20)
                crop_width = int(img_width * 0.60)
                crop_y = 0
                crop_height = img_height

                cropped = pixmap.copy(crop_x, crop_y, crop_width, crop_height)

                scaled_pixmap = cropped.scaled(
                    2000, 2000,
                    Qt.KeepAspectRatioByExpanding,
                    Qt.SmoothTransformation
                )

                palette = QPalette()
                palette.setBrush(QPalette.Window, QBrush(scaled_pixmap))
                self.setPalette(palette)
                self.setAutoFillBackground(True)
                logger.info("Background loaded and centered on apartments")
            else:
                logger.warning(f"Could not load image: {bg_path}")
        else:
            logger.warning(f"Background not found: {bg_path}")

        # Elevator car overlay - darker metallic gradient
        overlay = QWidget(self)
        overlay.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(26, 29, 35, 0.88),
                    stop:0.5 rgba(42, 47, 56, 0.92),
                    stop:1 rgba(26, 29, 35, 0.88));
            }
        """)
        overlay.setGeometry(0, 0, 10000, 10000)
        overlay.lower()

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 15, 20, 15)
        root.setSpacing(12)

        # Top bar component
        self.top_bar = TopBar(
            wifi_callback=self.wifi_callback,
            settings_callback=self.settings_callback,
            theme=self.theme
        )
        root.addWidget(self.top_bar)

        # Building name header
        header = self._create_header()
        root.addWidget(header)

        # Floor display component
        self.floor_display = FloorDisplay(theme=self.theme)
        root.addWidget(self.floor_display)

        # Door status indicator
        self.door_indicator = DoorIndicator(theme=self.theme)
        root.addWidget(self.door_indicator)

        # Floor control panel component
        self.floor_control_panel = FloorControlPanel(
            floor_request_callback=self._request_floor,
            theme=self.theme
        )
        root.addWidget(self.floor_control_panel)

        # Door control buttons
        self.door_controls = DoorControls(
            open_callback=self._trigger_door_open,
            close_callback=self._trigger_door_close,
            theme=self.theme
        )
        root.addWidget(self.door_controls)

        # Info bar component
        self.info_bar = InfoBar(theme=self.theme)
        root.addWidget(self.info_bar)

        # Announcements
        announcements = self._create_announcements()
        root.addWidget(announcements)

        root.addStretch()

    def _create_header(self):
        """Centered logo only"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 4, 0, 4)

        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignCenter)
        logo_lbl.setStyleSheet("background: transparent;")
        pix = QPixmap(LOGO_PATH)
        if not pix.isNull():
            pix = pix.scaled(130, 130, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_lbl.setPixmap(pix)

        layout.addStretch()
        layout.addWidget(logo_lbl)
        layout.addStretch()

        return container

    def _create_announcements(self):
        """Announcements section"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(10)

        # Announcements button
        self.announce_btn = QPushButton(t('announcements'))
        self.announce_btn.setFixedHeight(45)
        self.announce_btn.setFont(QFont("SF Pro Text", 11, QFont.Bold))
        self.announce_btn.setCursor(Qt.PointingHandCursor)
        self.announce_btn.setStyleSheet("""
            QPushButton {
                background: rgba(70, 100, 150, 0.35);
                border: 2px solid rgba(100, 130, 180, 0.5);
                border-radius: 10px;
                color: rgba(255, 255, 255, 0.95);
                letter-spacing: 2px;
            }
            QPushButton:hover {
                background: rgba(70, 100, 150, 0.55);
                border: 2px solid rgba(100, 130, 180, 0.7);
            }
        """)
        layout.addWidget(self.announce_btn)

        # Announcement text
        text_secondary = self.theme.get('TEXT_SECONDARY', 'rgba(200, 180, 210, 0.7)')
        self.welcome_lbl = QLabel(t('welcome_msg'))
        self.welcome_lbl.setAlignment(Qt.AlignCenter)
        self.welcome_lbl.setFont(QFont("SF Pro Text", 9))
        self.welcome_lbl.setWordWrap(True)
        self.welcome_lbl.setStyleSheet(f"""
            QLabel {{
                color: {text_secondary};
                background: transparent;
                padding: 8px;
            }}
        """)
        layout.addWidget(self.welcome_lbl)

        # Emergency button
        self.emergency_btn_widget = QPushButton(t('emergency_btn'))
        self.emergency_btn_widget.setFixedHeight(50)
        self.emergency_btn_widget.setFont(QFont("SF Pro Text", 13, QFont.Bold))
        self.emergency_btn_widget.setCursor(Qt.PointingHandCursor)
        self.emergency_btn_widget.setStyleSheet("""
            QPushButton {
                background: rgba(220, 53, 69, 0.25);
                border: 2px solid rgba(220, 53, 69, 0.5);
                border-radius: 12px;
                color: #dc3545;
                letter-spacing: 2px;
            }
            QPushButton:hover {
                background: rgba(220, 53, 69, 0.40);
                border: 2px solid rgba(220, 53, 69, 0.8);
            }
        """)
        self.emergency_btn_widget.clicked.connect(self._trigger_emergency)

        layout.addWidget(self.emergency_btn_widget)

        return container

    def _timer(self):
        """Update UI state"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(200)

    def _refresh(self):
        """Update UI based on elevator state and IO data"""
        # Update state machine from IO register if IO manager available
        if self.io_manager:
            self.sm.update_from_io(self.io_manager)

        state = self.sm.state.value

        # Update current floor display
        current_floor = getattr(self.sm, 'floor', 1)
        self.floor_display.update_floor(current_floor)

        # Update door status indicator (with gate diagnosis while FAULTed)
        if self.door_indicator:
            self.door_indicator.update_status(
                state, getattr(self.sm, 'fault_detail', None))

        # Floor calls are accepted in almost every state - a real car
        # accepts calls while moving, leveling, or cycling its doors so a
        # press made mid-action is never dropped. Only refuse input in
        # states where the car cannot act on a call at all.
        can_press = state not in ("EMERGENCY", "FAULT", "DISCONNECTED")

        pending_calls = self.sm.pending_calls if hasattr(self.sm, 'pending_calls') else frozenset()

        for floor in range(1, 5):
            btn = self.floor_control_panel.get_button(floor)
            if not btn:
                continue

            # Determine button state - every floor with a pending call is
            # highlighted, not just a single "next stop".
            is_target = floor in pending_calls
            is_current = (current_floor == floor)

            visual_state = (can_press, is_current, is_target)
            if self._button_visual_state.get(floor) == visual_state:
                continue  # nothing changed for this button - skip the rebuild
            self._button_visual_state[floor] = visual_state

            btn.setEnabled(can_press)
            if can_press:
                btn.setCursor(Qt.PointingHandCursor)
            else:
                btn.setCursor(Qt.ForbiddenCursor)

            # Apply styling based on state - Backlit indicator for active buttons
            if is_current:
                # Current floor - Button glows amber from behind (backlit)
                shadow = QGraphicsDropShadowEffect()
                shadow.setBlurRadius(25)
                shadow.setXOffset(0)
                shadow.setYOffset(0)
                shadow.setColor(QColor(255, 200, 50, 180))  # Amber glow
                btn.setGraphicsEffect(shadow)

                # Amber backlit effect - button stays metallic but glows from behind
                btn.setStyleSheet("""
                    QFrame {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(255, 210, 70, 0.85),
                            stop:0.5 rgba(255, 190, 40, 0.90),
                            stop:1 rgba(255, 210, 70, 0.85));
                        border: 2px solid rgba(255, 200, 50, 0.95);
                        border-radius: 42px;
                    }
                """)

                # Make the text darker so it stands out against amber backlight
                for i in range(btn.layout().count()):
                    label = btn.layout().itemAt(i).widget()
                    if isinstance(label, QLabel):
                        label.setStyleSheet("""
                            color: rgba(40, 40, 40, 0.95);
                            background: transparent;
                            border: none;
                        """)

            elif is_target:
                # Target floor - Subtle amber indicator
                shadow = QGraphicsDropShadowEffect()
                shadow.setBlurRadius(20)
                shadow.setXOffset(0)
                shadow.setYOffset(0)
                shadow.setColor(QColor(255, 200, 50, 120))
                btn.setGraphicsEffect(shadow)

                # Dimmer amber backlight for target
                btn.setStyleSheet("""
                    QFrame {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(180, 160, 90, 0.75),
                            stop:0.5 rgba(160, 140, 70, 0.80),
                            stop:1 rgba(180, 160, 90, 0.75));
                        border: 2px solid rgba(200, 180, 100, 0.85);
                        border-radius: 42px;
                    }
                """)

                # Slightly darker text for target
                for i in range(btn.layout().count()):
                    label = btn.layout().itemAt(i).widget()
                    if isinstance(label, QLabel):
                        label.setStyleSheet("""
                            color: rgba(80, 80, 80, 0.95);
                            background: transparent;
                            border: none;
                        """)
            else:
                # Normal state - Brushed steel metallic button
                shadow = QGraphicsDropShadowEffect()
                shadow.setBlurRadius(12)
                shadow.setXOffset(0)
                shadow.setYOffset(4)
                shadow.setColor(QColor(0, 0, 0, 160))
                btn.setGraphicsEffect(shadow)

                # Reset to brushed steel metallic
                btn.setStyleSheet("""
                    QFrame {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(95, 105, 115, 1.0),
                            stop:0.5 rgba(75, 85, 95, 1.0),
                            stop:1 rgba(95, 105, 115, 1.0));
                        border: 2px solid rgba(120, 130, 140, 0.90);
                        border-radius: 42px;
                    }
                    QFrame:hover {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 rgba(105, 115, 125, 1.0),
                            stop:0.5 rgba(85, 95, 105, 1.0),
                            stop:1 rgba(105, 115, 125, 1.0));
                        border: 2px solid rgba(140, 150, 160, 0.95);
                    }
                """)

                # Reset text to white
                for i in range(btn.layout().count()):
                    label = btn.layout().itemAt(i).widget()
                    if isinstance(label, QLabel):
                        label.setStyleSheet("""
                            color: rgba(255, 255, 255, 0.98);
                            background: transparent;
                            border: none;
                        """)


    # ------------------------------------------------------------------
    # Overlays: brightness + screen timeout
    # ------------------------------------------------------------------

    def _setup_overlays(self) -> None:
        """Create brightness and screen-timeout overlays."""
        # Brightness dimmer – transparent to mouse so buttons still work
        self._brightness_overlay = QWidget(self)
        self._brightness_overlay.setAttribute(Qt.WA_TransparentForMouseEvents)
        self._brightness_overlay.setGeometry(0, 0, 10000, 10000)
        self._brightness_overlay.hide()

        # Screen-timeout overlay – catches mouse events so wake-tap doesn't
        # accidentally trigger floor buttons
        self._timeout_overlay = QWidget(self)
        self._timeout_overlay.setGeometry(0, 0, 10000, 10000)
        self._timeout_overlay.setStyleSheet("background: rgba(0,0,0,0.93);")
        to_layout = QVBoxLayout(self._timeout_overlay)
        to_layout.setAlignment(Qt.AlignCenter)
        self._wake_lbl = QLabel(t('tap_to_wake'))
        self._wake_lbl.setFont(QFont("SF Pro Text", 18, QFont.Bold))
        self._wake_lbl.setStyleSheet(
            "color: rgba(255,255,255,0.35); background: transparent; letter-spacing: 4px;"
        )
        self._wake_lbl.setAlignment(Qt.AlignCenter)
        to_layout.addWidget(self._wake_lbl)
        self._timeout_overlay.hide()

        # Inactivity timer (single-shot)
        self._inactivity_timer = QTimer(self)
        self._inactivity_timer.setSingleShot(True)
        self._inactivity_timer.timeout.connect(self._dim_screen)

        # App-level event filter to track any user activity
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:
        """Reset inactivity timer on any user input; wake screen if dimmed."""
        if event.type() in (
            QEvent.Type.MouseButtonPress,
            QEvent.Type.MouseMove,
            QEvent.Type.KeyPress,
            QEvent.Type.TouchBegin,
        ):
            if self._timeout_overlay and not self._timeout_overlay.isHidden():
                self._wake_screen()
                return True  # consume so the wake tap doesn't press a button
            if self._inactivity_timer:
                self._reset_inactivity_timer()
        return False

    def _apply_brightness(self, value: int) -> None:
        """Darken screen based on brightness setting (10-100)."""
        if not self._brightness_overlay:
            return
        # 100 → transparent; 10 → 75% dark overlay
        alpha = max(0.0, (100 - value) / 100 * 0.75)
        if alpha < 0.02:
            self._brightness_overlay.hide()
        else:
            self._brightness_overlay.setStyleSheet(f"background: rgba(0,0,0,{alpha:.2f});")
            self._brightness_overlay.show()
            self._brightness_overlay.raise_()

    def _dim_screen(self) -> None:
        """Show the screen-timeout overlay."""
        if self._timeout_overlay:
            self._wake_lbl.setText(t('tap_to_wake'))
            self._timeout_overlay.show()
            self._timeout_overlay.raise_()

    def _wake_screen(self) -> None:
        """Hide the screen-timeout overlay and restart inactivity timer."""
        if self._timeout_overlay:
            self._timeout_overlay.hide()
        self._reset_inactivity_timer()

    def _reset_inactivity_timer(self) -> None:
        """(Re)start inactivity timer using current screen_timeout setting."""
        if not self._inactivity_timer:
            return
        try:
            minutes = int(self.db.get_setting('screen_timeout') or 5)
        except (ValueError, TypeError):
            minutes = 5
        self._inactivity_timer.start(minutes * 60 * 1000)

    # ------------------------------------------------------------------
    # Settings refresh
    # ------------------------------------------------------------------

    def refresh_settings(self) -> None:
        """Apply all current settings from DB to the UI."""
        # Language
        lang = self.db.get_setting('language') or 'en'
        set_language(lang)

        # Theme
        theme_name = self.db.get_setting('theme') or 'roy'
        self.theme = ThemeManager.get_theme(theme_name)
        if self.top_bar:            self.top_bar.update_theme(self.theme)
        if self.floor_display:      self.floor_display.update_theme(self.theme)
        if self.floor_control_panel: self.floor_control_panel.update_theme(self.theme)
        if self.info_bar:           self.info_bar.update_theme(self.theme)
        if self.door_controls:      self.door_controls.update_theme(self.theme)
        if self.door_indicator:     self.door_indicator.update_theme(self.theme)

        # Language refresh on static labels
        if self.floor_display:  self.floor_display.refresh_language()
        if self.door_controls:  self.door_controls.refresh_language()
        if self.announce_btn:   self.announce_btn.setText(t('announcements'))
        if self.welcome_lbl:    self.welcome_lbl.setText(t('welcome_msg'))
        if self.emergency_btn_widget: self.emergency_btn_widget.setText(t('emergency_btn'))
        if hasattr(self, '_wake_lbl') and self._wake_lbl:
            self._wake_lbl.setText(t('tap_to_wake'))

        # Brightness
        try:
            brightness = int(self.db.get_setting('brightness') or 80)
        except (ValueError, TypeError):
            brightness = 80
        self._apply_brightness(brightness)

        # Direction arrows
        arrows_val = self.db.get_setting('show_arrows')
        show_arrows = str(arrows_val).lower() != 'false' if arrows_val is not None else True
        if self.door_indicator:
            self.door_indicator.set_arrows_visible(show_arrows)

        # Screen timeout – restart inactivity timer
        self._reset_inactivity_timer()

        logger.info(f"Settings applied — lang={lang}, theme={theme_name}, brightness={brightness}, arrows={show_arrows}")

    def refresh_theme(self) -> None:
        """Backward-compat wrapper — calls refresh_settings()."""
        self.refresh_settings()

    def _trigger_emergency(self) -> None:
        """Handle the emergency button - flag the alarm locally AND actually
        tell the controller about it (buzzer + emergency light), since a
        local-only flag would give a trapped passenger no real help.
        """
        try:
            self.sm.request_emergency()
        except Exception:
            logger.exception("Failed to set EMERGENCY state")

        if self.io_manager:
            try:
                self.io_manager.request_buzzer(True)
                self.io_manager.request_emergency_light(True)
                # Belt and braces alongside the state machine's own
                # emergency clear (fix-spec W2) - clear here too, at the
                # earliest point that has the io_manager in hand, so a
                # latched car call never rides out even a single extra
                # tick before the bus reflects the stop.
                self.io_manager.clear_all_car_calls()
            except Exception:
                logger.exception("Failed to signal alarm to IO (buzzer/emergency light)")

    def _trigger_door_open(self) -> None:
        """Handle the door-open button - update local state, then actually
        command the hardware (DO bit). Only forwards to IO when the state
        machine newly accepted the request, so mashing the button while
        already DOOR_OPENING/DOOR_OPEN doesn't flood the bus, and refuses
        entirely while moving or between floors (see request_door_open).
        """
        try:
            accepted = self.sm.request_door_open()
        except Exception:
            logger.exception("Failed to register door-open request")
            return

        if not accepted or not self.io_manager:
            return

        try:
            self.io_manager.request_door_open()
        except Exception:
            logger.exception("Failed to send door-open command to IO")

    def _trigger_door_close(self) -> None:
        """Handle the door-close button - mirror of _trigger_door_open."""
        try:
            accepted = self.sm.request_door_close()
        except Exception:
            logger.exception("Failed to register door-close request")
            return

        if not accepted or not self.io_manager:
            return

        try:
            self.io_manager.request_door_close()
        except Exception:
            logger.exception("Failed to send door-close command to IO")

    def _request_floor(self, floor: int) -> None:
        """Handle floor request - update both state machine and IO manager.

        Runs as a Qt mouse-event slot, so any unexpected error is caught
        and logged rather than propagating into the event loop and taking
        the whole HMI down over a single button press.
        """
        try:
            newly_registered = self.sm.request_floor(floor)
        except Exception:
            logger.exception(f"Failed to register floor request for floor {floor}")
            return

        # Only push to hardware when this call is actually new - otherwise
        # mashing an already-pending (or already-current) floor button would
        # fire a fresh CAN write frame per click for a call that's already
        # latched, uselessly flooding the bus.
        if not newly_registered:
            return

        if self.io_manager:
            try:
                self.io_manager.request_car_call(floor)
            except Exception:
                logger.exception(f"Failed to send car call to IO for floor {floor}")

