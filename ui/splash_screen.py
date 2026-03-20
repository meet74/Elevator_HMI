from pathlib import Path

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QRect, QEasingCurve, Signal
from PySide6.QtGui import QFont, QPixmap, QColor, QPainter, QLinearGradient

LOGO_PATH = str(Path(__file__).parent.parent / 'volt_infotech_logo.png')


class _ProgressBar(QWidget):
    """Animated thin progress bar that fills over a given duration."""

    def __init__(self, duration_ms: int, parent=None):
        super().__init__(parent)
        self.setFixedHeight(4)
        self._progress = 0.0          # 0.0 – 1.0
        self._duration = duration_ms
        self._elapsed = 0
        self._tick = 30               # ms per tick

        self._timer = QTimer(self)
        self._timer.setInterval(self._tick)
        self._timer.timeout.connect(self._step)

    def start(self):
        self._timer.start()

    def _step(self):
        self._elapsed += self._tick
        self._progress = min(self._elapsed / self._duration, 1.0)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        # Track
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(60, 65, 75))
        p.drawRoundedRect(0, 0, self.width(), 4, 2, 2)

        # Fill – amber gradient
        w = int(self.width() * self._progress)
        if w > 0:
            grad = QLinearGradient(0, 0, w, 0)
            grad.setColorAt(0, QColor(255, 160, 20))
            grad.setColorAt(1, QColor(255, 200, 60))
            p.setBrush(grad)
            p.drawRoundedRect(0, 0, w, 4, 2, 2)


class SplashScreen(QWidget):
    """
    Full-screen splash shown at startup.
    Emits `finished` after `duration_ms` ms so the caller can
    show the main window at the right moment.
    """
    finished = Signal()

    def __init__(self, duration_ms: int = 3000):
        super().__init__()
        self._duration = duration_ms
        self._setup_window()
        self._build_ui()

    # ------------------------------------------------------------------
    # Window
    # ------------------------------------------------------------------
    def _setup_window(self):
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint |
            Qt.FramelessWindowHint   |
            Qt.SplashScreen
        )
        self.setAttribute(Qt.WA_TranslucentBackground, False)

        screen = QApplication.primaryScreen().availableGeometry()
        self.setGeometry(screen)

        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #12151a,
                    stop:0.5 #1e222b,
                    stop:1 #12151a);
            }
        """)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---- Centre column ----
        centre = QVBoxLayout()
        centre.setSpacing(24)
        centre.setAlignment(Qt.AlignCenter)

        # Logo
        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignCenter)
        logo_lbl.setStyleSheet("background: transparent;")
        pix = QPixmap(LOGO_PATH)
        if not pix.isNull():
            pix = pix.scaled(180, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_lbl.setPixmap(pix)
        else:
            logo_lbl.setText("⚡")
            logo_lbl.setFont(QFont("Arial", 72))
            logo_lbl.setStyleSheet("color: #e07020; background: transparent;")
        centre.addWidget(logo_lbl)

        # "VOLT INFOTECH" — main title
        volt = QLabel("VOLT INFOTECH")
        volt.setAlignment(Qt.AlignCenter)
        volt.setFont(QFont("SF Pro Display", 38, QFont.Bold))
        volt.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.95);
                background: transparent;
                letter-spacing: 8px;
            }
        """)
        centre.addWidget(volt)

        # Divider line
        line = QWidget()
        line.setFixedSize(220, 2)
        line.setStyleSheet("background: rgba(224, 112, 32, 0.7); border-radius: 1px;")
        line_wrap = QHBoxLayout()
        line_wrap.setAlignment(Qt.AlignCenter)
        line_wrap.addWidget(line)
        centre.addLayout(line_wrap)

        # Tagline
        tagline = QLabel("Elevator Control System")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setFont(QFont("SF Pro Display", 13, QFont.Medium))
        tagline.setStyleSheet("""
            QLabel {
                color: rgba(200, 200, 200, 0.65);
                background: transparent;
                letter-spacing: 3px;
            }
        """)
        centre.addWidget(tagline)

        # Loading text
        self.loading_lbl = QLabel("Initializing system…")
        self.loading_lbl.setAlignment(Qt.AlignCenter)
        self.loading_lbl.setFont(QFont("SF Pro Text", 11))
        self.loading_lbl.setStyleSheet(
            "color: rgba(180, 190, 200, 0.65); background: transparent;"
        )
        centre.addWidget(self.loading_lbl)

        root.addStretch(2)
        root.addLayout(centre)
        root.addStretch(3)

        # ---- Bottom progress bar ----
        self.progress_bar = _ProgressBar(self._duration, self)
        root.addWidget(self.progress_bar)

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def start(self):
        """Show splash and begin countdown."""
        self.showFullScreen()
        self.progress_bar.start()

        # Update loading label at mid-point
        QTimer.singleShot(self._duration // 2, lambda: self.loading_lbl.setText("Loading interface…"))

        # Emit finished signal when time is up
        QTimer.singleShot(self._duration, self._on_done)

    def _on_done(self):
        self.finished.emit()
        self.close()
