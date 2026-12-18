import os
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel,
                             QLineEdit, QPushButton, QVBoxLayout,
                             QMainWindow, QHBoxLayout, QSizePolicy,
                             QFrame, QStackedWidget, QButtonGroup,
                             QComboBox, QTableWidget, QTableWidgetItem,
                             QTextEdit, QHeaderView, QAbstractItemView)
from borrow_page import BorrowPage
from dashboard_page import DashboardPage
from inventorymanager import InventoryManager
from inventory_page import InventoryPage
from sync_client import SyncClient


class SystemApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(1200, 750)

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_content_widget = QStackedWidget()
        main_content_widget.setObjectName("mainPanel")

        self.manager = InventoryManager()
        self.page_dashboard = DashboardPage(self.manager)
        self.page_borrow = BorrowPage(self.manager)
        self.page_inventory = InventoryPage(self.manager)

        sidebar_widget = QFrame()
        sidebar_widget.setObjectName("sidebarFrame")
        sidebar_widget.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setContentsMargins(16, 24, 16, 24)

        self.equipment_hub = QLabel("EQUIPMENT HUB")
        self.equipment_hub.setObjectName("equipment_hub")
        sidebar_layout.addWidget(self.equipment_hub)

        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_dashboard.setObjectName("btn_dashboard")

        self.btn_borrow = QPushButton("Borrow/Return")
        self.btn_borrow.setObjectName("btn_borrow")

        self.btn_inventory = QPushButton("Inventory")
        self.btn_inventory.setObjectName("btn_inventory")

        self.btn_livesync = QLabel("Live Sync Status")
        self.btn_livesyncStatus = QLabel("Not saved yet")
        self.btn_livesync.setObjectName("btn_livesync")
        self.btn_livesyncStatus.setObjectName("btn_livesyncStatus")

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_borrow)
        sidebar_layout.addWidget(self.btn_inventory)
        sidebar_layout.addWidget(self.btn_livesync)
        sidebar_layout.addWidget(self.btn_livesyncStatus)
        sidebar_layout.addStretch()

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        for btn in (self.btn_dashboard, self.btn_borrow, self.btn_inventory):
            btn.setCheckable(True)
            self.nav_group.addButton(btn)

        self.btn_dashboard.setChecked(True)

        main_content_widget.addWidget(self.page_dashboard)
        main_content_widget.addWidget(self.page_borrow)
        main_content_widget.addWidget(self.page_inventory)

        self.btn_dashboard.clicked.connect(lambda: main_content_widget.setCurrentIndex(0))
        self.btn_borrow.clicked.connect(lambda: main_content_widget.setCurrentIndex(1))
        self.btn_inventory.clicked.connect(lambda: main_content_widget.setCurrentIndex(2))

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(sidebar_widget)
        root_layout.addWidget(main_content_widget)

        self.sync = SyncClient()
        self.manager.attach_sync(self.sync)
        self.sync.status.connect(self.manager.sync_status)
        self.sync.online.connect(self.page_dashboard.set_server_online)

        self.manager.sync_status.connect(self.btn_livesyncStatus.setText)
        self.manager.load()
        self.sync.start()

        self.initUI()

    def initUI(self):
        self.setWindowTitle("Final Project in OOP")

        css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")
        with open(css_path, "r", encoding="utf-8") as f:
            self.setStyleSheet(f.read())