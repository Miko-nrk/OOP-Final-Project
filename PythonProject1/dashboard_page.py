from datetime import datetime

from PyQt5.QtWidgets import (QApplication, QWidget, QLabel,
                             QLineEdit, QPushButton, QVBoxLayout,
                             QMainWindow, QHBoxLayout, QSizePolicy,
                             QFrame, QStackedWidget, QButtonGroup,
                             QComboBox, QTableWidget, QTableWidgetItem,
                             QTextEdit, QHeaderView, QAbstractItemView, QProgressBar)
from PyQt5.QtCore import Qt

class DashboardPage(QWidget):
    def __init__(self, manager):
        super().__init__()

        self.manager = manager

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(14)

        header_row = QHBoxLayout()
        self.title_label = QLabel("Engineering Equipment Borrowing System")
        self.title_label.setObjectName("title_label")
        self.server_status = QLabel()
        self.set_server_online(False)
        self.server_status.setObjectName("server_status")
        self.server_status.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        header_row.addWidget(self.title_label)
        header_row.addStretch()
        header_row.addWidget(self.server_status, 0, Qt.AlignTop)
        main_layout.addLayout(header_row)

        self.total_equipment_number = QLabel("0")
        self.available_equipment_number = QLabel("0")
        self.borrowed_equipment_number = QLabel("0")
        self.maintenance_equipment_number = QLabel("0")

        stats_row = QHBoxLayout()
        stats_row.setSpacing(14)

        stats_row.addWidget(self.build_stat_card("Total Equipment", self.total_equipment_number))
        stats_row.addWidget(self.build_stat_card("Available", self.available_equipment_number, "AVAILABLE"))
        stats_row.addWidget(self.build_stat_card("Borrowed", self.borrowed_equipment_number, "BORROWED"))
        stats_row.addWidget(self.build_stat_card("Maintenance", self.maintenance_equipment_number, "MAINTENANCE"))

        main_layout.addLayout(stats_row)

        middle_row = QHBoxLayout()
        middle_row.setSpacing(14)
        middle_row.addWidget(self.build_overview_card(), 3)
        middle_row.addWidget(self.build_category_card(), 1)
        main_layout.addLayout(middle_row, 1)

        main_layout.addWidget(self.build_event_log_card())

        manager.changed.connect(self.refresh)
        manager.event_logged.connect(self.log_event)
        self.refresh()

    def refresh(self):
        self.load_equipment(self.manager.equipment_list)

    def set_server_online(self, online):
        if online:
            text = "Server Status: <span style='color: #15803d;'>Connected (Node.js)</span>"
        else:
            text = "Server Status: <span style='color: #b91c1c;'>Offline (Node.js)</span>"
        self.server_status.setText(text)

    def build_stat_card(self, caption_text, number_label, status=None):
        card = QFrame()
        card.setObjectName("card")

        v = QVBoxLayout(card)
        v.setContentsMargins(18, 12, 18, 14)
        v.setSpacing(2)

        top = QHBoxLayout()
        top.setSpacing(8)

        caption = QLabel(caption_text)
        caption.setObjectName("stat_caption")
        top.addWidget(caption)
        top.addSpacing(4)

        if status:
            badge = QLabel(status)
            badge.setObjectName("stat_badge")
            badge.setProperty("status", status)
            badge.setAlignment(Qt.AlignCenter)
            badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
            top.addWidget(badge)

        top.addStretch()
        v.addLayout(top)

        number_label.setObjectName("stat_number")
        number_label.setAlignment(Qt.AlignCenter)
        v.addWidget(number_label)
        return card

    def build_overview_card(self):
        card = QFrame()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 20)

        title = QLabel("Equipment Status Overview")
        title.setObjectName("card_title")
        v.addWidget(title)

        self.overview_table = QTableWidget(0, 4)
        self.overview_table.setObjectName("inventory_table")
        self.overview_table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Status"])
        self.overview_table.verticalHeader().setVisible(False)
        self.overview_table.verticalHeader().setDefaultSectionSize(52)
        self.overview_table.setShowGrid(False)
        self.overview_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.overview_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.overview_table.setFocusPolicy(Qt.NoFocus)

        header = self.overview_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Fixed)
        header.setStretchLastSection(False)
        self.overview_table.setColumnWidth(3, 150)

        v.addWidget(self.overview_table)

        return card

    def build_category_card(self):
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumWidth(280)
        self.category_layout = QVBoxLayout(card)
        self.category_layout.setContentsMargins(20, 18, 20, 20)
        self.category_layout.setSpacing(8)

        title = QLabel("Equipment by Category")
        title.setObjectName("card_title")
        self.category_layout.addWidget(title)
        self.category_layout.addStretch()
        return card

    def build_event_log_card(self):
        card = QFrame()
        card.setObjectName("card")
        card.setFixedHeight(160)
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 14, 20, 16)

        title = QLabel("Real-Time Event Log")
        title.setObjectName("card_title")
        v.addWidget(title)

        self.event_log = QTextEdit()
        self.event_log.setObjectName("event_log")
        self.event_log.setReadOnly(True)
        v.addWidget(self.event_log)
        return card

    def _text_item(self, text):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        return item

    def load_equipment(self, equipment_list):
        self.overview_table.setRowCount(len(equipment_list))
        categories = {}

        for row, eq in enumerate(equipment_list):
            self.overview_table.setItem(row, 0, self._text_item(eq.equipment_id))
            self.overview_table.setItem(row, 1, self._text_item(eq.name))
            self.overview_table.setItem(row, 2, self._text_item(eq.category))
            self.overview_table.setCellWidget(row, 3, self._status_cell(eq.status))
            categories[eq.category] = categories.get(eq.category, 0) + eq.quantity

        self.total_equipment_number.setText(str(sum(e.quantity for e in equipment_list)))
        self.available_equipment_number.setText(str(sum(e.available for e in equipment_list)))
        self.borrowed_equipment_number.setText(str(sum(e.borrowed for e in equipment_list)))
        self.maintenance_equipment_number.setText(str(sum(e.maintenance for e in equipment_list)))

        while self.category_layout.count() > 1:
            item = self.category_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        total = max(sum(categories.values()), 1)
        for cat, n in categories.items():
            self.category_layout.addWidget(self._category_row(cat, n, total))
        self.category_layout.addStretch()

    def _category_row(self, name, count, total):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        top = QHBoxLayout()
        name_label = QLabel(name)
        name_label.setObjectName("category_name")
        count_label = QLabel(str(count))
        count_label.setObjectName("category_count")
        top.addWidget(name_label)
        top.addStretch()
        top.addWidget(count_label)
        lay.addLayout(top)

        bar = QProgressBar()
        bar.setObjectName("category_bar")
        bar.setRange(0, total)
        bar.setValue(count)
        bar.setTextVisible(False)
        bar.setFixedHeight(10)
        lay.addWidget(bar)
        return w

    def _status_cell(self, status, borrower=""):
        cell = QWidget()
        lay = QVBoxLayout(cell)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(2)
        lay.setAlignment(Qt.AlignVCenter)

        badge = QLabel(status)
        badge.setMinimumWidth(110)
        badge.setObjectName("badge")
        badge.setProperty("status", status)
        badge.setAlignment(Qt.AlignCenter)
        badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        lay.addWidget(badge)

        if borrower:
            who = QLabel(borrower)
            who.setObjectName("borrower_label")
            lay.addWidget(who)
        return cell

    def log_event(self, message):
        stamp = datetime.now().strftime("%I:%M:%S %p")
        self.event_log.append(f"[{stamp}] {message}")