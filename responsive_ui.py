"""
Responsive UI utilities for Smart Attendance System
Handles dynamic resizing and scaling for different screen sizes
"""

from PyQt5.QtWidgets import QApplication, QDesktopWidget
from PyQt5.QtCore import QRect, QSize
from PyQt5.QtGui import QFont

class ResponsiveUI:
    """Utility class for responsive UI management"""
    
    def __init__(self):
        self.screen = QDesktopWidget().screenGeometry()
        self.screen_width = self.screen.width()
        self.screen_height = self.screen.height()
        
        # Define breakpoints
        self.breakpoints = {
            'small': 1024,
            'medium': 1366,
            'large': 1920,
            'xlarge': 2560
        }
        
        self.current_breakpoint = self.get_current_breakpoint()
    
    def get_current_breakpoint(self):
        """Determine current screen size breakpoint"""
        if self.screen_width <= self.breakpoints['small']:
            return 'small'
        elif self.screen_width <= self.breakpoints['medium']:
            return 'medium'
        elif self.screen_width <= self.breakpoints['large']:
            return 'large'
        else:
            return 'xlarge'
    
    def scale_size(self, base_size, scale_factor=None):
        """Scale size based on screen resolution"""
        if scale_factor is None:
            scale_factors = {
                'small': 0.8,
                'medium': 1.0,
                'large': 1.2,
                'xlarge': 1.5
            }
            scale_factor = scale_factors.get(self.current_breakpoint, 1.0)
        
        if isinstance(base_size, QSize):
            return QSize(
                int(base_size.width() * scale_factor),
                int(base_size.height() * scale_factor)
            )
        elif isinstance(base_size, (list, tuple)) and len(base_size) == 2:
            return (
                int(base_size[0] * scale_factor),
                int(base_size[1] * scale_factor)
            )
        else:
            return int(base_size * scale_factor)
    
    def get_responsive_font_size(self, base_size):
        """Get responsive font size based on screen resolution"""
        font_scales = {
            'small': 0.9,
            'medium': 1.0,
            'large': 1.1,
            'xlarge': 1.3
        }
        
        scale = font_scales.get(self.current_breakpoint, 1.0)
        return int(base_size * scale)
    
    def get_responsive_geometry(self, base_geometry):
        """Get responsive geometry for widgets"""
        if isinstance(base_geometry, QRect):
            x = int(base_geometry.x() * self.get_width_scale())
            y = int(base_geometry.y() * self.get_height_scale())
            width = int(base_geometry.width() * self.get_width_scale())
            height = int(base_geometry.height() * self.get_height_scale())
            return QRect(x, y, width, height)
        
        return base_geometry
    
    def get_width_scale(self):
        """Get width scaling factor"""
        base_width = 1920  # Base design width
        return min(self.screen_width / base_width, 1.5)  # Cap at 1.5x
    
    def get_height_scale(self):
        """Get height scaling factor"""
        base_height = 1080  # Base design height
        return min(self.screen_height / base_height, 1.5)  # Cap at 1.5x
    
    def center_window(self, window):
        """Center window on screen"""
        window_geometry = window.frameGeometry()
        center_point = QDesktopWidget().availableGeometry().center()
        window_geometry.moveCenter(center_point)
        window.move(window_geometry.topLeft())
    
    def apply_responsive_sizing(self, widget):
        """Apply responsive sizing to a widget and its children"""
        # Get current geometry
        current_geometry = widget.geometry()
        
        # Apply responsive scaling
        new_geometry = self.get_responsive_geometry(current_geometry)
        widget.setGeometry(new_geometry)
        
        # Apply responsive font sizing
        current_font = widget.font()
        new_font_size = self.get_responsive_font_size(current_font.pointSize())
        current_font.setPointSize(new_font_size)
        widget.setFont(current_font)
        
        # Recursively apply to children
        for child in widget.findChildren(type(widget)):
            if child.parent() == widget:  # Only direct children
                self.apply_responsive_sizing(child)

class ResponsiveMainWindow:
    """Mixin class for responsive main windows"""
    
    def __init__(self):
        self.responsive_ui = ResponsiveUI()
        self.setup_responsive_features()
    
    def setup_responsive_features(self):
        """Set up responsive features for the window"""
        # Set minimum and maximum sizes based on screen
        min_size = self.responsive_ui.scale_size((800, 600))
        max_size = self.responsive_ui.scale_size((1600, 1200))
        
        if hasattr(self, 'setMinimumSize'):
            self.setMinimumSize(QSize(*min_size))
        if hasattr(self, 'setMaximumSize'):
            self.setMaximumSize(QSize(*max_size))
    
    def resizeEvent(self, event):
        """Handle window resize events"""
        if hasattr(super(), 'resizeEvent'):
            super().resizeEvent(event)
        
        # Update responsive elements
        self.update_responsive_layout()
    
    def update_responsive_layout(self):
        """Update layout based on current window size"""
        # This method should be overridden by subclasses
        pass
    
    def showEvent(self, event):
        """Handle window show events"""
        if hasattr(super(), 'showEvent'):
            super().showEvent(event)
        
        # Center window and apply responsive sizing
        self.responsive_ui.center_window(self)
        self.apply_responsive_styling()
    
    def apply_responsive_styling(self):
        """Apply responsive styling to the window"""
        # Update font sizes based on screen resolution
        self.update_responsive_fonts()
        
        # Update spacing and margins
        self.update_responsive_spacing()
    
    def update_responsive_fonts(self):
        """Update font sizes for responsive design"""
        base_font_sizes = {
            'title': 18,
            'subtitle': 14,
            'body': 11,
            'small': 9
        }
        
        for widget_name, base_size in base_font_sizes.items():
            widgets = self.findChildren(type(self), widget_name)
            for widget in widgets:
                font = widget.font()
                responsive_size = self.responsive_ui.get_responsive_font_size(base_size)
                font.setPointSize(responsive_size)
                widget.setFont(font)
    
    def update_responsive_spacing(self):
        """Update spacing and margins for responsive design"""
        # This can be customized based on specific needs
        pass

class ResponsiveStylesheet:
    """Generate responsive stylesheets"""
    
    def __init__(self, responsive_ui):
        self.responsive_ui = responsive_ui
    
    def generate_responsive_css(self):
        """Generate CSS based on current screen size"""
        breakpoint = self.responsive_ui.current_breakpoint
        
        # Base styles
        css = """
        QDialog {
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                        stop: 0 #f8f9fa, stop: 1 #e9ecef);
        }
        """
        
        # Breakpoint-specific styles
        if breakpoint == 'small':
            css += """
            QGroupBox {
                margin: 5px;
                padding: 8px;
            }
            QPushButton {
                padding: 6px 12px;
                font-size: 10px;
            }
            """
        elif breakpoint == 'medium':
            css += """
            QGroupBox {
                margin: 8px;
                padding: 10px;
            }
            QPushButton {
                padding: 8px 16px;
                font-size: 11px;
            }
            """
        elif breakpoint == 'large':
            css += """
            QGroupBox {
                margin: 10px;
                padding: 12px;
            }
            QPushButton {
                padding: 10px 20px;
                font-size: 12px;
            }
            """
        else:  # xlarge
            css += """
            QGroupBox {
                margin: 12px;
                padding: 15px;
            }
            QPushButton {
                padding: 12px 24px;
                font-size: 14px;
            }
            """
        
        return css

# Utility functions
def get_responsive_ui():
    """Get a ResponsiveUI instance"""
    return ResponsiveUI()

def apply_responsive_design(widget):
    """Apply responsive design to any widget"""
    responsive_ui = ResponsiveUI()
    responsive_ui.apply_responsive_sizing(widget)

def get_responsive_stylesheet():
    """Get responsive stylesheet for current screen"""
    responsive_ui = ResponsiveUI()
    stylesheet_generator = ResponsiveStylesheet(responsive_ui)
    return stylesheet_generator.generate_responsive_css()
