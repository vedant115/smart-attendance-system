"""
Advanced UI Components for Smart Attendance System
Includes progress bars, notifications, status indicators, and enhanced user feedback
"""

from PyQt5.QtWidgets import (QWidget, QLabel, QProgressBar, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QFrame, QGraphicsOpacityEffect,
                             QSystemTrayIcon, QMenu, QAction, QApplication)
from PyQt5.QtCore import QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon, QPixmap, QPainter
import sys

class StatusIndicator(QWidget):
    """Custom status indicator widget with color-coded states"""
    
    def __init__(self, parent=None):
        super(StatusIndicator, self).__init__(parent)
        self.setFixedSize(20, 20)
        self.status = "inactive"  # inactive, active, warning, error
        self.is_blinking = False
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.toggle_visibility)
        
    def set_status(self, status, blink=False):
        """Set status and optionally enable blinking"""
        self.status = status
        self.is_blinking = blink
        
        if blink:
            self.blink_timer.start(500)  # Blink every 500ms
        else:
            self.blink_timer.stop()
            self.setVisible(True)
        
        self.update()
    
    def toggle_visibility(self):
        """Toggle visibility for blinking effect"""
        self.setVisible(not self.isVisible())
    
    def paintEvent(self, event):
        """Custom paint event for status indicator"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Define colors for different states
        colors = {
            "inactive": QColor(108, 117, 125),  # Gray
            "active": QColor(40, 167, 69),      # Green
            "warning": QColor(255, 193, 7),     # Yellow
            "error": QColor(220, 53, 69)        # Red
        }
        
        color = colors.get(self.status, colors["inactive"])
        painter.setBrush(color)
        painter.setPen(color)
        
        # Draw circle
        painter.drawEllipse(2, 2, 16, 16)

class NotificationWidget(QWidget):
    """Custom notification widget with auto-hide functionality"""
    
    def __init__(self, parent=None):
        super(NotificationWidget, self).__init__(parent)
        self.setup_ui()
        self.hide()
        
        # Animation setup
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)
        
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(300)
        
        # Auto-hide timer
        self.auto_hide_timer = QTimer()
        self.auto_hide_timer.setSingleShot(True)
        self.auto_hide_timer.timeout.connect(self.hide_notification)
    
    def setup_ui(self):
        """Set up notification UI"""
        self.setFixedHeight(60)
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 123, 255, 0.9);
                border-radius: 8px;
                border: 2px solid #007bff;
            }
            QLabel {
                color: white;
                font-weight: bold;
                padding: 5px;
            }
        """)
        
        layout = QHBoxLayout()
        self.icon_label = QLabel("ℹ️")
        self.icon_label.setFixedSize(30, 30)
        self.message_label = QLabel("")
        self.close_button = QPushButton("✕")
        self.close_button.setFixedSize(25, 25)
        self.close_button.clicked.connect(self.hide_notification)
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.message_label, 1)
        layout.addWidget(self.close_button)
        
        self.setLayout(layout)
    
    def show_notification(self, message, notification_type="info", duration=3000):
        """Show notification with specified message and type"""
        # Set icon and style based on type
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        colors = {
            "info": "#007bff",
            "success": "#28a745",
            "warning": "#ffc107",
            "error": "#dc3545"
        }
        
        self.icon_label.setText(icons.get(notification_type, "ℹ️"))
        self.message_label.setText(message)
        
        color = colors.get(notification_type, "#007bff")
        self.setStyleSheet(f"""
            QWidget {{
                background-color: rgba({self.hex_to_rgb(color)}, 0.9);
                border-radius: 8px;
                border: 2px solid {color};
            }}
            QLabel {{
                color: white;
                font-weight: bold;
                padding: 5px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                color: white;
                font-weight: bold;
            }}
        """)
        
        # Show with fade-in animation
        self.show()
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
        self.fade_animation.start()
        
        # Set auto-hide timer
        if duration > 0:
            self.auto_hide_timer.start(duration)
    
    def hide_notification(self):
        """Hide notification with fade-out animation"""
        self.fade_animation.setStartValue(1)
        self.fade_animation.setEndValue(0)
        self.fade_animation.finished.connect(self.hide)
        self.fade_animation.start()
        
        self.auto_hide_timer.stop()
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB string"""
        hex_color = hex_color.lstrip('#')
        return ', '.join(str(int(hex_color[i:i+2], 16)) for i in (0, 2, 4))

class ProgressIndicator(QWidget):
    """Custom progress indicator with status text"""
    
    def __init__(self, parent=None):
        super(ProgressIndicator, self).__init__(parent)
        self.setup_ui()
        self.hide()
    
    def setup_ui(self):
        """Set up progress indicator UI"""
        layout = QVBoxLayout()
        
        self.status_label = QLabel("Processing...")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                text-align: center;
                background-color: #ecf0f1;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                  stop: 0 #3498db, stop: 1 #2980b9);
                border-radius: 6px;
            }
        """)
        
        layout.addWidget(self.status_label)
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)
        self.setFixedHeight(80)
    
    def show_progress(self, message="Processing...", value=0):
        """Show progress indicator with message and value"""
        self.status_label.setText(message)
        self.progress_bar.setValue(value)
        self.show()
    
    def update_progress(self, value, message=None):
        """Update progress value and optionally message"""
        self.progress_bar.setValue(value)
        if message:
            self.status_label.setText(message)
    
    def hide_progress(self):
        """Hide progress indicator"""
        self.hide()

class SystemTrayManager:
    """System tray icon manager for the application"""
    
    def __init__(self, parent=None):
        self.parent = parent
        self.tray_icon = None
        self.setup_tray_icon()
    
    def setup_tray_icon(self):
        """Set up system tray icon"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        
        # Create tray icon
        self.tray_icon = QSystemTrayIcon(self.parent)
        
        # Set icon (you can replace with your app icon)
        icon = self.create_default_icon()
        self.tray_icon.setIcon(icon)
        
        # Create context menu
        tray_menu = QMenu()
        
        show_action = QAction("Show", self.parent)
        show_action.triggered.connect(self.show_application)
        tray_menu.addAction(show_action)
        
        hide_action = QAction("Hide", self.parent)
        hide_action.triggered.connect(self.hide_application)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("Quit", self.parent)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        
        # Connect signals
        self.tray_icon.activated.connect(self.tray_icon_activated)
        
        # Show tray icon
        self.tray_icon.show()
    
    def create_default_icon(self):
        """Create a default icon for the system tray"""
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor(0, 123, 255))
        return QIcon(pixmap)
    
    def show_application(self):
        """Show the main application window"""
        if self.parent:
            self.parent.show()
            self.parent.raise_()
            self.parent.activateWindow()
    
    def hide_application(self):
        """Hide the main application window"""
        if self.parent:
            self.parent.hide()
    
    def tray_icon_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_application()
    
    def show_message(self, title, message, icon=QSystemTrayIcon.Information):
        """Show system tray notification"""
        if self.tray_icon:
            self.tray_icon.showMessage(title, message, icon, 3000)

class LoadingSpinner(QWidget):
    """Custom loading spinner widget"""
    
    def __init__(self, parent=None):
        super(LoadingSpinner, self).__init__(parent)
        self.setFixedSize(50, 50)
        self.angle = 0
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.rotate)
        
        self.hide()
    
    def start_spinning(self):
        """Start the spinning animation"""
        self.show()
        self.timer.start(50)  # Update every 50ms
    
    def stop_spinning(self):
        """Stop the spinning animation"""
        self.timer.stop()
        self.hide()
    
    def rotate(self):
        """Rotate the spinner"""
        self.angle = (self.angle + 10) % 360
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for spinner"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw spinning circle
        painter.translate(25, 25)
        painter.rotate(self.angle)
        
        painter.setPen(QColor(0, 123, 255))
        painter.setBrush(QColor(0, 123, 255))
        
        for i in range(8):
            painter.drawEllipse(-3, -20, 6, 6)
            painter.rotate(45)

# Utility functions for easy integration
def show_notification(parent, message, notification_type="info", duration=3000):
    """Show a notification on the parent widget"""
    if not hasattr(parent, '_notification_widget'):
        parent._notification_widget = NotificationWidget(parent)
        # Position at top of parent
        parent._notification_widget.setGeometry(10, 10, parent.width() - 20, 60)
    
    parent._notification_widget.show_notification(message, notification_type, duration)

def show_progress(parent, message="Processing...", value=0):
    """Show progress indicator on parent widget"""
    if not hasattr(parent, '_progress_widget'):
        parent._progress_widget = ProgressIndicator(parent)
        # Position at center of parent
        x = (parent.width() - 300) // 2
        y = (parent.height() - 80) // 2
        parent._progress_widget.setGeometry(x, y, 300, 80)
    
    parent._progress_widget.show_progress(message, value)

def update_progress(parent, value, message=None):
    """Update progress indicator"""
    if hasattr(parent, '_progress_widget'):
        parent._progress_widget.update_progress(value, message)

def hide_progress(parent):
    """Hide progress indicator"""
    if hasattr(parent, '_progress_widget'):
        parent._progress_widget.hide_progress()
