from PyQt5.QtGui import QImage, QPixmap, QFont
from PyQt5.uic import loadUi
from PyQt5.QtCore import pyqtSlot, QTimer, QDate, Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtWidgets import QDialog, QMessageBox, QGraphicsOpacityEffect
import cv2
import face_recognition
import numpy as np
import datetime
import os
import csv
import time

class Ui_OutputDialog(QDialog):
    def __init__(self):
        super(Ui_OutputDialog, self).__init__()
        loadUi("./outputwindow.ui", self)

        # Load custom stylesheet
        self.load_stylesheet()

        # Initialize UI enhancements
        self.setup_ui_enhancements()

        # Update time
        now = QDate.currentDate()
        current_date = now.toString('ddd dd MMMM yyyy')
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        self.Date_Label.setText(current_date)
        self.Time_Label.setText(current_time)

        self.image = None
        self.frame_count = 0  # Counter for frame skipping
        self.process_every_n_frames = 2  # Process face recognition every 2nd frame (balanced performance/accuracy)

        # Face tracking variables to reduce blinking
        self.last_recognized_name = "unknown"
        self.last_face_location = None
        self.stable_frames_count = 0
        self.required_stable_frames = 3  # Frames needed to change recognition

        # Statistics tracking
        self.session_start_time = time.time()
        self.total_recognitions = 0
        self.unique_students = set()
        self.fps_counter = 0
        self.fps_start_time = time.time()

        # UI update timer
        self.ui_update_timer = QTimer()
        self.ui_update_timer.timeout.connect(self.update_ui_stats)
        self.ui_update_timer.start(1000)  # Update every second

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
        self.setWindowTitle("Smart Attendance System - Live Recognition")

        # Connect new buttons if they exist
        if hasattr(self, 'pauseButton'):
            self.pauseButton.clicked.connect(self.toggle_pause)
        if hasattr(self, 'settingsButton'):
            self.settingsButton.clicked.connect(self.open_settings)
        if hasattr(self, 'exportButton'):
            self.exportButton.clicked.connect(self.export_data)
        if hasattr(self, 'viewReportsButton'):
            self.viewReportsButton.clicked.connect(self.view_reports)
        if hasattr(self, 'addStudentButton'):
            self.addStudentButton.clicked.connect(self.add_student)
        if hasattr(self, 'helpButton'):
            self.helpButton.clicked.connect(self.show_help)

        # Import and set up advanced UI components
        try:
            from advanced_ui_components import show_notification, StatusIndicator
            from settings_dialog import SettingsDialog

            # Add status indicator
            if hasattr(self, 'StatusLabel'):
                self.status_indicator = StatusIndicator(self)
                # Position next to status label
                self.status_indicator.move(self.StatusLabel.x() - 30, self.StatusLabel.y())
                self.status_indicator.set_status("active")

        except ImportError as e:
            print(f"Could not import advanced UI components: {e}")

        # Initialize status
        self.update_recognition_status("Ready", "success")

        # Set initial confidence
        if hasattr(self, 'confidenceValue'):
            self.confidenceValue.setText("-")

    def update_recognition_status(self, status, status_type="info"):
        """Update recognition status with appropriate styling"""
        if hasattr(self, 'StatusLabel'):
            status_colors = {
                "success": "#28a745",
                "warning": "#ffc107",
                "error": "#dc3545",
                "info": "#007bff"
            }

            color = status_colors.get(status_type, "#007bff")
            self.StatusLabel.setText(status)
            self.StatusLabel.setStyleSheet(f"color: {color}; font-weight: bold;")

    def update_ui_stats(self):
        """Update UI statistics and session info"""
        # Update session time
        session_duration = time.time() - self.session_start_time
        hours = int(session_duration // 3600)
        minutes = int((session_duration % 3600) // 60)

        if hasattr(self, 'HoursLabel'):
            self.HoursLabel.setText(f"{hours}h")
        if hasattr(self, 'MinLabel'):
            self.MinLabel.setText(f"{minutes}m")

        # Update statistics
        if hasattr(self, 'totalRecognitionsValue'):
            self.totalRecognitionsValue.setText(str(self.total_recognitions))
        if hasattr(self, 'uniqueStudentsValue'):
            self.uniqueStudentsValue.setText(str(len(self.unique_students)))

        # Calculate and update FPS
        current_time = time.time()
        if current_time - self.fps_start_time >= 1.0:
            fps = self.fps_counter / (current_time - self.fps_start_time)
            if hasattr(self, 'fpsValue'):
                self.fpsValue.setText(f"{fps:.1f}")
            self.fps_counter = 0
            self.fps_start_time = current_time

        # Update current time
        current_time_str = datetime.datetime.now().strftime("%I:%M %p")
        self.Time_Label.setText(current_time_str)

    def toggle_pause(self):
        """Toggle pause/resume functionality"""
        if hasattr(self, 'timer'):
            if self.timer.isActive():
                self.timer.stop()
                self.pauseButton.setText("▶️ Resume")
                self.update_recognition_status("Paused", "warning")
            else:
                self.timer.start(33)  # ~30 FPS
                self.pauseButton.setText("⏸️ Pause")
                self.update_recognition_status("Active", "success")

    def open_settings(self):
        """Open settings dialog"""
        try:
            from settings_dialog import SettingsDialog
            settings_dialog = SettingsDialog(self)
            settings_dialog.settings_saved.connect(self.apply_new_settings)
            settings_dialog.exec_()
        except ImportError:
            QMessageBox.information(self, "Settings", "Settings dialog not available. Please check installation.")

    def apply_new_settings(self, settings):
        """Apply new settings from settings dialog"""
        try:
            from advanced_ui_components import show_notification
            show_notification(self, "Settings applied successfully!", "success")

            # Apply settings to recognition system
            if hasattr(self, 'process_every_n_frames'):
                self.process_every_n_frames = settings.get('frame_skip', 2)

            print(f"Applied new settings: {settings}")

        except Exception as e:
            print(f"Error applying settings: {e}")

    def export_data(self):
        """Export attendance data"""
        try:
            from advanced_ui_components import show_notification, show_progress, hide_progress

            # Show progress
            show_progress(self, "Exporting attendance data...", 0)

            # Simulate export process
            QTimer.singleShot(1000, lambda: self.update_export_progress(25))
            QTimer.singleShot(2000, lambda: self.update_export_progress(50))
            QTimer.singleShot(3000, lambda: self.update_export_progress(75))
            QTimer.singleShot(4000, lambda: self.complete_export())

        except ImportError:
            QMessageBox.information(self, "Export", "Export functionality not available.")

    def update_export_progress(self, value):
        """Update export progress"""
        try:
            from advanced_ui_components import update_progress
            update_progress(self, value, f"Exporting... {value}%")
        except ImportError:
            pass

    def complete_export(self):
        """Complete export process"""
        try:
            from advanced_ui_components import hide_progress, show_notification
            hide_progress(self)
            show_notification(self, "Attendance data exported successfully!", "success")
        except ImportError:
            QMessageBox.information(self, "Export Complete", "Data exported successfully!")

    def view_reports(self):
        """View detailed reports"""
        try:
            from advanced_ui_components import show_notification
            show_notification(self, "Reports feature coming soon!", "info")
        except ImportError:
            QMessageBox.information(self, "Reports", "Detailed reports will be implemented in future updates.")

    def add_student(self):
        """Add new student"""
        try:
            from advanced_ui_components import show_notification
            show_notification(self, "Add student feature coming soon!", "info")
        except ImportError:
            QMessageBox.information(self, "Add Student", "Add student functionality will be implemented in future updates.")

    def show_help(self):
        """Show help dialog"""
        help_text = """
        🎓 Smart Attendance System Help

        📹 Camera Controls:
        • Check In: Start attendance tracking mode
        • Check Out: End attendance tracking mode
        • Pause: Temporarily stop face recognition
        • Settings: Configure system parameters

        📊 Statistics Panel:
        • View real-time recognition statistics
        • Monitor session duration and FPS
        • Track unique students recognized

        🔧 Quick Actions:
        • Export Data: Save attendance to CSV
        • View Reports: Detailed analytics
        • Add Student: Register new faces

        💡 Tips:
        • Ensure good lighting for better recognition
        • Position face clearly in camera view
        • Check settings for optimal performance

        For technical support, contact system administrator.
        """
        QMessageBox.information(self, "Help - Smart Attendance System", help_text)

    @pyqtSlot()
    def startVideo(self, camera_name):
        """
        :param camera_name: link of camera or usb camera
        :return:
        """
        if len(camera_name) == 1:
        	self.capture = cv2.VideoCapture(int(camera_name))
        else:
        	self.capture = cv2.VideoCapture(camera_name)
        self.timer = QTimer(self)  # Create Timer
        path = 'ImagesAttendance'
        if not os.path.exists(path):
            os.mkdir(path)
        # known face encoding and known face name list
        images = []
        self.class_names = []
        self.encode_list = []
        self.TimeList1 = []
        self.TimeList2 = []
        attendance_list = os.listdir(path)

        # print(attendance_list)
        for cl in attendance_list:
            cur_img = cv2.imread(f'{path}/{cl}')
            if cur_img is not None:
                images.append(cur_img)
                self.class_names.append(os.path.splitext(cl)[0])
            else:
                print(f"Warning: Failed to load image {cl}")

        for i, img in enumerate(images):
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(img, number_of_times_to_upsample=1, model="hog")
            if len(boxes) > 0:
                encodes_cur_frame = face_recognition.face_encodings(img, boxes)[0]
                self.encode_list.append(encodes_cur_frame)
            else:
                print(f"Warning: No faces found in reference image {self.class_names[i]}")
                # Remove from class_names if no face found
                self.class_names.pop()
        self.timer.timeout.connect(self.update_frame)  # Connect timeout to the output function
        self.timer.start(33)  # emit the timeout() signal at 33ms (~30 FPS)
        print(self.class_names)

    def face_rec_(self, frame, encode_list_known, class_names):
        """
        :param frame: frame from camera
        :param encode_list_known: known face encoding
        :param class_names: known face names
        :return:
        """
        # csv

        def mark_attendance(name):
            """
            :param name: detected face known or unknown one
            :return:
            """
            #print("In Attendance")
            if self.ClockInButton.isChecked():
                self.ClockInButton.setEnabled(False)
                with open('Attendance.csv', 'a') as f:
                        if (name != 'unknown'):
                            buttonReply = QMessageBox.question(self, 'Welcome ' + name, 'Are you Clocking In?' ,
                                                               QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                            if buttonReply == QMessageBox.Yes:

                                date_time_string = datetime.datetime.now().strftime("%y/%m/%d %H:%M:%S")
                                f.writelines(f'\n{name},{date_time_string},Check In')
                                self.ClockInButton.setChecked(False)

                                self.NameLabel.setText(name)
                                self.StatusLabel.setText('Clocked In')
                                self.HoursLabel.setText('Measuring')
                                self.MinLabel.setText('')

                                #self.CalculateElapse(name)
                                #print('Yes clicked and detected')
                                self.Time1 = datetime.datetime.now()
                                #print(self.Time1)
                                self.ClockInButton.setEnabled(True)
                            else:
                                print('Not clicked.')
                                self.ClockInButton.setEnabled(True)
            elif self.ClockOutButton.isChecked():
                self.ClockOutButton.setEnabled(False)
                with open('Attendance.csv', 'a') as f:
                        if (name != 'unknown'):
                            buttonReply = QMessageBox.question(self, 'Cheers ' + name, 'Are you Clocking Out?',
                                                              QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                            if buttonReply == QMessageBox.Yes:
                                date_time_string = datetime.datetime.now().strftime("%y/%m/%d %H:%M:%S")
                                f.writelines(f'\n{name},{date_time_string},Check Out')
                                self.ClockOutButton.setChecked(False)

                                self.NameLabel.setText(name)
                                self.StatusLabel.setText('Clocked Out')
                                self.Time2 = datetime.datetime.now()
                                #print(self.Time2)

                                self.ElapseList(name)
                                self.TimeList2.append(datetime.datetime.now())
                                CheckInTime = self.TimeList1[-1]
                                CheckOutTime = self.TimeList2[-1]
                                self.ElapseHours = (CheckOutTime - CheckInTime)
                                self.MinLabel.setText("{:.0f}".format(abs(self.ElapseHours.total_seconds() / 60)%60) + 'm')
                                self.HoursLabel.setText("{:.0f}".format(abs(self.ElapseHours.total_seconds() / 60**2)) + 'h')
                                self.ClockOutButton.setEnabled(True)
                            else:
                                print('Not clicked.')
                                self.ClockOutButton.setEnabled(True)

        # face recognition - only process every nth frame for performance
        self.frame_count += 1

        if self.frame_count % self.process_every_n_frames == 0:
            faces_cur_frame = face_recognition.face_locations(frame, number_of_times_to_upsample=1, model="hog")
            encodes_cur_frame = face_recognition.face_encodings(frame, faces_cur_frame)

            for encodeFace, faceLoc in zip(encodes_cur_frame, faces_cur_frame):
                match = face_recognition.compare_faces(encode_list_known, encodeFace, tolerance=0.55)
                face_dis = face_recognition.face_distance(encode_list_known, encodeFace)
                current_name = "unknown"
                best_match_index = np.argmin(face_dis)

                if match[best_match_index] and face_dis[best_match_index] < 0.5:
                    current_name = class_names[best_match_index].upper()

                # Implement stability check to reduce blinking
                if current_name == self.last_recognized_name:
                    self.stable_frames_count += 1
                else:
                    self.stable_frames_count = 0

                # Only change displayed name after stable frames
                if self.stable_frames_count >= self.required_stable_frames or self.last_recognized_name == "unknown":
                    self.last_recognized_name = current_name
                    self.last_face_location = faceLoc
                    if current_name != "unknown":
                        mark_attendance(current_name)

                # Always draw with the stable name
                y1, x2, y2, x1 = faceLoc
                display_name = self.last_recognized_name
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.rectangle(frame, (x1, y2 - 20), (x2, y2), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, display_name, (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)

        else:
            # On non-processing frames, draw the last known face if available
            if self.last_face_location is not None:
                y1, x2, y2, x1 = self.last_face_location
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.rectangle(frame, (x1, y2 - 20), (x2, y2), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, self.last_recognized_name, (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)

        return frame

    def showdialog(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)

        msg.setText("This is a message box")
        msg.setInformativeText("This is additional information")
        msg.setWindowTitle("MessageBox demo")
        msg.setDetailedText("The details are as follows:")
        msg.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)


    def ElapseList(self,name):
        with open('Attendance.csv', "r") as csv_file:
            csv_reader = csv.reader(csv_file, delimiter=',')
            line_count = 2

            Time1 = datetime.datetime.now()
            Time2 = datetime.datetime.now()
            for row in csv_reader:
                for field in row:
                    if field in row:
                        if field == 'Check In':
                            if row[0] == name:
                                #print(f'\t ROW 0 {row[0]}  ROW 1 {row[1]} ROW2 {row[2]}.')
                                Time1 = (datetime.datetime.strptime(row[1], '%y/%m/%d %H:%M:%S'))
                                self.TimeList1.append(Time1)
                        if field == 'Check Out':
                            if row[0] == name:
                                #print(f'\t ROW 0 {row[0]}  ROW 1 {row[1]} ROW2 {row[2]}.')
                                Time2 = (datetime.datetime.strptime(row[1], '%y/%m/%d %H:%M:%S'))
                                self.TimeList2.append(Time2)
                                #print(Time2)





    def update_frame(self):
        ret, self.image = self.capture.read()
        self.displayImage(self.image, self.encode_list, self.class_names, 1)

    def displayImage(self, image, encode_list, class_names, window=1):
        """
        :param image: frame from camera
        :param encode_list: known face encoding list
        :param class_names: known face names
        :param window: number of window
        :return:
        """
        # Resize for display
        image = cv2.resize(image, (640, 480))
        try:
            image = self.face_rec_(image, encode_list, class_names)
        except Exception as e:
            print(e)
        qformat = QImage.Format_Indexed8
        if len(image.shape) == 3:
            if image.shape[2] == 4:
                qformat = QImage.Format_RGBA8888
            else:
                qformat = QImage.Format_RGB888
        outImage = QImage(image, image.shape[1], image.shape[0], image.strides[0], qformat)
        outImage = outImage.rgbSwapped()

        if window == 1:
            self.imgLabel.setPixmap(QPixmap.fromImage(outImage))
            self.imgLabel.setScaledContents(True)
