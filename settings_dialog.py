"""
Settings Dialog for Smart Attendance System
Provides configuration options for camera, recognition parameters, and UI preferences
"""

import json
import os
from PyQt5.QtWidgets import QDialog, QMessageBox
from PyQt5.uic import loadUi
from PyQt5.QtCore import pyqtSignal

class SettingsDialog(QDialog):
    # Signal emitted when settings are saved
    settings_saved = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super(SettingsDialog, self).__init__(parent)
        loadUi("settings.ui", self)
        
        # Default settings
        self.default_settings = {
            "camera_source": 0,
            "resolution": "640x480",
            "recognition_tolerance": 0.55,
            "frame_skip": 2,
            "gpu_enabled": False,
            "debug_mode": False
        }
        
        # Load current settings
        self.current_settings = self.load_settings()
        
        # Connect signals
        self.setup_connections()
        
        # Initialize UI with current settings
        self.load_ui_values()
    
    def setup_connections(self):
        """Connect button signals to their respective slots"""
        self.saveButton.clicked.connect(self.save_settings)
        self.resetButton.clicked.connect(self.reset_to_defaults)
        self.cancelButton.clicked.connect(self.reject)
    
    def load_settings(self):
        """Load settings from file or return defaults"""
        settings_file = "settings.json"
        
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
                # Merge with defaults to ensure all keys exist
                merged_settings = self.default_settings.copy()
                merged_settings.update(settings)
                return merged_settings
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self.default_settings.copy()
        else:
            return self.default_settings.copy()
    
    def save_settings_to_file(self, settings):
        """Save settings to file"""
        settings_file = "settings.json"
        
        try:
            with open(settings_file, 'w') as f:
                json.dump(settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def load_ui_values(self):
        """Load current settings into UI controls"""
        # Camera settings
        camera_source = self.current_settings.get("camera_source", 0)
        if camera_source == 0:
            self.cameraComboBox.setCurrentIndex(0)
        else:
            self.cameraComboBox.setCurrentIndex(1)
        
        # Resolution
        resolution = self.current_settings.get("resolution", "640x480")
        resolution_index = {
            "640x480": 0,
            "1280x720": 1,
            "1920x1080": 2
        }.get(resolution, 0)
        self.resolutionComboBox.setCurrentIndex(resolution_index)
        
        # Recognition parameters
        tolerance = self.current_settings.get("recognition_tolerance", 0.55)
        self.toleranceSpinBox.setValue(tolerance)
        
        frame_skip = self.current_settings.get("frame_skip", 2)
        self.frameSkipSpinBox.setValue(frame_skip)
        
        # Checkboxes
        gpu_enabled = self.current_settings.get("gpu_enabled", False)
        self.gpuCheckBox.setChecked(gpu_enabled)
        
        debug_mode = self.current_settings.get("debug_mode", False)
        self.debugCheckBox.setChecked(debug_mode)
    
    def get_ui_values(self):
        """Get current values from UI controls"""
        settings = {}
        
        # Camera settings
        camera_index = self.cameraComboBox.currentIndex()
        settings["camera_source"] = 0 if camera_index == 0 else 1
        
        # Resolution
        resolution_texts = ["640x480", "1280x720", "1920x1080"]
        resolution_index = self.resolutionComboBox.currentIndex()
        settings["resolution"] = resolution_texts[resolution_index]
        
        # Recognition parameters
        settings["recognition_tolerance"] = self.toleranceSpinBox.value()
        settings["frame_skip"] = self.frameSkipSpinBox.value()
        
        # Checkboxes
        settings["gpu_enabled"] = self.gpuCheckBox.isChecked()
        settings["debug_mode"] = self.debugCheckBox.isChecked()
        
        return settings
    
    def save_settings(self):
        """Save current settings and close dialog"""
        try:
            # Get values from UI
            new_settings = self.get_ui_values()
            
            # Validate settings
            if self.validate_settings(new_settings):
                # Save to file
                if self.save_settings_to_file(new_settings):
                    self.current_settings = new_settings
                    
                    # Emit signal with new settings
                    self.settings_saved.emit(new_settings)
                    
                    # Show success message
                    QMessageBox.information(
                        self, 
                        "Settings Saved", 
                        "Settings have been saved successfully!\n\nSome changes may require restarting the application."
                    )
                    
                    # Close dialog
                    self.accept()
                else:
                    QMessageBox.critical(
                        self, 
                        "Save Error", 
                        "Failed to save settings to file. Please check file permissions."
                    )
            
        except Exception as e:
            QMessageBox.critical(
                self, 
                "Error", 
                f"An error occurred while saving settings:\n{str(e)}"
            )
    
    def validate_settings(self, settings):
        """Validate settings values"""
        # Check tolerance range
        tolerance = settings.get("recognition_tolerance", 0.55)
        if not (0.3 <= tolerance <= 0.8):
            QMessageBox.warning(
                self, 
                "Invalid Settings", 
                "Recognition tolerance must be between 0.3 and 0.8"
            )
            return False
        
        # Check frame skip range
        frame_skip = settings.get("frame_skip", 2)
        if not (1 <= frame_skip <= 10):
            QMessageBox.warning(
                self, 
                "Invalid Settings", 
                "Frame skip must be between 1 and 10"
            )
            return False
        
        return True
    
    def reset_to_defaults(self):
        """Reset all settings to default values"""
        reply = QMessageBox.question(
            self, 
            "Reset Settings", 
            "Are you sure you want to reset all settings to their default values?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.current_settings = self.default_settings.copy()
            self.load_ui_values()
            
            QMessageBox.information(
                self, 
                "Settings Reset", 
                "All settings have been reset to their default values.\n\nClick 'Save Settings' to apply the changes."
            )
    
    def get_current_settings(self):
        """Return current settings dictionary"""
        return self.current_settings.copy()

# Utility function to load settings from anywhere in the application
def load_app_settings():
    """Load application settings"""
    dialog = SettingsDialog()
    return dialog.get_current_settings()

# Utility function to get a specific setting value
def get_setting(key, default=None):
    """Get a specific setting value"""
    settings = load_app_settings()
    return settings.get(key, default)
