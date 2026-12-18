from PyQt5.QtWidgets import (QWidget, QLabel,
                             QLineEdit, QPushButton, QVBoxLayout,
                             QHBoxLayout, QSizePolicy,
                             QFrame,
                             QComboBox, QTableWidget, QTableWidgetItem,
                             QTextEdit, QHeaderView, QAbstractItemView)
from PyQt5.QtCore import Qt
from datetime import datetime
from inventorymanager import TransactionError


class InvalidInputError(ValueError):
    """Raised when a form field contains invalid characters or is empty."""

class BorrowPage(QWidget):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        header_row = QHBoxLayout()
        self.borrow_return = QLabel("Equipment Borrow & Return Panel")
        self.borrow_return.setObjectName("borrow_return")
        self.notification_label = QLabel("")
        self.notification_label.setObjectName("notification_label")
        self.notification_label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        self.notification_label.setVisible(False)
        header_row.addWidget(self.borrow_return)
        header_row.addStretch()
        header_row.addWidget(self.notification_label, 0, Qt.AlignTop)
        layout.addLayout(header_row)

        middle_row = QHBoxLayout()
        middle_row.setSpacing(16)
        middle_row.addWidget(self.build_quick_borrow_card())
        middle_row.addWidget(self.build_inventory_card(), 1)
        layout.addLayout(middle_row, 1)

        self._last_valid_id = ""
        self._last_valid_name = ""

        self.student_id_input.textEdited.connect(self.on_id_edited)
        self.student_name_input.textEdited.connect(self.on_name_edited)
        self.btn_borrow_equipment.clicked.connect(lambda: self.handle_transaction("BORROW"))
        self.btn_return_equipment.clicked.connect(lambda: self.handle_transaction("RETURN"))

        layout.addWidget(self.build_event_log_card())

        manager.changed.connect(self.refresh_table)
        manager.event_logged.connect(self.log_event)
        self.refresh_table()

    def build_quick_borrow_card(self):
        card = QFrame()
        card.setObjectName("card")
        card.setFixedWidth(380)

        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 20)
        v.setSpacing(6)

        title = QLabel("Borrow / Return Equipment")
        title.setObjectName("card_title")
        v.addWidget(title)

        student_row = QHBoxLayout()
        student_row.setSpacing(10)

        id_col = QVBoxLayout()
        id_input_row = QHBoxLayout()
        id_input_row.setSpacing(10)
        self.student_id_input = QLineEdit()
        self.student_id_input.setObjectName("student_id_input")
        self.student_id_input.setPlaceholderText("STUDENT ID")

        id_input_row.addWidget(self.student_id_input)
        id_col.addLayout(id_input_row)

        self.student_name_input = QLineEdit()
        self.student_name_input.setObjectName("student_name_input")
        self.student_name_input.setPlaceholderText("STUDENT NAME")
        id_col.addWidget(self.student_name_input)
        id_col.addStretch()
        student_row.addLayout(id_col, 1)
        v.addLayout(student_row)

        v.addSpacing(8)
        v.addWidget(self._field_label("Duration"))
        self.duration_combo = QComboBox()
        self.duration_combo.setObjectName("form_input")
        self.duration_combo.addItems(["1 Hour", "3 Hours", "1 Day", "3 Days", "5 Days", "1 Week", "More than 1 Week"])
        v.addWidget(self.duration_combo)

        v.addSpacing(10)
        self.btn_borrow_equipment = QPushButton("BORROW EQUIPMENT")
        self.btn_borrow_equipment.setObjectName("btn_borrow_equipment")
        self.btn_return_equipment = QPushButton("RETURN EQUIPMENT")
        self.btn_return_equipment.setObjectName("btn_return_equipment")
        for b in (self.btn_borrow_equipment, self.btn_return_equipment):
            b.setMinimumHeight(40)
            b.setCursor(Qt.PointingHandCursor)
            v.addWidget(b)
        v.addStretch()

        return card

    def build_inventory_card(self):
        card = QFrame()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 20)

        title = QLabel("Equipment Inventory")
        title.setObjectName("card_title")
        v.addWidget(title)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("form_input")
        self.search_input.setPlaceholderText("Search for Equipment")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.filter_table)
        v.addWidget(self.search_input)

        self.inventory_table = QTableWidget(0, 5)
        self.inventory_table.setObjectName("inventory_table")
        self.inventory_table.setHorizontalHeaderLabels(
            ["ID", "Name", "Category", "Availability", "Borrowed By"])
        self.inventory_table.verticalHeader().setVisible(False)
        self.inventory_table.verticalHeader().setDefaultSectionSize(58)
        self.inventory_table.setShowGrid(False)
        self.inventory_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.inventory_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.inventory_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.inventory_table.setFocusPolicy(Qt.NoFocus)

        header = self.inventory_table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)

        v.addWidget(self.inventory_table)
        return card

    def refresh_table(self):
        """Rebuild the table from the shared manager (keeps the current selection)."""
        selected_id = None
        rows = self.inventory_table.selectionModel().selectedRows()
        if rows:
            selected_id = self.inventory_table.item(rows[0].row(), 0).text()

        self.inventory_table.setRowCount(0)
        for eq in self.manager.equipment_list:
            row = self.inventory_table.rowCount()
            self.inventory_table.insertRow(row)

            id_item = QTableWidgetItem(eq.equipment_id)
            id_item.setData(Qt.UserRole, eq)
            self.inventory_table.setItem(row, 0, id_item)
            self.inventory_table.setItem(row, 1, QTableWidgetItem(eq.name))
            self.inventory_table.setItem(row, 2, QTableWidgetItem(eq.category))
            self.inventory_table.setCellWidget(
                row, 3, self._status_cell(eq.status, f"{eq.available} / {eq.quantity} available"))

            borrowers = ", ".join(self.manager.borrowers_of(eq)) or "-"
            who = QTableWidgetItem(borrowers)
            who.setToolTip(borrowers)
            self.inventory_table.setItem(row, 4, who)

            if eq.equipment_id == selected_id:
                self.inventory_table.selectRow(row)
        self.filter_table()

    def filter_table(self, *_):
        text = self.search_input.text().strip().lower()
        for row in range(self.inventory_table.rowCount()):
            eq = self.inventory_table.item(row, 0).data(Qt.UserRole)
            visible = (not text
                       or text in eq.name.lower()
                       or text in eq.equipment_id.lower()
                       or text in eq.category.lower())
            self.inventory_table.setRowHidden(row, not visible)

    def selected_equipment(self):
        rows = self.inventory_table.selectionModel().selectedRows()
        if not rows:
            raise InvalidInputError("Select an equipment from the table first.")
        return self.inventory_table.item(rows[0].row(), 0).data(Qt.UserRole)

    def build_event_log_card(self):
        card = QFrame()
        card.setObjectName("card")
        card.setFixedHeight(190)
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

    def _field_label(self, text):
        lbl = QLabel(text)
        lbl.setObjectName("field_label")
        return lbl

    def _status_cell(self, status, borrower=""):
        cell = QWidget()
        lay = QVBoxLayout(cell)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(2)
        lay.setAlignment(Qt.AlignVCenter)

        badge = QLabel(status)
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

    def check_student_id(self, text):
        if text and not text.isdigit():
            raise InvalidInputError("Student ID accepts numbers only.")

    def check_student_name(self, text):
        allowed = set(" .'-")
        if any(ch.isdigit() or not (ch.isalpha() or ch in allowed) for ch in text):
            raise InvalidInputError("Student Name accepts letters only (no numbers).")

    def _guard(self, field, text, checker, last_valid_attr):
        try:
            checker(text)
            setattr(self, last_valid_attr, text)
            self.set_notification()
        except InvalidInputError as err:
            last_valid = getattr(self, last_valid_attr)
            cursor = field.cursorPosition() - (len(text) - len(last_valid))
            field.setText(last_valid)
            field.setCursorPosition(max(cursor, 0))
            self.set_notification(str(err))

    def on_id_edited(self, text):
        self._guard(self.student_id_input, text, self.check_student_id, "_last_valid_id")

    def on_name_edited(self, text):
        self._guard(self.student_name_input, text, self.check_student_name, "_last_valid_name")

    def validate_form(self):
        student_id = self.student_id_input.text().strip()
        name = self.student_name_input.text().strip()
        if not student_id or not name:
            raise InvalidInputError("Please fill in both Student ID and Name.")
        self.check_student_id(student_id)
        self.check_student_name(name)
        return student_id, name

    def handle_transaction(self, action):
        try:
            student_id, name = self.validate_form()
            equipment = self.selected_equipment()
            if action == "BORROW":
                self.manager.borrow(student_id, name, equipment,
                                    self.duration_combo.currentText())
            else:
                self.manager.return_item(student_id, name, equipment)
        except (InvalidInputError, TransactionError) as err:
            self.set_notification(str(err))
            self.log_event(f"REJECTED: {err}")
            return
        self.set_notification()
        self.clear_form()

    def clear_form(self):
        self.student_id_input.clear()
        self.student_name_input.clear()
        self._last_valid_id = ""
        self._last_valid_name = ""

    def set_notification(self, message=""):
        self.notification_label.setText(message)
        self.notification_label.setVisible(bool(message))