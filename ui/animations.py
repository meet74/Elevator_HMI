"""
Animation utilities for Elevator HMI
Provides smooth transitions for UI elements
"""
from PySide6.QtCore import (
    QPropertyAnimation, QEasingCurve, QSequentialAnimationGroup,
    QAbstractAnimation
)
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget, QGraphicsDropShadowEffect
from PySide6.QtGui import QColor
from typing import Optional


class AnimationMixin:
    """
    Mixin to add animation capabilities to widgets
    Provides common animation patterns
    """

    @staticmethod
    def create_fade_animation(
        widget: QWidget,
        start_opacity: float = 0.0,
        end_opacity: float = 1.0,
        duration: int = 300,
        easing: QEasingCurve.Type = QEasingCurve.InOutQuad
    ) -> QPropertyAnimation:
        """Create fade in/out animation"""
        effect = QGraphicsOpacityEffect()
        widget.setGraphicsEffect(effect)

        animation = QPropertyAnimation(effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(start_opacity)
        animation.setEndValue(end_opacity)
        animation.setEasingCurve(easing)

        return animation

    @staticmethod
    def create_glow_animation(
        widget: QWidget,
        start_blur: int = 15,
        end_blur: int = 30,
        duration: int = 500,
        easing: QEasingCurve.Type = QEasingCurve.InOutQuad
    ) -> QPropertyAnimation:
        """Create glow/blur radius animation"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(start_blur)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(180, 120, 190, 180))
        widget.setGraphicsEffect(shadow)

        animation = QPropertyAnimation(shadow, b"blurRadius")
        animation.setDuration(duration)
        animation.setStartValue(start_blur)
        animation.setEndValue(end_blur)
        animation.setEasingCurve(easing)

        return animation

    @staticmethod
    def create_pulse_animation(
        widget: QWidget,
        duration: int = 1000
    ) -> QSequentialAnimationGroup:
        """Create pulsing glow effect (loop)"""
        group = QSequentialAnimationGroup()

        # Grow
        grow = AnimationMixin.create_glow_animation(
            widget,
            start_blur=15,
            end_blur=30,
            duration=duration // 2
        )

        # Shrink
        shrink = AnimationMixin.create_glow_animation(
            widget,
            start_blur=30,
            end_blur=15,
            duration=duration // 2
        )

        group.addAnimation(grow)
        group.addAnimation(shrink)
        group.setLoopCount(-1)  # Infinite loop

        return group


class FloorButtonAnimator:
    """
    Manages animations for floor buttons
    Handles state transitions: normal → hover → target → current
    """

    def __init__(self, button: QWidget):
        self.button = button
        self.current_animation: Optional[QAbstractAnimation] = None

    def animate_to_normal(self) -> None:
        """Animate button to normal state"""
        self._stop_current_animation()

        # Simple fade to normal shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 100))
        self.button.setGraphicsEffect(shadow)

    def animate_to_target(self) -> None:
        """Animate button when set as target floor"""
        self._stop_current_animation()

        # Create pulsing glow effect
        self.current_animation = AnimationMixin.create_pulse_animation(
            self.button,
            duration=1500
        )
        self.current_animation.start()

    def animate_to_current(self) -> None:
        """Animate button when arriving at floor"""
        self._stop_current_animation()

        # Bright glow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(180, 120, 190, 200))
        self.button.setGraphicsEffect(shadow)

    def animate_hover_in(self) -> None:
        """Animate button on hover"""
        # Subtle glow increase
        animation = AnimationMixin.create_glow_animation(
            self.button,
            start_blur=15,
            end_blur=20,
            duration=200
        )
        animation.start()

    def _stop_current_animation(self) -> None:
        """Stop any running animation"""
        if self.current_animation and self.current_animation.state() == QAbstractAnimation.Running:
            self.current_animation.stop()
            self.current_animation = None


class DoorIndicatorAnimator:
    """
    Manages animations for door state indicators
    Provides visual feedback for door operations
    """

    def __init__(self, widget: QWidget):
        self.widget = widget
        self.animation: Optional[QAbstractAnimation] = None

    def animate_opening(self) -> None:
        """Animate door opening indicator"""
        self._stop_animation()

        # Fade in with green tint
        self.animation = AnimationMixin.create_fade_animation(
            self.widget,
            start_opacity=0.3,
            end_opacity=1.0,
            duration=500
        )
        self.animation.start()

    def animate_closing(self) -> None:
        """Animate door closing indicator"""
        self._stop_animation()

        # Fade out
        self.animation = AnimationMixin.create_fade_animation(
            self.widget,
            start_opacity=1.0,
            end_opacity=0.3,
            duration=500
        )
        self.animation.start()

    def animate_open(self) -> None:
        """Animate fully open door"""
        self._stop_animation()

        # Solid indicator
        effect = QGraphicsOpacityEffect()
        effect.setOpacity(1.0)
        self.widget.setGraphicsEffect(effect)

    def _stop_animation(self) -> None:
        """Stop current animation"""
        if self.animation and self.animation.state() == QAbstractAnimation.Running:
            self.animation.stop()
