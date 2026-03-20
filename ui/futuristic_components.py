from PySide6.QtWidgets import QFrame, QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor



class NeonCircularButton(QPushButton):
    """
    Circular button with neon glow ring
    Dark matte center + thin glowing outline
    Active state: thicker glow + subtle halo
    """
    def __init__(self, text, parent=None, theme=None, size=140):
        super().__init__(text, parent)
        self.theme = theme or ThemeManager.get_theme()
        self.size = size
        self.is_active = False
        self.setCursor(Qt.PointingHandCursor)
        self._setup_style()
        self._setup_glow()
    
    def _setup_style(self):
        self.setFixedSize(self.size, self.size)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.theme['SURFACE_DARK']};
                border: 2px solid {self.theme['GLOW_RING_NORMAL']};
                border-radius: {self.size // 2}px;
                color: {self.theme['TEXT_PRIMARY']};
            }}
            
            QPushButton:hover {{
                background-color: {self.theme['SURFACE_HOVER']};
                border: 2px solid {self.theme['NEON_BRIGHT']};
            }}
            
            QPushButton:pressed {{
                background-color: {self.theme['SURFACE_PRESSED']};
                border: 3px solid {self.theme['NEON']};
            }}
            
            QPushButton:disabled {{
                background-color: {self.theme['SURFACE_DARK']};
                border: 1px solid {self.theme['TEXT_DISABLED']};
                color: {self.theme['TEXT_DISABLED']};
            }}
        """)
    
    def _setup_glow(self):
        """Subtle neon glow shadow"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(0, 217, 255, 60))  # Soft cyan glow
        self.setGraphicsEffect(shadow)
    
    def set_active(self, active):
        """Set active state with enhanced glow"""
        self.is_active = active
        if active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {self.theme['SURFACE_HOVER']};
                    border: 3px solid {self.theme['GLOW_RING_ACTIVE']};
                    border-radius: {self.size // 2}px;
                    color: {self.theme['NEON_BRIGHT']};
                }}
            """)
            
            # Enhanced glow for active state
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(32)
            shadow.setXOffset(0)
            shadow.setYOffset(0)
            shadow.setColor(QColor(0, 217, 255, 90))  # Brighter glow
            self.setGraphicsEffect(shadow)
        else:
            self._setup_style()
            self._setup_glow()



class FuturisticPanel(QFrame):
    """
    Dark panel with subtle depth
    NO glow on panels, only on interactive elements
    """
    def __init__(self, parent=None, theme=None):
        super().__init__(parent)
        self.theme = theme or ThemeManager.get_theme()
        self._setup_style()
    
    def _setup_style(self):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.theme['PANEL_DARK']};
                border: 1px solid {self.theme['TEXT_DISABLED']};
                border-radius: 28px;
            }}
        """)
        
        # Soft shadow for depth (NOT glow)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 120))
        self.setGraphicsEffect(shadow)
        