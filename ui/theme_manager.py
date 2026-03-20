# ============================================================================
# FILE: theme_manager.py - Luxury Automotive Theme System
# ============================================================================

class ThemeManager:
    """Premium automotive-inspired elevator color schemes"""
    
    # Luxury Gold/Bronze theme (like the reference image)
    LUXURY_AUTOMOTIVE = {
        # Background - warm bronze gradient
        'BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2d2418, stop:0.5 #4a3a28, stop:1 #1a1510)',
        'BG_DARK': '#1a1510',
        'BG_MEDIUM': '#3d3020',
        
        # Glass panels
        'GLASS_BG': 'rgba(40, 35, 30, 0.75)',
        'GLASS_BORDER': 'rgba(180, 160, 120, 0.35)',
        'GLASS_ACTIVE': 'rgba(200, 160, 80, 0.45)',
        'GLASS_HOVER': 'rgba(80, 70, 55, 0.6)',
        'GLASS_DISABLED': 'rgba(40, 35, 30, 0.4)',
        
        # Text colors
        'TEXT_PRIMARY': 'rgba(255, 255, 255, 0.95)',
        'TEXT_SECONDARY': 'rgba(200, 180, 140, 0.75)',
        'TEXT_DISABLED': 'rgba(150, 130, 100, 0.5)',
        'TEXT_GOLD': 'rgba(255, 240, 200, 0.95)',
        
        # Accent colors
        'ACCENT': 'rgba(200, 170, 100, 0.85)',
        'ACCENT_BRIGHT': 'rgba(220, 190, 120, 0.95)',
        'ACCENT_BORDER': 'rgba(200, 170, 100, 0.6)',
        
        # Status colors
        'SUCCESS': 'rgba(200, 255, 200, 0.95)',
        'WARNING': 'rgba(255, 200, 100, 0.95)',
        'DANGER': 'rgba(180, 60, 50, 0.85)',
        'DANGER_BORDER': 'rgba(220, 80, 70, 0.5)',
        
        # Shadows
        'SHADOW_COLOR': 'rgba(0, 0, 0, 100)',
        'GLOW_COLOR': 'rgba(255, 255, 255, 60)',
    }
    
    # Original Bentley Teal (kept for compatibility)
    BENTLEY_TEAL = {
        'BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1a4d5c, stop:0.5 #2d7a8f, stop:1 #1a4d5c)',
        'BG_OVERLAY': 'rgba(255, 255, 255, 0.05)',

        'GLASS_BG': 'rgba(255, 255, 255, 0.25)',
        'GLASS_BORDER': 'rgba(255, 255, 255, 0.40)',
        'GLASS_ACTIVE': 'rgba(255, 255, 255, 0.45)',
        'GLASS_HOVER': 'rgba(255, 255, 255, 0.35)',
        'GLASS_DISABLED': 'rgba(255, 255, 255, 0.12)',

        'TEXT_PRIMARY': 'rgba(255, 255, 255, 0.95)',
        'TEXT_SECONDARY': 'rgba(255, 255, 255, 0.70)',
        'TEXT_DISABLED': 'rgba(255, 255, 255, 0.35)',

        'ACCENT': '#ffffff',
        'ACCENT_BRIGHT': '#ffffff',
        'ACCENT_BORDER': 'rgba(255, 255, 255, 0.60)',
    }
    
    # Elevator Car theme - Modern brushed steel aesthetic
    ROY_PURPLE = {
        'BG': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1d23, stop:0.5 #2a2f38, stop:1 #1a1d23)',
        'BG_TEXTURE': 'rgba(0, 0, 0, 0.15)',

        'GLASS_BG': 'rgba(35, 40, 48, 0.85)',
        'GLASS_BORDER': 'rgba(100, 120, 140, 0.60)',
        'GLASS_ACTIVE': 'rgba(255, 200, 50, 0.90)',  # Amber backlight
        'GLASS_HOVER': 'rgba(80, 100, 120, 0.50)',
        'GLASS_DISABLED': 'rgba(35, 40, 48, 0.30)',

        'TEXT_PRIMARY': 'rgba(255, 255, 255, 0.95)',
        'TEXT_SECONDARY': 'rgba(180, 200, 220, 0.75)',
        'TEXT_DISABLED': 'rgba(120, 130, 140, 0.40)',

        'ACCENT': '#ffc832',  # Amber for active buttons
        'ACCENT_BRIGHT': '#ffdd66',  # Bright amber
        'ACCENT_BORDER': 'rgba(255, 200, 50, 0.80)',

        # Elevator-specific colors
        'BUTTON_METAL': 'rgba(70, 80, 90, 0.95)',  # Brushed steel
        'BUTTON_RING': 'rgba(140, 160, 180, 0.70)',  # Metal ring
        'BUTTON_ACTIVE_GLOW': 'rgba(255, 200, 50, 1.0)',  # Amber backlight
        'DOOR_INDICATOR': 'rgba(50, 180, 255, 0.85)',  # Blue for door
    }
    
    @staticmethod
    def get_theme(name='luxury'):
        """Get theme by name"""
        themes = {
            'luxury': ThemeManager.LUXURY_AUTOMOTIVE,
            'automotive': ThemeManager.LUXURY_AUTOMOTIVE,
            'bentley': ThemeManager.BENTLEY_TEAL,
            'roy': ThemeManager.ROY_PURPLE,
            'purple': ThemeManager.ROY_PURPLE,
        }
        return themes.get(name, ThemeManager.LUXURY_AUTOMOTIVE)