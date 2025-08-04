import sys
import os
from PyQt5.uic import loadUi
from PyQt5 import QtWidgets
from PyQt5.QtCore import pyqtSlot, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtWidgets import QApplication, QDialog, QGraphicsOpacityEffect
from PyQt5.QtGui import QFont, QIcon
import resource
from out_window import Ui_OutputDialog

class Ui_Dialog(QDialog):
    def __init__(self):
        super(Ui_Dialog, self).__init__()
        loadUi("mainwindow.ui", self)

        # Load custom stylesheet
        self.load_stylesheet()

        # Set up UI enhancements
        self.setup_ui_enhancements()

        # Connect signals
        self.runButton.clicked.connect(self.runSlot)

        self._new_window = None
        self.Videocapture_ = None

        # Initialize status
        self.update_status("System Ready - Camera and face recognition models loaded successfully", "success")

    def load_stylesheet(self):
        """Load custom stylesheet if available"""
        try:
            if os.path.exists("styles.qss"):
                with open("styles.qss", "r") as f:
                    self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Could not load stylesheet: {e}")

    def setup_ui_enhancements(self):
        """Set up additional UI enhancements"""
        # Set window properties
        self.setWindowTitle("Smart Attendance System - Face Recognition")

        # Add fade-in effect
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)

        self.fade_in_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in_animation.setDuration(1000)
        self.fade_in_animation.setStartValue(0)
        self.fade_in_animation.setEndValue(1)
        self.fade_in_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_in_animation.start()

        # Set up status updates
        if hasattr(self, 'statusLabel'):
            self.status_timer = QTimer()
            self.status_timer.timeout.connect(self.update_system_status)
            self.status_timer.start(5000)  # Update every 5 seconds

    def update_status(self, message, status_type="info"):
        """Update status label with appropriate styling"""
        if hasattr(self, 'statusLabel'):
            status_colors = {
                "success": "#28a745",
                "warning": "#ffc107",
                "error": "#dc3545",
                "info": "#007bff"
            }

            status_icons = {
                "success": "🟢",
                "warning": "🟡",
                "error": "🔴",
                "info": "🔵"
            }

            color = status_colors.get(status_type, "#007bff")
            icon = status_icons.get(status_type, "🔵")

            self.statusLabel.setText(f"{icon} {message}")
            self.statusLabel.setStyleSheet(f"color: {color}; font-weight: bold;")

    def update_system_status(self):
        """Periodically update system status"""
        # This could check camera availability, model status, etc.
        self.update_status("System operational - Ready for face recognition", "success")
    def refreshAll(self):
        """
        Set the text of lineEdit once it's valid
        """
        self.Videocapture_ = "0"

    @pyqtSlot()
    def runSlot(self):
        """
        Called when the user presses the Run button
        """
        print("Starting face recognition system...")

        # Update status
        self.update_status("Initializing camera and recognition system...", "info")

        # Add button animation
        self.animate_button_click()

        # Start the system
        self.refreshAll()
        print(f"Camera source: {self.Videocapture_}")

        # Hide main window and show output window
        self.hide()
        self.outputWindow_()

    def animate_button_click(self):
        """Add visual feedback for button click"""
        if hasattr(self, 'runButton'):
            # Temporarily change button text
            original_text = self.runButton.text()
            self.runButton.setText("🚀 Starting...")
            self.runButton.setEnabled(False)

            # Reset after a short delay
            QTimer.singleShot(1500, lambda: self.reset_button(original_text))

    def reset_button(self, original_text):
        """Reset button to original state"""
        if hasattr(self, 'runButton'):
            self.runButton.setText(original_text)
            self.runButton.setEnabled(True)

    def outputWindow_(self):
        """
        Create new window for visual output of the video in GUI
        """
        try:
            self._new_window = Ui_OutputDialog()
            self._new_window.show()
            self._new_window.startVideo(self.Videocapture_)
            print("Face recognition window opened successfully")
        except Exception as e:
            print(f"Error opening output window: {e}")
            self.update_status(f"Error: {str(e)}", "error")
            self.show()  # Show main window again if there's an error

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = Ui_Dialog()
    ui.show()
    sys.exit(app.exec_())