class ThemeManager:
    DARK = {
        # Realistic elevator car interior colors
        'BG': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1d24, stop:0.5 #2a2f38, stop:1 #1a1d24)',
        'PANEL_BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d1117, stop:1 #1a1f28)',
        'PANEL_BORDER': 'rgba(60, 65, 75, 0.8)',
        'BUTTON_BG': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2d3139, stop:1 #1f2329)',
        'BUTTON_BORDER': '#3a3f4a',
        'BUTTON_ACTIVE': '#d4a574',
        'BUTTON_GLOW': 'rgba(212, 165, 116, 0.6)',
        'BUTTON_TEXT': '#c5c9d0',
        'BUTTON_TEXT_DIM': '#5a5f6a',
        'TEXT_PRIMARY': '#e8eaed',
        'TEXT_SECONDARY': '#9ca0a8',
        'EMG_BG': '#c62828',
        'EMG_GLOW': 'rgba(220, 38, 38, 0.5)',
        'DISPLAY_BG': '#0a0d12',
        'DISPLAY_GLOW': 'rgba(212, 165, 116, 0.15)',
        'METAL': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4a4f58, stop:0.5 #353a42, stop:1 #4a4f58)'
    }
    
    LIGHT = {
        'BG': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e8ebef, stop:0.5 #f5f7fa, stop:1 #e8ebef)',
        'PANEL_BG': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d5d8dc, stop:1 #e5e8ec)',
        'PANEL_BORDER': 'rgba(180, 185, 195, 0.8)',
        'BUTTON_BG': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f8f9fa, stop:1 #e9ecef)',
        'BUTTON_BORDER': '#c5c9d0',
        'BUTTON_ACTIVE': '#2563eb',
        'BUTTON_GLOW': 'rgba(37, 99, 235, 0.4)',
        'BUTTON_TEXT': '#495057',
        'BUTTON_TEXT_DIM': '#adb5bd',
        'TEXT_PRIMARY': '#212529',
        'TEXT_SECONDARY': '#6c757d',
        'EMG_BG': '#dc2626',
        'EMG_GLOW': 'rgba(220, 38, 38, 0.4)',
        'DISPLAY_BG': '#1a1d24',
        'DISPLAY_GLOW': 'rgba(37, 99, 235, 0.1)',
        'METAL': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #bcc0c8, stop:0.5 #a8acb4, stop:1 #bcc0c8)'
    }
    
    @staticmethod
    def get_theme(name):
        return ThemeManager.DARK if name == 'dark' else ThemeManager.LIGHT