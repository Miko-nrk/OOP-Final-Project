from PyQt5.QtWidgets import (QWidget, QLabel,
                             QLineEdit, QPushButton, QVBoxLayout,
                             QHBoxLayout, QSizePolicy,
                             QFrame, QStackedWidget, QButtonGroup,
                             QComboBox, QDialog, QSpinBox, QTableWidget, QTableWidgetItem,
                             QTextEdit, QHeaderView, QAbstractItemView, QMessageBox, QMenu, QInputDialog)
from PyQt5.QtCore import Qt
from inventorymanager import TransactionError
from equipment import CATEGORIES

STATUS_FILTERS = ["Available", "Borrowed", "Maintenance"]
MOVES = (("AVAILABLE", "MAINTENANCE"), ("MAINTENANCE", "AVAILABLE"))

class InventoryPage(QWidget):

    def __init__(self, manager):
        super().__init__()

        self.manager = manager

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(14)

        header_row = QHBoxLayout()
        self.title_label = QLabel("Lists of Equipments")
        self.title_label.setObjectName("title_label")

        self.btn_add_equipment = QPushButton("+ ADD EQUIPMENT")
        self.btn_add_equipment.clicked.connect(self.open_add_dialog)
        self.btn_remove_equipment = QPushButton("- REMOVE SELECTED")
        self.btn_add_equipment.setObjectName("btn_add_equipment")
        self.btn_remove_equipment.clicked.connect(self.remove_selected)
        self.btn_remove_equipment.setObjectName("btn_remove_equipment")
        for b in (self.btn_add_equipment, self.btn_remove_equipment):
            b.setMinimumHeight(44)
            b.setCursor(Qt.PointingHandCursor)

        search_row = QHBoxLayout()
        search_row.setSpacing(12)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("form_input")
        self.search_input.setPlaceholderText("Search for Equipment")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.filter_table)

        self.category_combo = QComboBox()
        self.category_combo.setObjectName("form_input")
        self.category_combo.addItem("All Categories")
        self.category_combo.addItems(CATEGORIES)

        self.status_combo = QComboBox()
        self.status_combo.setObjectName("form_input")
        self.status_combo.addItem("All Status")
        self.status_combo.addItems(STATUS_FILTERS)

        for combo in (self.category_combo, self.status_combo):
            combo.setCursor(Qt.PointingHandCursor)
            combo.setMinimumWidth(170)

        self.category_combo.currentTextChanged.connect(self.filter_table)
        self.status_combo.currentTextChanged.connect(self.filter_table)

        header_row.addWidget(self.title_label)
        header_row.addStretch()
        header_row.addWidget(self.btn_add_equipment)
        header_row.addWidget(self.btn_remove_equipment)


        search_row.addWidget(self.search_input, 1)
        search_row.addWidget(self.category_combo)
        search_row.addWidget(self.status_combo)
        search_row.addStretch()

        main_layout.addLayout(header_row)
        main_layout.addLayout(search_row)
        main_layout.addWidget(self.build_inventory_card(), 1)

        manager.changed.connect(self.refresh_table)
        self.refresh_table()

    def filter_table(self, *_):
        text = self.search_input.text().strip().lower()
        category = self.category_combo.currentText()
        status = self.status_combo.currentText().upper()

        for row in range(self.inventory_table.rowCount()):
            eq = self.inventory_table.item(row, 1).data(Qt.UserRole)

            matches_text = (not text
                            or text in eq.name.lower()
                            or text in eq.equipment_id.lower()
                            or text in eq.category.lower())
            matches_category = category == "All Categories" or eq.category == category
            matches_status = status == "ALL STATUS" or eq.units(status) > 0

            self.inventory_table.setRowHidden(row, not (matches_text and matches_category and matches_status))

    def build_inventory_card(self):
        card = QFrame()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 20)

        title = QLabel("Equipment Inventory")
        title.setObjectName("card_title")
        v.addWidget(title)

        self.inventory_table = QTableWidget(0, 7)
        self.inventory_table.setObjectName("inventory_table")
        self.inventory_table.setHorizontalHeaderLabels(
            ["", "ID", "Name", "Category", "Quantity", "Status", ""])
        self.inventory_table.verticalHeader().setVisible(False)
        self.inventory_table.verticalHeader().setDefaultSectionSize(52)
        self.inventory_table.setShowGrid(False)
        self.inventory_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.inventory_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.inventory_table.setFocusPolicy(Qt.NoFocus)

        header = self.inventory_table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.Fixed)
        header.setSectionResizeMode(6, QHeaderView.Fixed)
        self.inventory_table.setColumnWidth(0, 44)
        self.inventory_table.setColumnWidth(5, 150)  # new
        self.inventory_table.setColumnWidth(6, 70)

        v.addWidget(self.inventory_table)
        return card

    def refresh_table(self):
        """Rebuild the table from the shared manager (keeps ticked checkboxes)."""
        checked = {self.inventory_table.item(r, 1).text()
                   for r in range(self.inventory_table.rowCount())
                   if self.inventory_table.item(r, 0).checkState() == Qt.Checked}
        self.inventory_table.setRowCount(0)
        for eq in self.manager.equipment_list:
            self.add_equipment_row(eq, eq.equipment_id in checked)
        self.filter_table()

    def add_equipment_row(self, eq, checked=False):
        row = self.inventory_table.rowCount()
        self.inventory_table.insertRow(row)

        check = QTableWidgetItem()
        check.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
        check.setCheckState(Qt.Checked if checked else Qt.Unchecked)
        self.inventory_table.setItem(row, 0, check)

        id_item = QTableWidgetItem(eq.equipment_id)
        id_item.setData(Qt.UserRole, eq)
        self.inventory_table.setItem(row, 1, id_item)

        self.inventory_table.setItem(row, 2, QTableWidgetItem(eq.name))
        self.inventory_table.setItem(row, 3, QTableWidgetItem(eq.category))
        self.inventory_table.setItem(row, 4, QTableWidgetItem(f"{eq.available} / {eq.quantity}"))
        self.inventory_table.setCellWidget(row, 5, self._status_cell(eq.status))
        self.inventory_table.setCellWidget(row, 6, self._action_cell(eq))

    def _status_cell(self, status):
        cell = QWidget()
        lay = QVBoxLayout(cell)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setAlignment(Qt.AlignVCenter)

        badge = QLabel(status)
        badge.setMinimumWidth(110)
        badge.setObjectName("badge")
        badge.setProperty("status", status)
        badge.setAlignment(Qt.AlignCenter)
        badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        lay.addWidget(badge)
        return cell

    def open_add_dialog(self):
        dialog = AddEquipmentDialog(self)
        if dialog.exec() == QDialog.Accepted:
            name, category, quantity = dialog.get_data()
            self.manager.add_equipment(name, category, quantity)

    def remove_selected(self):
        ids = [self.inventory_table.item(row, 1).text()
               for row in range(self.inventory_table.rowCount())
               if (not self.inventory_table.isRowHidden(row)
                   and self.inventory_table.item(row, 0).checkState() == Qt.Checked)]
        if not ids:
            return
        blocked = self.manager.remove_equipment(ids)
        if blocked:
            QMessageBox.warning(
                self, "Cannot Remove",
                "These items are still borrowed and were not removed:\n- "
                + "\n- ".join(blocked))

    def _action_cell(self, eq):
        btn = QPushButton("•••")
        btn.setObjectName("btn_action")
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda _, e=eq, b=btn: self.show_status_menu(e, b))
        return btn

    def show_status_menu(self, eq, button):
        menu = QMenu(self)
        for src_status, dst_status in MOVES:
            action = menu.addAction(
                f"{src_status.capitalize()} → {dst_status.capitalize()}   ({eq.units(src_status)})")
            action.setEnabled(eq.units(src_status) > 0)
            action.triggered.connect(
                lambda _, s=src_status, d=dst_status: self.move_units(eq, s, d))
        menu.exec_(button.mapToGlobal(button.rect().bottomLeft()))

    def move_units(self, eq, source, target):
        max_units = eq.units(source)
        count = 1
        if max_units > 1:
            count, ok = QInputDialog.getInt(
                self, "Move Units",
                f"How many units ({source.capitalize()} → {target.capitalize()})?",
                1, 1, max_units)
            if not ok:
                return
        try:
            self.manager.move_units(eq, source, target, count)
        except TransactionError as err:
            QMessageBox.warning(self, "Cannot Move", str(err))


class AddEquipmentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("add_dialog")
        self.setWindowTitle("Add Equipment")
        self.setModal(True)
        self.setFixedWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(6)

        title = QLabel("Add Equipment")
        title.setObjectName("card_title")
        layout.addWidget(title)

        layout.addWidget(self._field_label("Name"))
        self.name_input = QLineEdit()
        self.name_input.setObjectName("form_input")
        self.name_input.setPlaceholderText("Equipment Name")
        layout.addWidget(self.name_input)

        layout.addWidget(self._field_label("Category"))
        self.category_input = QComboBox()
        self.category_input.setObjectName("form_input")
        self.category_input.addItems(CATEGORIES)
        layout.addWidget(self.category_input)

        layout.addWidget(self._field_label("Quantity"))
        self.quantity_input = QSpinBox()
        self.quantity_input.setObjectName("form_input")
        self.quantity_input.setRange(1, 999)
        layout.addWidget(self.quantity_input)

        layout.addSpacing(16)
        buttons = QHBoxLayout()
        self.btn_cancel = QPushButton("CANCEL")
        self.btn_cancel.setObjectName("btn_cancel")
        self.btn_confirm = QPushButton("ADD EQUIPMENT")
        self.btn_confirm.setObjectName("btn_confirm")
        for b in (self.btn_cancel, self.btn_confirm):
            b.setMinimumHeight(44)
            b.setCursor(Qt.PointingHandCursor)
            buttons.addWidget(b)
        layout.addLayout(buttons)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_confirm.clicked.connect(self.validate_and_accept)

    def _field_label(self, text):
        lbl = QLabel(text)
        lbl.setObjectName("field_label")

        return lbl

    def validate_and_accept(self):
        if not self.name_input.text().strip():
            self.name_input.setFocus()
            return
        self.accept()

    def get_data(self):
        return (self.name_input.text().strip(),
                self.category_input.currentText(),
                self.quantity_input.value())