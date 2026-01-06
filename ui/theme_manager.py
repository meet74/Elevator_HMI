class ThemeManager:
    DARK = {
        'BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0a0e17, stop:1 #1a1f2e)',
        'PANEL': 'rgba(15, 20, 35, 0.7)',
        'CARD': 'rgba(25, 30, 45, 0.6)',
        'GLASS': 'rgba(30, 35, 50, 0.4)',
        'GLASS_BORDER': 'rgba(255, 255, 255, 0.1)',
        'BTN_BG': 'rgba(26, 31, 46, 0.5)',
        'BTN_BORDER': 'rgba(255, 255, 255, 0.15)',
        'BTN_ACTIVE': '#c9a961',
        'BTN_ACTIVE_GLOW': 'rgba(201, 169, 97, 0.3)',
        'BTN_TEXT': '#e8e8e8',
        'BTN_TEXT_DIM': '#6b7280',
        'TEXT_PRIMARY': '#ffffff',
        'TEXT_SECONDARY': '#8b92a0',
        'EMG_BG': 'rgba(220, 38, 38, 0.8)',
        'EMG_GLOW': 'rgba(220, 38, 38, 0.4)',
        'SHADOW': 'rgba(0, 0, 0, 0.3)',
        'BLUR': 'blur(20px)'
    }
    
    LIGHT = {
        'BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f0f4f8, stop:1 #e0e7ef)',
        'PANEL': 'rgba(255, 255, 255, 0.6)',
        'CARD': 'rgba(255, 255, 255, 0.5)',
        'GLASS': 'rgba(255, 255, 255, 0.3)',
        'GLASS_BORDER': 'rgba(255, 255, 255, 0.3)',
        'BTN_BG': 'rgba(255, 255, 255, 0.4)',
        'BTN_BORDER': 'rgba(0, 0, 0, 0.1)',
        'BTN_ACTIVE': '#1e40af',
        'BTN_ACTIVE_GLOW': 'rgba(30, 64, 175, 0.2)',
        'BTN_TEXT': '#1f2937',
        'BTN_TEXT_DIM': '#9ca3af',
        'TEXT_PRIMARY': '#111827',
        'TEXT_SECONDARY': '#6b7280',
        'EMG_BG': 'rgba(220, 38, 38, 0.7)',
        'EMG_GLOW': 'rgba(220, 38, 38, 0.3)',
        'SHADOW': 'rgba(0, 0, 0, 0.1)',
        'BLUR': 'blur(15px)'
    }
    
    @staticmethod
    def get_theme(name):
        return ThemeManager.DARK if name == 'dark' else ThemeManager.LIGHT