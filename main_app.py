import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QDateEdit, QHeaderView, QStackedWidget,
                             QFrame, QComboBox, QTextEdit, QDialogButtonBox, QFileDialog, QDoubleSpinBox,
                             QSystemTrayIcon, QMenu, QAction)
from PyQt5.QtCore import Qt, QDate, QTimer, QPropertyAnimation, QRect, QPoint
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPainter, QColor
from datetime import datetime
from database_manager import DatabaseManager
from user_auth import User
from finance_models import Expense, Budget
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import csv

# Color constants
PRIMARY_COLOR = "#2C3E50"
SECONDARY_COLOR = "#3498DB"
SUCCESS_COLOR = "#27AE60"
WARNING_COLOR = "#F39C12"
DANGER_COLOR = "#E74C3C"
LIGHT_BG = "#ECF0F1"
WHITE = "#FFFFFF"
TEXT_COLOR = "#2C3E50"
ACCENT_COLOR = "#9B59B6"

class NotificationWidget(QWidget):
    """Custom notification popup widget"""
    def __init__(self, parent, title, message, icon_type="info"):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(350, 100)
        
        self.icon_type = icon_type
        self.setup_ui(title, message)
        
        # Auto-close timer
        self.close_timer = QTimer()
        self.close_timer.timeout.connect(self.fade_out)
        self.close_timer.start(5000)  # 5 seconds
    
    def setup_ui(self, title, message):
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Background frame
        frame = QFrame()
        if self.icon_type == "warning":
            bg_color = WARNING_COLOR
        elif self.icon_type == "error":
            bg_color = DANGER_COLOR
        elif self.icon_type == "success":
            bg_color = SUCCESS_COLOR
        else:
            bg_color = SECONDARY_COLOR
        
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 10px;
                border: 2px solid {WHITE};
            }}
        """)
        
        frame_layout = QHBoxLayout()
        frame_layout.setContentsMargins(15, 10, 15, 10)
        
        # Icon
        if self.icon_type == "warning":
            icon_text = "⚠️"
        elif self.icon_type == "error":
            icon_text = "❌"
        elif self.icon_type == "success":
            icon_text = "✅"
        else:
            icon_text = "ℹ️"
        
        icon_label = QLabel(icon_text)
        icon_label.setFont(QFont("Arial", 24))
        frame_layout.addWidget(icon_label)
        
        # Text content
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 11, QFont.Bold))
        title_label.setStyleSheet(f"color: {WHITE};")
        text_layout.addWidget(title_label)
        
        msg_label = QLabel(message)
        msg_label.setFont(QFont("Arial", 9))
        msg_label.setStyleSheet(f"color: {WHITE};")
        msg_label.setWordWrap(True)
        text_layout.addWidget(msg_label)
        
        frame_layout.addLayout(text_layout, 1)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFont(QFont("Arial", 12, QFont.Bold))
        close_btn.setFixedSize(25, 25)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {WHITE};
                border: none;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.2);
                border-radius: 12px;
            }}
        """)
        close_btn.clicked.connect(self.fade_out)
        frame_layout.addWidget(close_btn, alignment=Qt.AlignTop)
        
        frame.setLayout(frame_layout)
        layout.addWidget(frame)
        self.setLayout(layout)
    
    def fade_out(self):
        self.close()

class NotificationCenter(QWidget):
    """Notification center to show all alerts"""
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowFlags(Qt.Popup)
        self.setFixedSize(400, 500)
        self.notifications = []
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Header
        header = QLabel("🔔 Notifications")
        header.setFont(QFont("Arial", 16, QFont.Bold))
        header.setStyleSheet(f"color: {TEXT_COLOR}; padding: 10px;")
        layout.addWidget(header)
        
        # Notification list
        self.notif_list = QVBoxLayout()
        self.notif_list.setSpacing(10)
        layout.addLayout(self.notif_list)
        
        layout.addStretch()
        
        # Clear all button
        clear_btn = QPushButton("Clear All")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
                padding: 8px;
            }}
            QPushButton:hover {{ background-color: #C0392B; }}
        """)
        clear_btn.clicked.connect(self.clear_all)
        layout.addWidget(clear_btn)
        
        self.setLayout(layout)
        self.setStyleSheet(f"background-color: {WHITE}; border-radius: 10px; border: 2px solid #DDD;")
    
    def add_notification(self, title, message, notif_type="info"):
        notif_frame = QFrame()
        notif_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT_BG};
                border-radius: 5px;
                padding: 10px;
            }}
        """)
        
        notif_layout = QHBoxLayout()
        
        if notif_type == "warning":
            icon = "⚠️"
        elif notif_type == "error":
            icon = "❌"
        elif notif_type == "success":
            icon = "✅"
        else:
            icon = "ℹ️"
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 16))
        notif_layout.addWidget(icon_label)
        
        text_layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 10, QFont.Bold))
        text_layout.addWidget(title_label)
        
        msg_label = QLabel(message)
        msg_label.setFont(QFont("Arial", 9))
        msg_label.setWordWrap(True)
        text_layout.addWidget(msg_label)
        
        notif_layout.addLayout(text_layout)
        notif_frame.setLayout(notif_layout)
        
        self.notif_list.addWidget(notif_frame)
        self.notifications.append(notif_frame)
    
    def clear_all(self):
        for notif in self.notifications:
            notif.deleteLater()
        self.notifications.clear()

class ChartCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super(ChartCanvas, self).__init__(fig)

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle("💰 Personal Finance Tracker")
        self.setGeometry(100, 100, 600, 700)
        self.setStyleSheet(f"background-color: {LIGHT_BG};")
        
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QFrame()
        header.setStyleSheet(f"background-color: {PRIMARY_COLOR};")
        header.setFixedHeight(250)
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(20, 40, 20, 40)
        header_layout.setSpacing(15)
        header_layout.setAlignment(Qt.AlignCenter)
        
        logo = QLabel("💰")
        logo.setFont(QFont("Arial", 100))
        logo.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(logo)
        
        title = QLabel("Personal Finance Tracker")
        title.setFont(QFont("Arial", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"color: {WHITE};")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Manage your finances with ease")
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #BDC3C7;")
        header_layout.addWidget(subtitle)
        
        header.setLayout(header_layout)
        main_layout.addWidget(header)
        
        form_container = QWidget()
        form_container.setStyleSheet(f"background-color: {LIGHT_BG};")
        form_layout = QVBoxLayout()
        form_layout.setContentsMargins(40, 30, 40, 30)
        form_layout.setSpacing(15)
        
        username_label = QLabel("👤 Username")
        username_label.setFont(QFont("Arial", 11, QFont.Bold))
        username_label.setStyleSheet(f"color: {TEXT_COLOR};")
        form_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setFont(QFont("Arial", 12))
        self.username_input.setFixedHeight(45)
        self.username_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {WHITE};
                border: 2px solid #DDD;
                border-radius: 5px;
                padding: 8px 12px;
                color: {TEXT_COLOR};
            }}
            QLineEdit:focus {{ border: 2px solid {SECONDARY_COLOR}; }}
        """)
        self.username_input.returnPressed.connect(self.login)
        form_layout.addWidget(self.username_input)
        
        password_label = QLabel("🔒 Password")
        password_label.setFont(QFont("Arial", 11, QFont.Bold))
        password_label.setStyleSheet(f"color: {TEXT_COLOR};")
        form_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFont(QFont("Arial", 12))
        self.password_input.setFixedHeight(45)
        self.password_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {WHITE};
                border: 2px solid #DDD;
                border-radius: 5px;
                padding: 8px 12px;
                color: {TEXT_COLOR};
            }}
            QLineEdit:focus {{ border: 2px solid {SECONDARY_COLOR}; }}
        """)
        self.password_input.returnPressed.connect(self.login)
        form_layout.addWidget(self.password_input)
        
        form_layout.addSpacing(20)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        login_btn = QPushButton("Login")
        login_btn.setFont(QFont("Arial", 12, QFont.Bold))
        login_btn.setFixedHeight(50)
        login_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SECONDARY_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #2980B9; }}
        """)
        login_btn.clicked.connect(self.login)
        button_layout.addWidget(login_btn)
        
        signup_btn = QPushButton("Sign Up")
        signup_btn.setFont(QFont("Arial", 12, QFont.Bold))
        signup_btn.setFixedHeight(50)
        signup_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        signup_btn.clicked.connect(self.signup)
        button_layout.addWidget(signup_btn)
        
        form_layout.addLayout(button_layout)
        form_layout.addStretch()
        
        form_container.setLayout(form_layout)
        main_layout.addWidget(form_container)
        
        central.setLayout(main_layout)
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Input Required", "Please enter both username and password")
            return
        
        try:
            user = User.login(self.db, username, password)
            self.open_main_app(user)
        except Exception as e:
            QMessageBox.critical(self, "Login Failed", str(e))
    
    def signup(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Input Required", "Please enter both username and password")
            return
        
        if len(password) < 4:
            QMessageBox.warning(self, "Weak Password", "Password must be at least 4 characters")
            return
        
        try:
            user = User.signup(self.db, username, password)
            QMessageBox.information(self, "Success", "Account created successfully!")
            self.open_main_app(user)
        except Exception as e:
            QMessageBox.critical(self, "Signup Failed", str(e))
    
    def open_main_app(self, user):
        self.main_window = MainWindow(user, self.db)
        self.main_window.show()
        self.close()


class MainWindow(QMainWindow):
    def __init__(self, user, db):
        super().__init__()
        self.current_user = user
        self.db = db
        self.categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Healthcare", "Education", "Other"]
        self.notifications_list = []
        self.initUI()
        
        # Setup system tray icon
        self.setup_tray_icon()
        
        # Setup notification center
        self.notification_center = NotificationCenter(self)
        
        # Budget alert timer (check every 5 minutes)
        self.alert_timer = QTimer()
        self.alert_timer.timeout.connect(self.check_budget_alerts)
        self.alert_timer.start(300000)  # 5 minutes
        
        # Check alerts on startup
        QTimer.singleShot(2000, self.check_budget_alerts)  # Check after 2 seconds
    
    def initUI(self):
        self.setWindowTitle("💰 Personal Finance Tracker")
        self.setGeometry(50, 50, 1400, 800)
        self.setStyleSheet(f"background-color: {LIGHT_BG};")
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        sidebar = QFrame()
        sidebar.setStyleSheet(f"background-color: {PRIMARY_COLOR}; border: none;")
        sidebar.setMaximumWidth(280)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        sidebar_header = QLabel("💰 Finance\nTracker")
        sidebar_header.setFont(QFont("Arial", 16, QFont.Bold))
        sidebar_header.setAlignment(Qt.AlignCenter)
        sidebar_header.setStyleSheet(f"color: {WHITE}; padding: 25px 10px;")
        sidebar_layout.addWidget(sidebar_header)
        
        # Notification button
        self.notif_btn = QPushButton("🔔 Notifications")
        self.notif_btn.setFont(QFont("Arial", 10, QFont.Bold))
        self.notif_btn.setFixedHeight(40)
        self.notif_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {WARNING_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
                padding: 8px;
                margin: 5px 10px;
            }}
            QPushButton:hover {{ background-color: #E67E22; }}
        """)
        self.notif_btn.clicked.connect(self.show_notification_center)
        sidebar_layout.addWidget(self.notif_btn)
        
        sidebar_layout.addSpacing(10)
        
        self.dashboard_btn = self.create_sidebar_button("📊 Dashboard", 0)
        self.income_btn = self.create_sidebar_button("💵 Income", 1)
        self.expenses_btn = self.create_sidebar_button("💸 Expenses", 2)
        self.recurring_btn = self.create_sidebar_button("🔄 Recurring", 3)
        self.budgets_btn = self.create_sidebar_button("📈 Budgets", 4)
        self.categories_btn = self.create_sidebar_button("🏷️ Categories", 5)
        self.charts_btn = self.create_sidebar_button("📊 Charts", 6)
        self.reports_btn = self.create_sidebar_button("📋 Reports", 7)
        
        sidebar_layout.addWidget(self.dashboard_btn)
        sidebar_layout.addWidget(self.income_btn)
        sidebar_layout.addWidget(self.expenses_btn)
        sidebar_layout.addWidget(self.recurring_btn)
        sidebar_layout.addWidget(self.budgets_btn)
        sidebar_layout.addWidget(self.categories_btn)
        sidebar_layout.addWidget(self.charts_btn)
        sidebar_layout.addWidget(self.reports_btn)
        
        sidebar_layout.addStretch()
        
        separator = QFrame()
        separator.setStyleSheet(f"background-color: rgba(255, 255, 255, 0.1); height: 2px;")
        separator.setFixedHeight(2)
        sidebar_layout.addWidget(separator)
        
        logout_container = QWidget()
        logout_container.setStyleSheet(f"background-color: {PRIMARY_COLOR};")
        logout_layout = QVBoxLayout()
        logout_layout.setContentsMargins(10, 10, 10, 10)
        
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setFont(QFont("Arial", 11, QFont.Bold))
        logout_btn.setMinimumHeight(50)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER_COLOR};
                color: {WHITE};
                border: none;
                padding: 10px;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #C0392B; }}
        """)
        logout_btn.clicked.connect(self.logout)
        logout_layout.addWidget(logout_btn)
        logout_container.setLayout(logout_layout)
        sidebar_layout.addWidget(logout_container)
        
        sidebar.setLayout(sidebar_layout)
        main_layout.addWidget(sidebar)
        
        self.stacked_widget = QStackedWidget()
        
        self.dashboard_page = self.create_dashboard_page()
        self.income_page = self.create_income_page()
        self.expenses_page = self.create_expenses_page()
        self.recurring_page = self.create_recurring_page()
        self.budgets_page = self.create_budgets_page()
        self.categories_page = self.create_categories_page()
        self.charts_page = self.create_charts_page()
        self.reports_page = self.create_reports_page()
        
        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.income_page)
        self.stacked_widget.addWidget(self.expenses_page)
        self.stacked_widget.addWidget(self.recurring_page)
        self.stacked_widget.addWidget(self.budgets_page)
        self.stacked_widget.addWidget(self.categories_page)
        self.stacked_widget.addWidget(self.charts_page)
        self.stacked_widget.addWidget(self.reports_page)
        
        main_layout.addWidget(self.stacked_widget, 1)
        main_widget.setLayout(main_layout)
    
    def setup_tray_icon(self):
        """Setup system tray icon for notifications"""
        try:
            self.tray_icon = QSystemTrayIcon(self)
            
            # Create a simple icon (you can replace with actual icon file)
            pixmap = QPixmap(32, 32)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            painter.setBrush(QColor(SECONDARY_COLOR))
            painter.drawEllipse(4, 4, 24, 24)
            painter.end()
            
            icon = QIcon(pixmap)
            self.tray_icon.setIcon(icon)
            self.tray_icon.setToolTip("Personal Finance Tracker")
            
            # Tray menu
            tray_menu = QMenu()
            show_action = QAction("Show App", self)
            show_action.triggered.connect(self.show)
            tray_menu.addAction(show_action)
            
            quit_action = QAction("Quit", self)
            quit_action.triggered.connect(self.close)
            tray_menu.addAction(quit_action)
            
            self.tray_icon.setContextMenu(tray_menu)
            self.tray_icon.show()
            
            # Connect double-click
            self.tray_icon.activated.connect(self.on_tray_icon_activated)
        except Exception as e:
            print(f"Tray icon error: {e}")
    
    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.show()
            self.activateWindow()
    
    def show_notification_center(self):
        """Show notification center"""
        # Position notification center next to button
        btn_pos = self.notif_btn.mapToGlobal(QPoint(0, 0))
        self.notification_center.move(btn_pos.x() + 300, btn_pos.y())
        self.notification_center.show()
    
    def show_popup_notification(self, title, message, notif_type="info"):
        """Show popup notification"""
        # Create popup
        notification = NotificationWidget(self, title, message, notif_type)
        
        # Position at top-right of main window
        parent_rect = self.geometry()
        notif_x = parent_rect.x() + parent_rect.width() - notification.width() - 20
        notif_y = parent_rect.y() + 80 + (len(self.notifications_list) * 110)
        
        notification.move(notif_x, notif_y)
        notification.show()
        
        self.notifications_list.append(notification)
        
        # Add to notification center
        self.notification_center.add_notification(title, message, notif_type)
        
        # Update notification button badge
        count = len(self.notifications_list)
        if count > 0:
            self.notif_btn.setText(f"🔔 Notifications ({count})")
        
        # Remove from list when closed
        notification.destroyed.connect(lambda: self.remove_notification(notification))
        
        # System tray notification
        if hasattr(self, 'tray_icon'):
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 3000)
    
    def remove_notification(self, notification):
        """Remove notification from list"""
        if notification in self.notifications_list:
            self.notifications_list.remove(notification)
        
        count = len(self.notifications_list)
        if count > 0:
            self.notif_btn.setText(f"🔔 Notifications ({count})")
        else:
            self.notif_btn.setText("🔔 Notifications")
    
    def create_sidebar_button(self, text, page_index):
        btn = QPushButton(text)
        btn.setFont(QFont("Arial", 11, QFont.Bold))
        btn.setFixedHeight(50)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {WHITE};
                border: none;
                padding: 12px 20px;
                text-align: left;
                border-left: 4px solid transparent;
            }}
            QPushButton:hover {{
                background-color: {SECONDARY_COLOR};
                border-left: 4px solid {WARNING_COLOR};
            }}
        """)
        btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(page_index))
        return btn
    
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        welcome = QLabel(f"👋 Welcome back, {self.current_user.username}!")
        welcome.setFont(QFont("Arial", 28, QFont.Bold))
        welcome.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(welcome)
        
        date_label = QLabel(datetime.now().strftime("%A, %B %d, %Y"))
        date_label.setFont(QFont("Arial", 12))
        date_label.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(date_label)
        
        layout.addSpacing(15)
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        total_income = self.get_total_income()
        total_expenses = Expense.get_total(self.db, self.current_user.id)
        net_savings = total_income - total_expenses
        
        self.create_stat_card(stats_layout, "💵 Total Income", f"${total_income:.2f}", SUCCESS_COLOR)
        self.create_stat_card(stats_layout, "💸 Total Expenses", f"${total_expenses:.2f}", DANGER_COLOR)
        self.create_stat_card(stats_layout, "💰 Net Savings", f"${net_savings:.2f}", ACCENT_COLOR)
        
        layout.addLayout(stats_layout)
        
        month_layout = QHBoxLayout()
        month_layout.setSpacing(20)
        
        month = datetime.now().strftime('%Y-%m')
        month_income = self.get_month_income(month)
        month_expenses = self.get_month_expenses(month)
        month_savings = month_income - month_expenses
        
        self.create_stat_card(month_layout, "📊 This Month Income", f"${month_income:.2f}", SUCCESS_COLOR)
        self.create_stat_card(month_layout, "📊 This Month Expenses", f"${month_expenses:.2f}", DANGER_COLOR)
        self.create_stat_card(month_layout, "📊 This Month Savings", f"${month_savings:.2f}", SECONDARY_COLOR)
        
        layout.addLayout(month_layout)
        
        layout.addStretch()
        page.setLayout(layout)
        return page
    
    def create_stat_card(self, layout, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE};
                border-radius: 10px;
                border-left: 5px solid {color};
            }}
        """)
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 10))
        title_label.setStyleSheet("color: #7F8C8D;")
        card_layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 20, QFont.Bold))
        value_label.setStyleSheet(f"color: {color};")
        card_layout.addWidget(value_label)
        
        card.setLayout(card_layout)
        layout.addWidget(card)
    
    def create_income_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("💵 Income Management")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        self.income_table = QTableWidget()
        self.income_table.setColumnCount(4)
        self.income_table.setHorizontalHeaderLabels(["Date", "Source", "Amount", "Description"])
        self.income_table.horizontalHeader().setStretchLastSection(True)
        self.income_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {WHITE};
                alternate-background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 5px;
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_COLOR};
                color: {WHITE};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
        """)
        self.income_table.setAlternatingRowColors(True)
        layout.addWidget(self.income_table)
        
        self.load_incomes()
        
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Add Income")
        add_btn.setFont(QFont("Arial", 11, QFont.Bold))
        add_btn.setFixedHeight(45)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        add_btn.clicked.connect(self.add_income)
        btn_layout.addWidget(add_btn)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setFont(QFont("Arial", 11, QFont.Bold))
        delete_btn.setFixedHeight(45)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #C0392B; }}
        """)
        delete_btn.clicked.connect(self.delete_income)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    def add_income(self):
        dialog = IncomeDialog(self)
        if dialog.exec_():
            data = dialog.get_data()
            try:
                self.db.execute(
                    "INSERT INTO income (user_id, date, source, amount, description) VALUES (?, ?, ?, ?, ?)",
                    (self.current_user.id, data['date'], data['source'], data['amount'], data['description']),
                    commit=True
                )
                QMessageBox.information(self, "Success", "✅ Income added successfully!")
                self.load_incomes()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add income: {str(e)}")
    
    def delete_income(self):
        selected = self.income_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Select Item", "Please select an income to delete")
            return
        
        if QMessageBox.question(self, "Confirm", "Delete this income?") == QMessageBox.Yes:
            try:
                income_id = self.income_table.item(selected, 0).data(Qt.UserRole)
                self.db.execute("DELETE FROM income WHERE id=?", (income_id,), commit=True)
                QMessageBox.information(self, "Success", "✅ Income deleted!")
                self.load_incomes()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete: {str(e)}")
    
    def load_incomes(self):
        self.income_table.setRowCount(0)
        try:
            rows = self.db.fetchall(
                "SELECT id, date, source, amount, description FROM income WHERE user_id=? ORDER BY date DESC",
                (self.current_user.id,)
            )
            for row in rows:
                pos = self.income_table.rowCount()
                self.income_table.insertRow(pos)
                
                item = QTableWidgetItem(row['date'])
                item.setData(Qt.UserRole, row['id'])
                self.income_table.setItem(pos, 0, item)
                self.income_table.setItem(pos, 1, QTableWidgetItem(row['source']))
                self.income_table.setItem(pos, 2, QTableWidgetItem(f"${row['amount']:.2f}"))
                self.income_table.setItem(pos, 3, QTableWidgetItem(row['description'] or ''))
        except Exception as e:
            print(f"Error loading incomes: {e}")
    
    def get_total_income(self):
        try:
            row = self.db.fetchone("SELECT SUM(amount) as total FROM income WHERE user_id=?", (self.current_user.id,))
            return row['total'] if row and row['total'] else 0.0
        except:
            return 0.0
    
    def get_month_income(self, month):
        try:
            row = self.db.fetchone(
                "SELECT SUM(amount) as total FROM income WHERE user_id=? AND strftime('%Y-%m', date)=?",
                (self.current_user.id, month)
            )
            return row['total'] if row and row['total'] else 0.0
        except:
            return 0.0
    
    def get_month_expenses(self, month):
        try:
            row = self.db.fetchone(
                "SELECT SUM(amount) as total FROM expenses WHERE user_id=? AND strftime('%Y-%m', date)=?",
                (self.current_user.id, month)
            )
            return row['total'] if row and row['total'] else 0.0
        except:
            return 0.0
    
    def create_expenses_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("💸 Expense Management")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        self.expense_table = QTableWidget()
        self.expense_table.setColumnCount(4)
        self.expense_table.setHorizontalHeaderLabels(["Date", "Category", "Amount", "Description"])
        self.expense_table.horizontalHeader().setStretchLastSection(True)
        self.expense_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {WHITE};
                alternate-background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 5px;
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_COLOR};
                color: {WHITE};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
        """)
        self.expense_table.setAlternatingRowColors(True)
        layout.addWidget(self.expense_table)
        
        self.load_expenses()
        
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Add Expense")
        add_btn.setFont(QFont("Arial", 11, QFont.Bold))
        add_btn.setFixedHeight(45)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        add_btn.clicked.connect(self.add_expense)
        btn_layout.addWidget(add_btn)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setFont(QFont("Arial", 11, QFont.Bold))
        delete_btn.setFixedHeight(45)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #C0392B; }}
        """)
        delete_btn.clicked.connect(self.delete_expense)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    def add_expense(self):
        dialog = ExpenseDialog(self, self.categories)
        if dialog.exec_():
            data = dialog.get_data()
            try:
                Expense.add(self.db, self.current_user.id, data['date'], data['category'], data['amount'], data['description'])
                QMessageBox.information(self, "Success", "✅ Expense added successfully!")
                self.load_expenses()
                self.check_budget_alerts()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add expense: {str(e)}")
    
    def delete_expense(self):
        selected = self.expense_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Select Item", "Please select an expense to delete")
            return
        
        if QMessageBox.question(self, "Confirm", "Delete this expense?") == QMessageBox.Yes:
            try:
                expense_id = self.expense_table.item(selected, 0).data(Qt.UserRole)
                Expense.delete(self.db, expense_id)
                QMessageBox.information(self, "Success", "✅ Expense deleted!")
                self.load_expenses()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete: {str(e)}")
    
    def load_expenses(self):
        self.expense_table.setRowCount(0)
        try:
            expenses = Expense.get_all(self.db, self.current_user.id)
            for exp in expenses:
                pos = self.expense_table.rowCount()
                self.expense_table.insertRow(pos)
                
                item = QTableWidgetItem(exp.date)
                item.setData(Qt.UserRole, exp.id)
                self.expense_table.setItem(pos, 0, item)
                self.expense_table.setItem(pos, 1, QTableWidgetItem(str(exp.category) if exp.category else "Uncategorized"))
                self.expense_table.setItem(pos, 2, QTableWidgetItem(f"${exp.amount:.2f}"))
                self.expense_table.setItem(pos, 3, QTableWidgetItem(exp.description or ''))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load expenses: {str(e)}")
    
    def create_recurring_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("🔄 Recurring Expenses")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        info = QLabel("Set up automatic recurring expenses like rent, subscriptions, utilities")
        info.setFont(QFont("Arial", 11))
        info.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(info)
        
        self.recurring_table = QTableWidget()
        self.recurring_table.setColumnCount(5)
        self.recurring_table.setHorizontalHeaderLabels(["Name", "Category", "Amount", "Frequency", "Next Date"])
        self.recurring_table.horizontalHeader().setStretchLastSection(True)
        self.recurring_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {WHITE};
                alternate-background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 5px;
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_COLOR};
                color: {WHITE};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
        """)
        self.recurring_table.setAlternatingRowColors(True)
        layout.addWidget(self.recurring_table)
        
        self.load_recurring()
        
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Add Recurring Expense")
        add_btn.setFont(QFont("Arial", 11, QFont.Bold))
        add_btn.setFixedHeight(45)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        add_btn.clicked.connect(self.add_recurring)
        btn_layout.addWidget(add_btn)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setFont(QFont("Arial", 11, QFont.Bold))
        delete_btn.setFixedHeight(45)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DANGER_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #C0392B; }}
        """)
        delete_btn.clicked.connect(self.delete_recurring)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    def add_recurring(self):
        dialog = RecurringDialog(self, self.categories)
        if dialog.exec_():
            data = dialog.get_data()
            try:
                self.db.execute(
                    """INSERT INTO recurring_expenses 
                       (user_id, name, category, amount, frequency, next_date, description) 
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (self.current_user.id, data['name'], data['category'], data['amount'], 
                     data['frequency'], data['next_date'], data['description']),
                    commit=True
                )
                QMessageBox.information(self, "Success", "✅ Recurring expense added!")
                self.load_recurring()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add: {str(e)}")
    
    def delete_recurring(self):
        selected = self.recurring_table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Select Item", "Please select a recurring expense")
            return
        
        if QMessageBox.question(self, "Confirm", "Delete this recurring expense?") == QMessageBox.Yes:
            try:
                recurring_id = self.recurring_table.item(selected, 0).data(Qt.UserRole)
                self.db.execute("DELETE FROM recurring_expenses WHERE id=?", (recurring_id,), commit=True)
                QMessageBox.information(self, "Success", "✅ Deleted!")
                self.load_recurring()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed: {str(e)}")
    
    def load_recurring(self):
        self.recurring_table.setRowCount(0)
        try:
            rows = self.db.fetchall(
                """SELECT id, name, category, amount, frequency, next_date 
                   FROM recurring_expenses WHERE user_id=? ORDER BY next_date""",
                (self.current_user.id,)
            )
            for row in rows:
                pos = self.recurring_table.rowCount()
                self.recurring_table.insertRow(pos)
                
                item = QTableWidgetItem(row['name'])
                item.setData(Qt.UserRole, row['id'])
                self.recurring_table.setItem(pos, 0, item)
                self.recurring_table.setItem(pos, 1, QTableWidgetItem(row['category']))
                self.recurring_table.setItem(pos, 2, QTableWidgetItem(f"${row['amount']:.2f}"))
                self.recurring_table.setItem(pos, 3, QTableWidgetItem(row['frequency']))
                self.recurring_table.setItem(pos, 4, QTableWidgetItem(row['next_date']))
        except Exception as e:
            print(f"Error loading recurring: {e}")
    
    def create_categories_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("🏷️ Category Management")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        info = QLabel("Manage your expense categories")
        info.setFont(QFont("Arial", 11))
        info.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(info)
        
        cat_frame = QFrame()
        cat_frame.setStyleSheet(f"background-color: {WHITE}; border-radius: 5px; border: 1px solid #DDD;")
        cat_layout = QVBoxLayout()
        cat_layout.setSpacing(10)
        
        for category in self.categories:
            cat_label = QLabel(f"🏷️ {category}")
            cat_label.setFont(QFont("Arial", 12))
            cat_label.setStyleSheet("padding: 10px;")
            cat_layout.addWidget(cat_label)
        
        cat_frame.setLayout(cat_layout)
        layout.addWidget(cat_frame)
        
        form_layout = QHBoxLayout()
        
        self.new_category_input = QLineEdit()
        self.new_category_input.setPlaceholderText("Enter new category name")
        self.new_category_input.setFont(QFont("Arial", 12))
        self.new_category_input.setFixedHeight(40)
        self.new_category_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {WHITE};
                border: 2px solid #DDD;
                border-radius: 5px;
                padding: 8px;
            }}
        """)
        form_layout.addWidget(self.new_category_input)
        
        add_cat_btn = QPushButton("➕ Add Category")
        add_cat_btn.setFont(QFont("Arial", 11, QFont.Bold))
        add_cat_btn.setFixedHeight(40)
        add_cat_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
                padding: 0 20px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        add_cat_btn.clicked.connect(self.add_category)
        form_layout.addWidget(add_cat_btn)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        page.setLayout(layout)
        return page
    
    def add_category(self):
        new_cat = self.new_category_input.text().strip()
        if not new_cat:
            QMessageBox.warning(self, "Input Required", "Please enter a category name")
            return
        
        if new_cat in self.categories:
            QMessageBox.warning(self, "Duplicate", "Category already exists")
            return
        
        self.categories.append(new_cat)
        self.new_category_input.clear()
        QMessageBox.information(self, "Success", f"✅ Category '{new_cat}' added!")
        
        self.stacked_widget.removeWidget(self.categories_page)
        self.categories_page = self.create_categories_page()
        self.stacked_widget.insertWidget(5, self.categories_page)
    
    def create_budgets_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("📈 Budget Management")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        self.budget_table = QTableWidget()
        self.budget_table.setColumnCount(5)
        self.budget_table.setHorizontalHeaderLabels(["Month", "Limit", "Spent", "Remaining", "Status"])
        self.budget_table.horizontalHeader().setStretchLastSection(True)
        self.budget_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {WHITE};
                alternate-background-color: #F8F9FA;
                border: 1px solid #DDD;
                border-radius: 5px;
            }}
            QHeaderView::section {{
                background-color: {PRIMARY_COLOR};
                color: {WHITE};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
        """)
        self.budget_table.setAlternatingRowColors(True)
        layout.addWidget(self.budget_table)
        
        self.load_budgets()
        
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Set Budget")
        add_btn.setFont(QFont("Arial", 11, QFont.Bold))
        add_btn.setFixedHeight(45)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        add_btn.clicked.connect(self.add_budget)
        btn_layout.addWidget(add_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    def add_budget(self):
        dialog = BudgetDialog(self)
        if dialog.exec_():
            data = dialog.get_data()
            try:
                Budget.add(self.db, self.current_user.id, data['month'], data['limit'])
                QMessageBox.information(self, "Success", "✅ Budget set successfully!")
                self.load_budgets()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed: {str(e)}")
    
    def load_budgets(self):
        self.budget_table.setRowCount(0)
        try:
            budgets = Budget.get_all(self.db, self.current_user.id)
            for b in budgets:
                pos = self.budget_table.rowCount()
                self.budget_table.insertRow(pos)
                
                remaining = b.limit_amount - b.spent_amount
                percentage = (b.spent_amount / b.limit_amount * 100) if b.limit_amount > 0 else 0
                
                status = "✅ Good"
                if percentage >= 100:
                    status = "🔴 Over Budget"
                elif percentage >= 80:
                    status = "⚠️ Warning"
                
                self.budget_table.setItem(pos, 0, QTableWidgetItem(b.month))
                self.budget_table.setItem(pos, 1, QTableWidgetItem(f"${b.limit_amount:.2f}"))
                self.budget_table.setItem(pos, 2, QTableWidgetItem(f"${b.spent_amount:.2f}"))
                self.budget_table.setItem(pos, 3, QTableWidgetItem(f"${remaining:.2f}"))
                self.budget_table.setItem(pos, 4, QTableWidgetItem(status))
        except Exception as e:
            print(f"Error loading budgets: {e}")
    
    def check_budget_alerts(self):
        try:
            month = datetime.now().strftime('%Y-%m')
            budget = Budget.get(self.db, self.current_user.id, month)
            
            if budget:
                percentage = (budget.spent_amount / budget.limit_amount * 100) if budget.limit_amount > 0 else 0
                
                if percentage >= 100:
                    QMessageBox.warning(self, "🔴 Budget Alert", 
                                      f"You have exceeded your monthly budget!\n\n"
                                      f"Budget: ${budget.limit_amount:.2f}\n"
                                      f"Spent: ${budget.spent_amount:.2f}\n"
                                      f"Over by: ${budget.spent_amount - budget.limit_amount:.2f}")
                elif percentage >= 80:
                    QMessageBox.warning(self, "⚠️ Budget Warning", 
                                      f"You've used {percentage:.1f}% of your monthly budget!\n\n"
                                      f"Budget: ${budget.limit_amount:.2f}\n"
                                      f"Spent: ${budget.spent_amount:.2f}\n"
                                      f"Remaining: ${budget.limit_amount - budget.spent_amount:.2f}")
        except Exception as e:
            print(f"Budget alert error: {e}")
    
    def create_charts_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("📊 Visual Analytics")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        try:
            self.expense_chart = ChartCanvas(self, width=6, height=4)
            self.update_expense_pie_chart()
            layout.addWidget(self.expense_chart)
        except Exception as e:
            error_label = QLabel(f"Chart error: {str(e)}")
            layout.addWidget(error_label)
        
        try:
            self.trend_chart = ChartCanvas(self, width=6, height=4)
            self.update_monthly_trend_chart()
            layout.addWidget(self.trend_chart)
        except Exception as e:
            error_label = QLabel(f"Trend chart error: {str(e)}")
            layout.addWidget(error_label)
        
        refresh_btn = QPushButton("🔄 Refresh Charts")
        refresh_btn.setFont(QFont("Arial", 11, QFont.Bold))
        refresh_btn.setFixedHeight(45)
        refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SECONDARY_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #2980B9; }}
        """)
        refresh_btn.clicked.connect(self.refresh_charts)
        layout.addWidget(refresh_btn)
        
        layout.addStretch()
        page.setLayout(layout)
        return page
    
    def update_expense_pie_chart(self):
        try:
            rows = self.db.fetchall(
                """SELECT category, SUM(amount) as total FROM expenses 
                   WHERE user_id=? GROUP BY category""",
                (self.current_user.id,)
            )
            
            if not rows:
                self.expense_chart.axes.text(0.5, 0.5, 'No expense data', 
                                            ha='center', va='center')
                return
            
            categories = [r['category'] or 'Uncategorized' for r in rows]
            amounts = [r['total'] for r in rows]
            
            self.expense_chart.axes.clear()
            self.expense_chart.axes.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
            self.expense_chart.axes.set_title('Expenses by Category', fontsize=14, fontweight='bold')
            self.expense_chart.draw()
        except Exception as e:
            print(f"Pie chart error: {e}")
    
    def update_monthly_trend_chart(self):
        try:
            rows = self.db.fetchall(
                """SELECT strftime('%Y-%m', date) as month, SUM(amount) as total 
                   FROM expenses WHERE user_id=? GROUP BY month ORDER BY month""",
                (self.current_user.id,)
            )
            
            if not rows:
                self.trend_chart.axes.text(0.5, 0.5, 'No expense data', 
                                          ha='center', va='center')
                return
            
            months = [r['month'] for r in rows]
            amounts = [r['total'] for r in rows]
            
            self.trend_chart.axes.clear()
            self.trend_chart.axes.bar(months, amounts, color=SECONDARY_COLOR)
            self.trend_chart.axes.set_title('Monthly Spending Trend', fontsize=14, fontweight='bold')
            self.trend_chart.axes.set_xlabel('Month')
            self.trend_chart.axes.set_ylabel('Amount ($)')
            self.trend_chart.axes.tick_params(axis='x', rotation=45)
            self.trend_chart.figure.tight_layout()
            self.trend_chart.draw()
        except Exception as e:
            print(f"Trend chart error: {e}")
    
    def refresh_charts(self):
        try:
            self.update_expense_pie_chart()
            self.update_monthly_trend_chart()
            QMessageBox.information(self, "Success", "✅ Charts refreshed!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh: {str(e)}")
    
    def create_reports_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel("📋 Export Reports")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR};")
        layout.addWidget(title)
        
        info = QLabel("Export your financial data for analysis and record-keeping")
        info.setFont(QFont("Arial", 11))
        info.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(info)
        
        export_frame = QFrame()
        export_frame.setStyleSheet(f"background-color: {WHITE}; border-radius: 10px; border: 1px solid #DDD;")
        export_layout = QVBoxLayout()
        export_layout.setSpacing(15)
        export_layout.setContentsMargins(30, 30, 30, 30)
        
        csv_btn = QPushButton("📄 Export to CSV")
        csv_btn.setFont(QFont("Arial", 12, QFont.Bold))
        csv_btn.setFixedHeight(50)
        csv_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SUCCESS_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #229954; }}
        """)
        csv_btn.clicked.connect(self.export_to_csv)
        export_layout.addWidget(csv_btn)
        
        summary_btn = QPushButton("📊 Generate Summary Report")
        summary_btn.setFont(QFont("Arial", 12, QFont.Bold))
        summary_btn.setFixedHeight(50)
        summary_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {SECONDARY_COLOR};
                color: {WHITE};
                border: none;
                border-radius: 5px;
            }}
            QPushButton:hover {{ background-color: #2980B9; }}
        """)
        summary_btn.clicked.connect(self.generate_summary)
        export_layout.addWidget(summary_btn)
        
        export_frame.setLayout(export_layout)
        layout.addWidget(export_frame)
        
        layout.addStretch()
        page.setLayout(layout)
        return page
    
    def export_to_csv(self):
        try:
            filename, _ = QFileDialog.getSaveFileName(self, "Export to CSV", "", "CSV Files (*.csv)")
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    
                    writer.writerow(['EXPENSES'])
                    writer.writerow(['Date', 'Category', 'Amount', 'Description'])
                    expenses = Expense.get_all(self.db, self.current_user.id)
                    for exp in expenses:
                        writer.writerow([exp.date, exp.category, exp.amount, exp.description])
                    
                    writer.writerow([])
                    
                    writer.writerow(['INCOME'])
                    writer.writerow(['Date', 'Source', 'Amount', 'Description'])
                    rows = self.db.fetchall(
                        "SELECT date, source, amount, description FROM income WHERE user_id=? ORDER BY date DESC",
                        (self.current_user.id,)
                    )
                    for row in rows:
                        writer.writerow([row['date'], row['source'], row['amount'], row['description']])
                
                QMessageBox.information(self, "Success", f"✅ Data exported to {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")
    
    def generate_summary(self):
        try:
            total_income = self.get_total_income()
            total_expenses = Expense.get_total(self.db, self.current_user.id)
            net_savings = total_income - total_expenses
            
            month = datetime.now().strftime('%Y-%m')
            month_income = self.get_month_income(month)
            month_expenses = self.get_month_expenses(month)
            
            summary = f"""
📊 FINANCIAL SUMMARY REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
User: {self.current_user.username}

{'='*50}
OVERALL SUMMARY
{'='*50}
💵 Total Income: ${total_income:.2f}
💸 Total Expenses: ${total_expenses:.2f}
💰 Net Savings: ${net_savings:.2f}

{'='*50}
THIS MONTH ({month})
{'='*50}
💵 Income: ${month_income:.2f}
💸 Expenses: ${month_expenses:.2f}
💰 Savings: ${month_income - month_expenses:.2f}

{'='*50}
EXPENSE BREAKDOWN BY CATEGORY
{'='*50}
"""
            
            rows = self.db.fetchall(
                """SELECT category, SUM(amount) as total FROM expenses 
                   WHERE user_id=? GROUP BY category ORDER BY total DESC""",
                (self.current_user.id,)
            )
            
            for row in rows:
                cat = row['category'] or 'Uncategorized'
                summary += f"{cat}: ${row['total']:.2f}\n"
            
            dialog = QDialog(self)
            dialog.setWindowTitle("📊 Summary Report")
            dialog.setGeometry(200, 100, 600, 600)
            
            layout = QVBoxLayout()
            
            text = QTextEdit()
            text.setReadOnly(True)
            text.setPlainText(summary)
            text.setFont(QFont("Courier", 10))
            layout.addWidget(text)
            
            save_btn = QPushButton("💾 Save Report")
            save_btn.clicked.connect(lambda: self.save_summary_report(summary))
            layout.addWidget(save_btn)
            
            dialog.setLayout(layout)
            dialog.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate summary: {str(e)}")
    
    def save_summary_report(self, summary):
        try:
            filename, _ = QFileDialog.getSaveFileName(self, "Save Report", "", "Text Files (*.txt)")
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(summary)
                QMessageBox.information(self, "Success", f"✅ Report saved to {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Save failed: {str(e)}")
    
    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure?", 
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()
            self.login_window = LoginWindow()
            self.login_window.show()


class IncomeDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add Income")
        self.setModal(True)
        self.setFixedSize(400, 300)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        
        self.source_input = QLineEdit()
        self.source_input.setPlaceholderText("e.g., Salary, Freelance, Investment")
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 1000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("$")
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Description (optional)")
        
        layout.addWidget(QLabel("Date:"))
        layout.addWidget(self.date_input)
        layout.addWidget(QLabel("Source:"))
        layout.addWidget(self.source_input)
        layout.addWidget(QLabel("Amount:"))
        layout.addWidget(self.amount_input)
        layout.addWidget(QLabel("Description:"))
        layout.addWidget(self.desc_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'date': self.date_input.date().toString('yyyy-MM-dd'),
            'source': self.source_input.text(),
            'amount': self.amount_input.value(),
            'description': self.desc_input.text()
        }


class ExpenseDialog(QDialog):
    def __init__(self, parent, categories):
        super().__init__(parent)
        self.categories = categories
        self.setWindowTitle("Add Expense")
        self.setModal(True)
        self.setFixedSize(400, 350)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        
        self.category_input = QComboBox()
        self.category_input.addItems(self.categories)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 1000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("$")
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Description (optional)")
        
        layout.addWidget(QLabel("Date:"))
        layout.addWidget(self.date_input)
        layout.addWidget(QLabel("Category:"))
        layout.addWidget(self.category_input)
        layout.addWidget(QLabel("Amount:"))
        layout.addWidget(self.amount_input)
        layout.addWidget(QLabel("Description:"))
        layout.addWidget(self.desc_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'date': self.date_input.date().toString('yyyy-MM-dd'),
            'category': self.category_input.currentText(),
            'amount': self.amount_input.value(),
            'description': self.desc_input.text()
        }


class RecurringDialog(QDialog):
    def __init__(self, parent, categories):
        super().__init__(parent)
        self.categories = categories
        self.setWindowTitle("Add Recurring Expense")
        self.setModal(True)
        self.setFixedSize(400, 400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., Netflix, Rent, Electricity")
        
        self.category_input = QComboBox()
        self.category_input.addItems(self.categories)
        
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 1000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("$")
        
        self.frequency_input = QComboBox()
        self.frequency_input.addItems(["Monthly", "Weekly", "Yearly"])
        
        self.next_date_input = QDateEdit()
        self.next_date_input.setDate(QDate.currentDate())
        self.next_date_input.setCalendarPopup(True)
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Description (optional)")
        
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("Category:"))
        layout.addWidget(self.category_input)
        layout.addWidget(QLabel("Amount:"))
        layout.addWidget(self.amount_input)
        layout.addWidget(QLabel("Frequency:"))
        layout.addWidget(self.frequency_input)
        layout.addWidget(QLabel("Next Date:"))
        layout.addWidget(self.next_date_input)
        layout.addWidget(QLabel("Description:"))
        layout.addWidget(self.desc_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'name': self.name_input.text(),
            'category': self.category_input.currentText(),
            'amount': self.amount_input.value(),
            'frequency': self.frequency_input.currentText(),
            'next_date': self.next_date_input.date().toString('yyyy-MM-dd'),
            'description': self.desc_input.text()
        }


class BudgetDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Set Budget")
        self.setModal(True)
        self.setFixedSize(400, 200)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.month_input = QLineEdit()
        self.month_input.setText(datetime.now().strftime('%Y-%m'))
        self.month_input.setPlaceholderText("YYYY-MM")
        
        self.limit_input = QDoubleSpinBox()
        self.limit_input.setRange(0, 1000000)
        self.limit_input.setDecimals(2)
        self.limit_input.setPrefix("$")
        
        layout.addWidget(QLabel("Month (YYYY-MM):"))
        layout.addWidget(self.month_input)
        layout.addWidget(QLabel("Budget Limit:"))
        layout.addWidget(self.limit_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'month': self.month_input.text(),
            'limit': self.limit_input.value()
        }


def main():
    # Create income and recurring_expenses tables if they don't exist
    db = DatabaseManager()
    
    # Create income table
    db.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            source TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """, commit=True)
    
    # Create recurring_expenses table
    db.execute("""
        CREATE TABLE IF NOT EXISTS recurring_expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            frequency TEXT NOT NULL,
            next_date TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """, commit=True)
    
    db.close()
    
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()