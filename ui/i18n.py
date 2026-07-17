"""Internationalization module for Elevator HMI (EN / FR)"""

_STRINGS = {
    'en': {
        'current_floor':     'CURRENT FLOOR',
        'idle':              '● IDLE',
        'doors_opening':     '◀ ▶ DOORS OPENING',
        'doors_open':        '◀   ▶ DOORS OPEN',
        'doors_closing':     '▶ ◀ DOORS CLOSING',
        'moving_up_arrow':   '↑ MOVING UP',
        'moving_down_arrow': '↓ MOVING DOWN',
        'moving_up':         'MOVING UP',
        'moving_down':       'MOVING DOWN',
        'leveling':          '═ LEVELING',
        'emergency':         '⚠ EMERGENCY',
        'fault':             '⚠ OUT OF SERVICE',
        'front_gate_open':   'FRONT GATE OPEN',
        'rear_gate_open':    'REAR GATE OPEN',
        'msc_open':          'SAFETY CIRCUIT OPEN',
        'disconnected':      '⚠ CONNECTION LOST',
        'btn_open':          'OPEN',
        'btn_close':         'CLOSE',
        'announcements':     'PRESS FOR ANNOUNCEMENTS',
        'welcome_msg':       'Welcome to Volt InfoTech\nYour luxury residential experience',
        'emergency_btn':     '🚨  EMERGENCY',
        'tap_to_wake':       'TAP TO WAKE',
    },
    'fr': {
        'current_floor':     'ÉTAGE ACTUEL',
        'idle':              '● EN ATTENTE',
        'doors_opening':     "◀ ▶ PORTES S'OUVRENT",
        'doors_open':        '◀   ▶ PORTES OUVERTES',
        'doors_closing':     '▶ ◀ PORTES SE FERMENT',
        'moving_up_arrow':   '↑ MONTÉE',
        'moving_down_arrow': '↓ DESCENTE',
        'moving_up':         'MONTÉE',
        'moving_down':       'DESCENTE',
        'leveling':          '═ NIVELLEMENT',
        'emergency':         '⚠ URGENCE',
        'fault':             '⚠ HORS SERVICE',
        'front_gate_open':   'PORTE AVANT OUVERTE',
        'rear_gate_open':    'PORTE ARRIÈRE OUVERTE',
        'msc_open':          'CIRCUIT DE SÉCURITÉ OUVERT',
        'disconnected':      '⚠ CONNEXION PERDUE',
        'btn_open':          'OUVRIR',
        'btn_close':         'FERMER',
        'announcements':     'APPUYEZ POUR ANNONCES',
        'welcome_msg':       'Bienvenue chez Volt InfoTech\nVotre expérience résidentielle de luxe',
        'emergency_btn':     '🚨  URGENCE',
        'tap_to_wake':       'APPUYER POUR ACTIVER',
    },
}

_lang = 'en'


def set_language(lang: str) -> None:
    global _lang
    _lang = lang if lang in _STRINGS else 'en'


def get_language() -> str:
    return _lang


def t(key: str) -> str:
    return _STRINGS.get(_lang, _STRINGS['en']).get(key, key)
