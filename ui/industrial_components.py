from PySide6.QtWidgets import QFrame, QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor



class IndustrialPanel(QFrame):
    """
    Solid panel - anodized aluminum aesthetic
    100% opaque, depth from shadow only
    """
    def __init__(self, parent=None, theme=None, recessed=False):
        super().__init__(parent)
        self.theme = theme or ThemeManager.get_theme()
        self.recessed = recessed
        self._setup_style()
    
    def _setup_style(self):
        if self.recessed:
            bg = self.theme['DISPLAY_SURFACE']
            border = self.theme['DISPLAY_BORDER']
        else:
            bg = self.theme['SURFACE_BASE']
            border = self.theme['BG_LAYER_2']
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 24px;
            }}
        """)
        
        # Realistic shadow for depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18 if self.recessed else 14)
        shadow.setXOffset(0)
        shadow.setYOffset(5 if self.recessed else 4)
        shadow.setColor(QColor(0, 0, 0, 100 if self.recessed else 80))
        self.setGraphicsEffect(shadow)



class IndustrialButton(QPushButton):
    """
    Solid button - ceramic/rubberized feel
    NO transparency, depth from tone variation
    """
    def __init__(self, text, parent=None, theme=None):
        super().__init__(text, parent)
        self.theme = theme or ThemeManager.get_theme()
        self.setCursor(Qt.PointingHandCursor)
        self._setup_style()
    
    def _setup_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.theme['SURFACE_BASE']};
                border: 1px solid {self.theme['BG_LAYER_2']};
                border-radius: 20px;
                color: {self.theme['TEXT_PRIMARY']};
            }}
            
            QPushButton:hover {{
                background-color: {self.theme['SURFACE_RAISED']};
            }}
            
            QPushButton:pressed {{
                background-color: {self.theme['SURFACE_PRESSED']};
            }}
            
            QPushButton:disabled {{
                background-color: {self.theme['SURFACE_DISABLED']};
                color: {self.theme['TEXT_DISABLED']};
                border: 1px solid {self.theme['BG_LAYER_1']};
            }}
        """)
        
        # Subtle shadow for physical depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)