import sys
import random
import math
import psutil
from datetime import datetime
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QTextEdit, QFrame, QProgressBar
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPointF, QRectF, QSize
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF, QLinearGradient, QRadialGradient, QFont

# --- JARVIS High-Tech cyan colors ---
PRIMARY_COLOR = QColor("#00f3ff")   # Bright modern electric cyan
SECONDARY_COLOR = QColor("#005a88") # Deep electric blue
BG_COLOR = QColor("#020608")        # Ultra dark abyss blue
TEXT_COLOR = QColor("#e0fbff")      # Pale cyan-white
WARNING_COLOR = QColor("#ff3300")   # Warning red for paused state

class LeftRadarPanel(QWidget):
    """Left side circular telemetry readouts and clock."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(250)
        
        layout = QVBoxLayout(self)
        
        # Digital Clock
        self.clock_label = QLabel()
        self.clock_label.setFont(QFont("Segoe UI", 42, QFont.Weight.Bold))
        self.clock_label.setStyleSheet(f"color: {PRIMARY_COLOR.name()};")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.clock_label)
        
        # CPU/RAM generic stats
        self.stats_title = QLabel("T E L E M E T R Y   S T R E A M")
        self.stats_title.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.stats_title.setStyleSheet(f"color: {SECONDARY_COLOR.name()}; margin-top: 20px; letter-spacing: 2px;")
        layout.addWidget(self.stats_title)

        # CPU Bar
        self.cpu_label = QLabel("CORE PROCESSOR")
        self.cpu_label.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.cpu_label.setStyleSheet(f"color: {TEXT_COLOR.name()}; margin-top: 10px;")
        layout.addWidget(self.cpu_label)
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setTextVisible(False)
        self.cpu_bar.setFixedHeight(6)
        self.cpu_bar.setStyleSheet(self._progress_style())
        layout.addWidget(self.cpu_bar)

        # RAM Bar
        self.ram_label = QLabel("MEMORY ALLOCATION")
        self.ram_label.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.ram_label.setStyleSheet(f"color: {TEXT_COLOR.name()}; margin-top: 10px;")
        layout.addWidget(self.ram_label)
        self.ram_bar = QProgressBar()
        self.ram_bar.setTextVisible(False)
        self.ram_bar.setFixedHeight(6)
        self.ram_bar.setStyleSheet(self._progress_style())
        layout.addWidget(self.ram_bar)
        
        layout.addStretch()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_data)
        self.timer.start(1000)
        
        self.radar_angle = 0
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.animate)
        self.anim_timer.start(50)
        
    def animate(self):
        self.radar_angle = (self.radar_angle + 3) % 360
        self.update()

    def _progress_style(self):
        return f"""
            QProgressBar {{
                border: 1px solid rgba(0, 90, 136, 100);
                background-color: rgba(0, 5, 10, 200);
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 rgba(0, 90, 136, 255), stop:1 {PRIMARY_COLOR.name()});
                border-radius: 3px;
            }}
        """

    def update_data(self):
        now = datetime.now()
        self.clock_label.setText(now.strftime("%H:%M:%S"))
        
        # Real system stats
        cpu = int(psutil.cpu_percent())
        ram = int(psutil.virtual_memory().percent)
        
        self.cpu_label.setText(f"CORE PROCESSOR [ {cpu}% ]")
        self.cpu_bar.setValue(cpu)
        
        self.ram_label.setText(f"MEMORY ALLOC [ {ram}% ]")
        self.ram_bar.setValue(ram)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw a radar sweeping arc at the bottom left
        w = self.width()
        h = self.height()
        
        center = QPointF(w/2, h - 100)
        radius = 80
        
        pen = QPen(SECONDARY_COLOR)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawEllipse(center, radius, radius)
        
        # Radar sweep
        painter.setPen(Qt.PenStyle.NoPen)
        grad = QLinearGradient(center.x(), center.y(), center.x() + radius, center.y())
        grad.setColorAt(0, QColor(0, 229, 255, 100))
        grad.setColorAt(1, QColor(0, 229, 255, 0))
        painter.setBrush(QBrush(grad))
        
        painter.save()
        painter.translate(center)
        painter.rotate(self.radar_angle)
        # draw a pie slice
        painter.drawPie(QRectF(-radius, -radius, 2*radius, 2*radius), 0, 45 * 16)
        painter.restore()

class CentralArcReactor(QWidget):
    """The highly complex central visualizer based on the jarvis imaage.png."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(500, 500)
        self.is_paused = False
        self.angles = [0.0, 0.0, 0.0, 0.0] # Multiple rotating elements
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30) # ~30fps

    def animate(self):
        if not self.is_paused:
            self.angles[0] = (self.angles[0] + 1) % 360     # Outer slow
            self.angles[1] = (self.angles[1] - 2) % 360     # Mid reverse
            self.angles[2] = (self.angles[2] + 3.5) % 360   # Inner fast
            self.angles[3] = (self.angles[3] - 1.5) % 360   # Dashed reverse
            self.update()

    def set_paused(self, paused):
        self.is_paused = paused
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_x = width / 2
        center_y = height / 2
        
        main_c = WARNING_COLOR if self.is_paused else PRIMARY_COLOR
        sec_c  = QColor(main_c)
        sec_c.setAlpha(100)
        main_c_alpha = QColor(main_c)
        
        painter.translate(center_x, center_y)
        
        # 1. Outer Tech Frame (Static)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pen = QPen(sec_c)
        pen.setWidth(2)
        painter.setPen(pen)
        radius = min(width, height) / 2 - 20
        
        # Draw tick marks around the edge with glowing effect
        for i in range(72):
            length = 20 if i % 6 == 0 else 8
            if i % 6 == 0:
                painter.setPen(QPen(QColor(main_c.red(), main_c.green(), main_c.blue(), 200), 2))
            else:
                painter.setPen(QPen(sec_c, 1))
            painter.drawLine(0, int(radius), 0, int(radius - length))
            painter.rotate(5)

        # 2. Outer Rotating Ring (Split Plasma Arcs)
        pen = QPen(main_c)
        pen.setWidth(8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.save()
        painter.rotate(self.angles[0])
        r1 = radius - 35
        
        rect1 = QRectF(-r1, -r1, 2*r1, 2*r1)
        painter.drawArc(rect1, 0, 80 * 16)
        painter.drawArc(rect1, 120 * 16, 80 * 16)
        painter.drawArc(rect1, 240 * 16, 80 * 16)
        painter.restore()

        # 3. Dashed Rotating Mid-Ring
        pen = QPen(QColor(main_c.red(), main_c.green(), main_c.blue(), 150))
        pen.setWidth(15)
        pen.setDashPattern([2, 4])
        painter.setPen(pen)
        painter.save()
        painter.rotate(self.angles[3])
        r2 = radius - 75
        painter.drawEllipse(QPointF(0, 0), r2, r2)
        painter.restore()

        # 4. Heavy Segmented Inner Ring
        pen = QPen(sec_c)
        pen.setWidth(25)
        pen.setDashPattern([10, 2, 4, 2])
        painter.setPen(pen)
        painter.save()
        painter.rotate(self.angles[1])
        r3 = radius - 120
        painter.drawEllipse(QPointF(0, 0), r3, r3)
        painter.restore()

        # 5. Core Lens and Intense Glow
        core_r = radius - 150
        gradient = QRadialGradient(0, 0, core_r)
        
        if self.is_paused:
            gradient.setColorAt(0, WARNING_COLOR)
            gradient.setColorAt(0.6, QColor(WARNING_COLOR.red(), WARNING_COLOR.green(), WARNING_COLOR.blue(), 100))
            gradient.setColorAt(1, QColor(0,0,0,0))
        else:
            glow = abs(math.sin(math.radians(self.angles[2]))) * 100 + 155
            glow_c = QColor(main_c)
            glow_c.setAlpha(int(glow))
            
            gradient.setColorAt(0, QColor(255, 255, 255, int(glow))) # White hot center
            gradient.setColorAt(0.3, glow_c)
            gradient.setColorAt(0.8, QColor(main_c.red(), main_c.green(), main_c.blue(), 50))
            gradient.setColorAt(1, QColor(0,0,0,0))
            
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(QPointF(0, 0), core_r, core_r)
        
        # 6. Center Sphere Solid Core
        painter.setBrush(QBrush(QColor(main_c.red(), main_c.green(), main_c.blue(), 200)))
        inner_r = core_r - 25
        painter.drawEllipse(QPointF(0, 0), inner_r, inner_r)


import subprocess
from PyQt6.QtWidgets import QSlider, QPushButton, QStyle, QGraphicsDropShadowEffect, QDial, QWidget, QHBoxLayout, QVBoxLayout
from PyQt6.QtCore import pyqtSlot, pyqtSignal, QPointF, Qt, QRectF
from PyQt6.QtGui import QIcon, QPainter, QPen, QColor, QFont, QRadialGradient, QConicalGradient
import ctypes

class CircularDialControl(QWidget):
    """Futuristic DJ Ring control for Volume and Brightness."""
    valueChanged = pyqtSignal(int)
    
    def __init__(self, title, initial_value=50, parent=None):
        super().__init__(parent)
        self.title = title
        self._value = initial_value
        self.setFixedSize(120, 140)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.is_dragging = False
        
    def value(self):
        return self._value
        
    def setValue(self, val):
        self._value = max(0, min(100, int(val)))
        self.update()
        self.valueChanged.emit(self._value)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True
            self._update_value_from_pos(event.position())
            
    def mouseMoveEvent(self, event):
        if self.is_dragging:
            self._update_value_from_pos(event.position())
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = False
            
    def wheelEvent(self, event):
        # Allow scrolling to adjust the dial
        delta = event.angleDelta().y() // 120
        self.setValue(self._value + (delta * 5)) # Step by 5%
        event.accept()
            
    def _update_value_from_pos(self, pos):
        # Calculate angle from center of the dial
        center_x = self.width() / 2
        center_y = self.height() / 2 - 10 # Offset for title
        
        dx = pos.x() - center_x
        dy = center_y - pos.y() # Invert Y for standard Cartesian
        
        import math
        angle = math.degrees(math.atan2(dx, dy))
        # Map angle -135 to 135 to 0-100 range (with deadzone at bottom)
        if angle < 0:
            angle += 360
            
        # We want 0 at bottom left (around 225 deg), 100 at bottom right (around 135 deg)
        # Simplify: Top is 0. 
        # Range: -140 deg to 140 deg
        raw_angle = math.degrees(math.atan2(dx, dy))
        
        # Clamp to visual bounds
        if raw_angle < -140: raw_angle = -140
        if raw_angle > 140: raw_angle = 140
        
        # Normalize to 0-100
        # -140 -> 0%, 140 -> 100%
        normalized = (raw_angle + 140) / 280.0 * 100
        self.setValue(normalized)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        center = QPointF(w/2, h/2 - 10)
        radius = 45
        
        # 1. Background Ring Track
        pen_bg = QPen(QColor(0, 30, 50, 150))
        pen_bg.setWidth(8)
        pen_bg.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_bg)
        
        rect = QRectF(center.x() - radius, center.y() - radius, radius*2, radius*2)
        # Start at 230 deg, span 260 deg (leaving bottom gap)
        painter.drawArc(rect, -50 * 16, 280 * 16)
        
        # 2. Foreground Value Arc
        span_angle = int((self._value / 100.0) * 280 * 16)
        if span_angle > 0:
            # Gradient based on value (Blue -> Cyan)
            grad = QConicalGradient(center, -90)
            grad.setColorAt(0, PRIMARY_COLOR)
            grad.setColorAt(0.5, SECONDARY_COLOR)
            grad.setColorAt(1, PRIMARY_COLOR)
            
            pen_fg = QPen(QBrush(grad), 8)
            pen_fg.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen_fg)
            painter.drawArc(rect, 230 * 16, -span_angle)
            
        # 3. Inner Glow/Surface
        painter.setPen(Qt.PenStyle.NoPen)
        inner_grad = QRadialGradient(center, radius - 10)
        inner_grad.setColorAt(0, QColor(0, 243, 255, 20))
        inner_grad.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(inner_grad)
        painter.drawEllipse(center, radius - 5, radius - 5)
        
        # 4. Text Overlay: Value
        painter.setPen(PRIMARY_COLOR)
        painter.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        painter.drawText(QRectF(0, 0, w, h-20), Qt.AlignmentFlag.AlignCenter, f"{self._value}%")
        
        # 5. Text Overlay: Title
        painter.setPen(TEXT_COLOR)
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(QRectF(0, h-25, w, 20), Qt.AlignmentFlag.AlignCenter, self.title)

# Try importing pycaw for Windows Volume
try:
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    HAS_PYCAW = True
except ImportError:
    HAS_PYCAW = False

try:
    import screen_brightness_control as sbc
    HAS_SBC = True
except ImportError:
    HAS_SBC = False

class InteractiveToggle(QPushButton):
    """A custom toggle button mimicking a tech switch."""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setChecked(True) # Default ON
        self.setFixedSize(150, 25)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_style()
        self.toggled.connect(self.update_style)

    def update_style(self):
        if self.isChecked():
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: rgba(0, 243, 255, 30);
                    color: {TEXT_COLOR.name()};
                    border: 1px solid {PRIMARY_COLOR.name()};
                    border-left: 4px solid {PRIMARY_COLOR.name()};
                    font-family: "Segoe UI"; font-weight: bold; font-size: 11px;
                    border-radius: 4px;
                }}
                QPushButton:hover {{ 
                    background-color: rgba(0, 243, 255, 60); 
                    border: 1px solid {TEXT_COLOR.name()};
                }}
            """)
            self.setText(self.text().replace("[ OFF ]", "[ ON  ]"))
            if "[ ON  ]" not in self.text():
                 self.setText(f"[ ON  ] {self.text()}")
            # Add glow effect
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(15)
            shadow.setColor(QColor(0, 243, 255, 150))
            shadow.setOffset(0, 0)
            self.setGraphicsEffect(shadow)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: rgba(10, 15, 20, 150);
                    color: #557788;
                    border: 1px solid #113344;
                    border-left: 4px solid #113344;
                    font-family: "Segoe UI"; font-weight: bold; font-size: 11px;
                    border-radius: 4px;
                }}
                QPushButton:hover {{ background-color: rgba(20, 30, 40, 180); }}
            """)
            self.setText(self.text().replace("[ ON  ]", "[ OFF ]"))
            self.setGraphicsEffect(None)

class AppLaunchButton(QPushButton):
    """Button to launch system apps, with support for icons."""
    def __init__(self, text, app_cmd, icon_type=None, parent=None):
        super().__init__(text, parent)
        self.app_cmd = app_cmd
        self.setFixedSize(200, 35)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Add basic icons
        if icon_type == "folder":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirHomeIcon))
        elif icon_type == "web":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DriveNetIcon))
        elif icon_type == "media":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        elif icon_type == "chat":
            # Using a messaging like standard command link icon
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_CommandLink))
        elif icon_type == "settings":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        elif icon_type == "calculator":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        elif icon_type == "system":
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))
        elif icon_type == "camera":
            # Just mimicking a camera or save icon
            self.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
            
        self.setIconSize(QSize(20, 20))
            
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(0, 20, 40, 0.5);
                color: {PRIMARY_COLOR.name()};
                border: 1px solid rgba(0, 90, 136, 150);
                border-radius: 6px;
                text-align: left;
                padding: 8px 15px;
                font-family: "Segoe UI"; font-size: 12px; font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 rgba(0, 243, 255, 60), stop:1 rgba(0, 20, 40, 0.5));
                border: 1px solid {PRIMARY_COLOR.name()};
                color: {TEXT_COLOR.name()};
            }}
            QPushButton:pressed {{
                background-color: rgba(0, 243, 255, 100);
            }}
        """)
        self.clicked.connect(self.launch_app)

    def launch_app(self):
        try:
            # Popen doesn't block the UI
            subprocess.Popen(self.app_cmd, shell=True)
        except Exception as e:
            print(f"Failed to launch app: {e}")

class RightLogPanel(QFrame):
    """Right panel with system controls and interactive apps."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(300)
        self.setStyleSheet(f"background-color: transparent;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # --- System Controls Section ---
        controls_label = QLabel("SYSTEM CONTROLS")
        controls_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        controls_label.setStyleSheet(f"color: {PRIMARY_COLOR.name()}; background-color: {SECONDARY_COLOR.name()}; padding: 5px;")
        layout.addWidget(controls_label)
        
        # Voice Toggle
        self.voice_toggle = InteractiveToggle("Voice System")
        layout.addWidget(self.voice_toggle)
        
        # Wi-Fi Row
        wifi_layout = QHBoxLayout()
        self.wifi_toggle = InteractiveToggle("Wi-Fi Settings")
        self.wifi_status = QLabel("Checking...")
        self.wifi_status.setFont(QFont("Segoe UI", 9))
        self.wifi_status.setStyleSheet(f"color: {TEXT_COLOR.name()};")
        wifi_layout.addWidget(self.wifi_toggle)
        wifi_layout.addWidget(self.wifi_status, stretch=1)
        layout.addLayout(wifi_layout)
        
        # Bluetooth Row
        bt_layout = QHBoxLayout()
        self.bt_toggle = InteractiveToggle("BT Settings")
        self.bt_status = QLabel("Checking...")
        self.bt_status.setFont(QFont("Segoe UI", 9))
        self.bt_status.setStyleSheet(f"color: {TEXT_COLOR.name()};")
        bt_layout.addWidget(self.bt_toggle)
        bt_layout.addWidget(self.bt_status, stretch=1)
        layout.addLayout(bt_layout)
        
        # Overriding default toggle styling for these settings buttons since they act more like links now
        self.wifi_toggle.setCheckable(False)
        self.bt_toggle.setCheckable(False)
        self.wifi_toggle.setText("Wi-Fi Settings")
        self.bt_toggle.setText("BT Settings")
        
        self.wifi_toggle.clicked.connect(self.open_wifi_settings)
        self.bt_toggle.clicked.connect(self.open_bt_settings)
        
        # Status Polling Timer
        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.poll_system_status)
        self.status_timer.start(5000) # Poll every 5s
        self.poll_system_status() # Initial poll
        
        layout.addSpacing(10)
        
        # --- Audio & Brightness DJ Rings ---
        dials_layout = QHBoxLayout()
        
        # Master Volume Dial
        self.vol_dial = CircularDialControl("MASTER VOL")
        # Try to get Windows master volume to set initial position
        self.windows_vol = None
        if HAS_PYCAW:
            try:
                devices = AudioUtilities.GetSpeakers()
                raw_device = getattr(devices, '_dev', devices)
                interface = raw_device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self.windows_vol = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
                current_vol = self.windows_vol.GetMasterVolumeLevelScalar()
                self.vol_dial.setValue(int(current_vol * 100))
            except Exception as e:
                print(f"Pycaw init error: {e}")
                self.vol_dial.setValue(50)
        else:
            self.vol_dial.setValue(50)
            
        self.vol_dial.valueChanged.connect(self.change_volume)
        dials_layout.addWidget(self.vol_dial, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Display Brightness Dial
        self.bright_dial = CircularDialControl("BRIGHTNESS")
        if HAS_SBC:
            try:
                current_bright = sbc.get_brightness()[0]
                self.bright_dial.setValue(current_bright)
            except Exception as e:
                print(f"SBC init error: {e}")
                self.bright_dial.setValue(50)
        else:
            self.bright_dial.setValue(50)
            
        self.bright_dial.valueChanged.connect(self.change_brightness)
        dials_layout.addWidget(self.bright_dial, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addLayout(dials_layout)

        layout.addSpacing(10)
        
        # --- System Apps Section ---
        apps_label = QLabel("QUICK APPS")
        apps_label.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        apps_label.setStyleSheet(f"color: {PRIMARY_COLOR.name()}; background-color: {SECONDARY_COLOR.name()}; padding: 5px;")
        layout.addWidget(apps_label)
        
        # Launch buttons with icons
        self.btn_explorer = AppLaunchButton("Files Explorer", "explorer.exe", icon_type="folder")
        self.btn_chrome = AppLaunchButton("Google Chrome", "start chrome", icon_type="web")
        self.btn_spotify = AppLaunchButton("Spotify", "start spotify", icon_type="media")
        self.btn_whatsapp = AppLaunchButton("WhatsApp", "start whatsapp:", icon_type="chat")
        self.btn_settings = AppLaunchButton("Settings", "start ms-settings:", icon_type="settings")
        self.btn_taskmgr = AppLaunchButton("Task Manager", "taskmgr.exe", icon_type="system")
        self.btn_calc = AppLaunchButton("Calculator", "calc.exe", icon_type="calculator")
        self.btn_screenshot = AppLaunchButton("Take Screenshot", "", icon_type="camera")
        self.btn_screenshot.clicked.disconnect()
        self.btn_screenshot.clicked.connect(self.take_screenshot)

        layout.addWidget(self.btn_explorer)
        layout.addWidget(self.btn_chrome)
        layout.addWidget(self.btn_spotify)
        layout.addWidget(self.btn_whatsapp)
        layout.addWidget(self.btn_settings)
        layout.addWidget(self.btn_taskmgr)
        layout.addWidget(self.btn_calc)
        layout.addWidget(self.btn_screenshot)
        
        layout.addStretch(1)
        
        # --- Terminal Log Output ---
        log_label = QLabel("ACTIVITY LOG")
        log_label.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        log_label.setStyleSheet(f"color: {TEXT_COLOR.name()};")
        layout.addWidget(log_label)
        
        self.activity_log = QTextEdit()
        self.activity_log.setReadOnly(True)
        self.activity_log.setStyleSheet(f"""
            QTextEdit {{
                background-color: rgba(0, 10, 15, 0.7);
                color: {PRIMARY_COLOR.name()};
                border: 1px solid {SECONDARY_COLOR.name()};
                font-family: Consolas;
                font-size: 11px;
            }}
        """)
        self.activity_log.setFixedHeight(200) # Slightly shorter to make room for apps
        layout.addWidget(self.activity_log)

    def change_volume(self, value):
        if self.windows_vol and HAS_PYCAW:
            try:
                # SetMasterVolumeLevelScalar takes a float between 0.0 and 1.0
                vol_level = float(value) / 100.0
                self.windows_vol.SetMasterVolumeLevelScalar(vol_level, None)
                self.append_log(f"[SYSTEM] Master Volume set to {value}%")
            except Exception as e:
                self.append_log(f"[ERROR] Vol control failed: {e}")
        else:
            self.append_log(f"[MUTE] Volume UI set to {value}% (pycaw not loaded)")

    def change_brightness(self, value):
        if HAS_SBC:
            try:
                sbc.set_brightness(value)
                self.append_log(f"[SYSTEM] Display Brightness set to {value}%")
            except Exception as e:
                self.append_log(f"[ERROR] Brightness control failed: {e}")
        else:
            self.append_log(f"[SIMULATED] Brightness UI set to {value}% (sbc not loaded)")

    def poll_system_status(self):
        # Poll Wi-Fi
        try:
            r = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            if 'State' in r.stdout and 'connected' in r.stdout:
                ssid_match = [line for line in r.stdout.split('\n') if 'SSID' in line and 'BSSID' not in line]
                if ssid_match:
                    ssid = ssid_match[0].split(':')[-1].strip()
                    self.wifi_status.setText(f"Connected: {ssid}")
                    self.wifi_status.setStyleSheet(f"color: {PRIMARY_COLOR.name()};")
                else:
                    self.wifi_status.setText("Connected")
            else:
                self.wifi_status.setText("Disconnected")
                self.wifi_status.setStyleSheet("color: #888888;")
        except Exception:
            self.wifi_status.setText("Error reading state")
            
        # Poll BT
        try:
            # A lightweight powershell check to see if Bluetooth service is running/ok
            r2 = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-Service bthserv | Select-Object -ExpandProperty Status"], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            if 'Running' in r2.stdout:
                self.bt_status.setText("Active")
                self.bt_status.setStyleSheet(f"color: {PRIMARY_COLOR.name()};")
            else:
                self.bt_status.setText("Inactive")
                self.bt_status.setStyleSheet("color: #888888;")
        except Exception:
            self.bt_status.setText("Error reading state")

        # Poll Volume
        if HAS_PYCAW and hasattr(self, 'windows_vol') and self.windows_vol and hasattr(self, 'vol_dial') and not self.vol_dial.is_dragging:
            try:
                current_vol = self.windows_vol.GetMasterVolumeLevelScalar()
                new_val = int(current_vol * 100)
                if new_val != self.vol_dial.value():
                    self.vol_dial.blockSignals(True)
                    self.vol_dial.setValue(new_val)
                    self.vol_dial.blockSignals(False)
            except Exception:
                pass
                
        # Poll Brightness
        if HAS_SBC and hasattr(self, 'bright_dial') and not self.bright_dial.is_dragging:
            try:
                current_bright = sbc.get_brightness()[0]
                if current_bright != self.bright_dial.value():
                    self.bright_dial.blockSignals(True)
                    self.bright_dial.setValue(current_bright)
                    self.bright_dial.blockSignals(False)
            except Exception:
                pass

    def open_wifi_settings(self):
        try:
            subprocess.Popen("start ms-settings:network-wifi", shell=True)
            self.append_log("[SYSTEM] Opened Native Wi-Fi Settings")
        except Exception as e:
            self.append_log(f"[ERROR] Failed to open Wi-Fi settings: {e}")

    def open_bt_settings(self):
        try:
            subprocess.Popen("start ms-settings:bluetooth", shell=True)
            self.append_log("[SYSTEM] Opened Native BT Settings")
        except Exception as e:
            self.append_log(f"[ERROR] Failed to open BT settings: {e}")

    def take_screenshot(self):
        import os
        from datetime import datetime
        from PyQt6.QtWidgets import QApplication
        
        # Hide the UI temporarily or just snap it. Usually people want the HUD in the screenshot!
        # Well, if they want HUD, we just grab everything.
        screen = QApplication.primaryScreen()
        if screen:
            screenshot = screen.grabWindow(0)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            filepath = os.path.join(os.path.expanduser("~"), "Desktop", filename)
            screenshot.save(filepath, 'png')
            self.append_log(f"[SYSTEM] Screenshot saved to Desktop: {filename}")

    def update_skills(self, skills_dict):
        pass
        
    def append_log(self, text):
        self.activity_log.append(text)
        sb = self.activity_log.verticalScrollBar()
        sb.setValue(sb.maximum())



class JarvisGUI(QMainWindow):
    # Signals for cross-thread processing
    update_log_signal = pyqtSignal(str)
    update_skills_signal = pyqtSignal(dict)
    
    def __init__(self, pause_event):
        super().__init__()
        self.pause_event = pause_event
        self.is_paused = False
        
        self.setWindowTitle("JARVIS HUD")
        self.resize(1280, 720) # 720p HD base
        
        # Frameless and Deep Dark Background mimicking the image
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet(f"QMainWindow {{ background-color: {BG_COLOR.name()}; }}")
        
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {BG_COLOR.name()};")
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)
        
        # 1. Left Data / Radar
        self.left_panel = LeftRadarPanel()
        main_layout.addWidget(self.left_panel)
        
        # 2. Main Center HUD (Reactor)
        self.visualizer = CentralArcReactor()
        main_layout.addWidget(self.visualizer, stretch=3)
        
        # 3. Right Terminal & Skills
        self.right_panel = RightLogPanel()
        main_layout.addWidget(self.right_panel)
        
        # Connect Signals
        self.update_log_signal.connect(self.right_panel.append_log)
        self.update_skills_signal.connect(self.right_panel.update_skills)
        self.right_panel.voice_toggle.toggled.connect(self.on_voice_toggle_clicked)
        
        # Animation timer for GUI lines
        self.line_offset = 0
        self.hud_timer = QTimer(self)
        self.hud_timer.timeout.connect(self.animate_hud)
        self.hud_timer.start(50)

    def animate_hud(self):
        if not self.is_paused:
            self.line_offset = (self.line_offset + 1) % 40
            self.update()

    def paintEvent(self, event):
        """Draw generic HUD framing lines across the whole window."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw gradient glow around the edges of the window
        w = self.width()
        h = self.height()
        
        # Edge glows
        edge_glow = QLinearGradient(0, 0, 0, 40)
        edge_glow.setColorAt(0, QColor(0, 243, 255, 30))
        edge_glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.fillRect(0, 0, w, 40, edge_glow)
        
        edge_glow_b = QLinearGradient(0, h, 0, h - 40)
        edge_glow_b.setColorAt(0, QColor(0, 243, 255, 30))
        edge_glow_b.setColorAt(1, QColor(0, 0, 0, 0))
        painter.fillRect(0, h - 40, w, 40, edge_glow_b)
        
        pen = QPen(SECONDARY_COLOR)
        pen.setWidth(1)
        painter.setPen(pen)
        
        # Tech lines
        painter.drawLine(10, 10, w - 10, 10)
        painter.drawLine(10, h - 10, w - 10, h - 10)
        
        # Add tech corner accents
        painter.setPen(QPen(PRIMARY_COLOR, 2))
        painter.drawLine(10, 10, 40, 10)
        painter.drawLine(10, 10, 10, 40)
        
        painter.drawLine(w - 10, 10, w - 40, 10)
        painter.drawLine(w - 10, 10, w - 10, 40)
        
        painter.drawLine(10, h - 10, 40, h - 10)
        painter.drawLine(10, h - 10, 10, h - 40)
        
        painter.drawLine(w - 10, h - 10, w - 40, h - 10)
        painter.drawLine(w - 10, h - 10, w - 10, h - 40)
        
        painter.setPen(QPen(SECONDARY_COLOR, 1))
        painter.drawLine(w - 320, 50, w - 320, h - 50) # Right panel separator
        painter.drawLine(280, 50, 280, h - 50) # Left panel separator
        
        # Animated scanning lines fading
        if hasattr(self, 'line_offset'):
            scan_pen = QPen(QColor(0, 243, 255, 20)) # Faint bright cyan
            scan_pen.setWidth(2)
            painter.setPen(scan_pen)
            for y in range(0, h, 40):
                current_y = (y + self.line_offset) % h
                painter.drawLine(0, current_y, w, current_y)

    def mousePressEvent(self, event):
        # Prevent default toggle_pause on click, we now use the explicit button
        pass
        
    def on_voice_toggle_clicked(self, checked):
        # Toggle button naturally sets to False when unchecked (Off)
        # However, our is_paused logic is inversed: False means running, True means paused
        # If checked is True, we want is_paused to be False (running)
        # If checked is False, we want is_paused to be True (paused)
        self.is_paused = not checked
        self.visualizer.set_paused(self.is_paused)
        
        if self.is_paused:
            self.pause_event.set()
            self.right_panel.append_log("[SYS_INTERRUPT] Voice Auth Paused.")
        else:
            self.pause_event.clear()
            self.right_panel.append_log("[SYS_INTERRUPT] Voice Auth Resumed.")

    def toggle_pause(self):
        # Keep this for programmatic pauses if needed, and update the button
        self.is_paused = not self.is_paused
        self.visualizer.set_paused(self.is_paused)
        
        # Update the UI toggle to match without re-triggering the signal
        self.right_panel.voice_toggle.blockSignals(True)
        self.right_panel.voice_toggle.setChecked(not self.is_paused)
        # Ensure styling updates too
        self.right_panel.voice_toggle.update_style()
        self.right_panel.voice_toggle.blockSignals(False)
        
        if self.is_paused:
            self.pause_event.set()
            self.right_panel.append_log("[SYS_INTERRUPT] Voice Auth Paused.")
        else:
            self.pause_event.clear()
            self.right_panel.append_log("[SYS_INTERRUPT] Voice Auth Resumed.")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()

def run_gui(pause_event, app_context=None):
    app = QApplication(sys.argv)
    window = JarvisGUI(pause_event)
    
    if app_context is not None:
        app_context['gui_window'] = window
        
    # Optional: window.showFullScreen() can be used here for true HUD feel
    window.showFullScreen()
    sys.exit(app.exec())
