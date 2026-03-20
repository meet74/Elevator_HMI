from PySide6.QtWidgets import QFrame, QPushButton, QGraphicsDropShadowEffect, QGraphicsBlurEffect
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import QFrame, QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from ui.theme_manager import ThemeManager



class GlassPanel(QFrame):
    """
    Frosted glass panel with transparency
    Sits on top of atmospheric background
    """
    def __init__(self, parent=None, theme=None, opacity=0.08):
        super().__init__(parent)
        self.theme = theme or ThemeManager.get_theme()
        self.opacity = opacity
        self._setup_style()
    
    def _setup_style(self):
        # Semi-transparent white glass
        self.setStyleSheet(f"""
            QFrame {{
                background: rgba(255, 255, 255, {self.opacity});
                border: 1px solid {self.theme['GLASS_PANEL_BORDER']};
                border-radius: 32px;
            }}
        """)
        
        # Soft shadow for depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 65))
        self.setGraphicsEffect(shadow)



class GlassButton(QPushButton):
    """
    Transparent glass button
    See-through with frosted effect
    """
    def __init__(self, text, parent=None, theme=None):
        super().__init__(text, parent)
        self.theme = theme or ThemeManager.get_theme()
        self.is_active = False
        self.setCursor(Qt.PointingHandCursor)
        self._setup_style()
    
    def _setup_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background: {self.theme['GLASS_BUTTON']};
                border: 1px solid {self.theme['GLASS_BUTTON_BORDER']};
                border-radius: 28px;
                color: {self.theme['TEXT_PRIMARY']};
            }}
            
            QPushButton:hover {{
                background: {self.theme['GLASS_BUTTON_HOVER']};
                border: 1px solid rgba(255, 255, 255, 0.35);
            }}
            
            QPushButton:pressed {{
                background: {self.theme['GLASS_BUTTON_PRESSED']};
            }}
            
            QPushButton:disabled {{
                background: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.10);
                color: {self.theme['TEXT_DISABLED']};
            }}
        """)
        
        # Glass shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(16)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 50))
        self.setGraphicsEffect(shadow)
    
    def set_active(self, active):
        """Set active state with accent glow"""
        self.is_active = active
        if active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {self.theme['GLASS_BUTTON_ACTIVE']};
                    border: 2px solid {self.theme['ACCENT']};
                    border-radius: 28px;
                    color: {self.theme['ACCENT']};
                }}
            """)
            
            # Accent glow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(24)
            shadow.setXOffset(0)
            shadow.setYOffset(0)
            shadow.setColor(QColor(100, 200, 255, 90))
            self.setGraphicsEffect(shadow)
        else:
            self._setup_style()




class CircularGlassButton(QPushButton):
    """
    Circular button with frosted glass effect
    Multiple layers simulate backdrop blur
    """
    def __init__(self, text, parent=None, theme=None, size=140):
        super().__init__(text, parent)
        self.theme = theme or ThemeManager.get_theme()
        self.button_size = size
        self.is_active = False
        self.setCursor(Qt.PointingHandCursor)
        self._setup_style()
        self._setup_glass_effect()
    
    def _setup_style(self):
        """Circular shape with frosted glass styling"""
        radius = self.button_size // 2
        
        # Multi-layer glass effect using box-shadow simulation
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 0.12),
                    stop:1 rgba(255, 255, 255, 0.08));
                border: 2px solid rgba(255, 255, 255, 0.25);
                border-radius: {radius}px;
                color: {self.theme['TEXT_PRIMARY']};
            }}
            
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 0.18),
                    stop:1 rgba(255, 255, 255, 0.12));
                border: 2px solid rgba(255, 255, 255, 0.35);
            }}
            
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 0.22),
                    stop:1 rgba(255, 255, 255, 0.15));
                border: 2px solid rgba(255, 255, 255, 0.40);
            }}
            
            QPushButton:disabled {{
                background: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.10);
                color: {self.theme['TEXT_DISABLED']};
            }}
        """)
        
        self.setFixedSize(self.button_size, self.button_size)
    
    def _setup_glass_effect(self):
        """Layered shadow for frosted glass depth"""
        # Outer soft glow (simulates blur spread)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
    
    def set_active(self, active):
        """Active state with neon glow"""
        self.is_active = active
        radius = self.button_size // 2
        
        if active:
            # Brighter glass with neon accent
            self.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(100, 200, 255, 0.30),
                        stop:1 rgba(100, 200, 255, 0.20));
                    border: 3px solid {self.theme['ACCENT']};
                    border-radius: {radius}px;
                    color: {self.theme['ACCENT']};
                }}
            """)
            
            # Neon halo glow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(35)
            shadow.setXOffset(0)
            shadow.setYOffset(0)
            shadow.setColor(QColor(100, 200, 255, 120))
            self.setGraphicsEffect(shadow)
        else:
            self._setup_style()
            self._setup_glass_effect()



class EnhancedGlassPanel(QFrame):
    """
    Glass panel with enhanced frosted effect
    Multiple border layers for depth
    """
    def __init__(self, parent=None, theme=None):
        super().__init__(parent)
        self.theme = theme or ThemeManager.get_theme()
        self._setup_style()
    
    def _setup_style(self):
        # Gradient glass with frosted borders
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 0.10),
                    stop:0.5 rgba(255, 255, 255, 0.08),
                    stop:1 rgba(255, 255, 255, 0.10));
                border: 2px solid rgba(255, 255, 255, 0.22);
                border-radius: 36px;
            }}
        """)
        
        # Multi-layer shadow for depth
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(28)
        shadow.setXOffset(0)
        shadow.setYOffset(10)
        shadow.setColor(QColor(0, 0, 0, 70))
        self.setGraphicsEffect(shadow)