import json
import os

from PyQt5.QtCore import QObject, QTimer, pyqtSignal

from equipment import Equipment, prefix_for
from student import Student
from transaction import BorrowingTransaction

STORAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "equipment_data.json")


class TransactionError(Exception):
    """Raised when a borrow, return, or removal breaks a business rule."""


class InventoryManager(QObject):
    """Single source of truth shared by the Dashboard, Borrow and Inventory pages."""

    changed = pyqtSignal()
    event_logged = pyqtSignal(str)
    sync_status = pyqtSignal(str)

    def __init__(self, storage_file=STORAGE_FILE):
        super().__init__()
        self.storage_file = storage_file
        self.equipment_list = []
        self.students = {}
        self.transactions = []
        self.sync = None                  

        self._overdue_timer = QTimer(self)
        self._overdue_timer.timeout.connect(self.check_overdue)
        self._overdue_timer.start(60_000)

    def find_equipment(self, equipment_id):
        return next((e for e in self.equipment_list
                     if e.equipment_id == equipment_id), None)

    def active_transactions(self, student_id=None, equipment=None):
        return [t for t in self.transactions
                if t.is_active
                and (student_id is None or t.student.student_id == student_id)
                and (equipment is None or t.equipment is equipment)]

    def borrowers_of(self, equipment):
        return [t.student.name for t in self.active_transactions(equipment=equipment)]

    def generate_id(self, category):
        prefix = prefix_for(category)
        stem = f"EQ-{prefix}-"
        numbers = [int(e.equipment_id[len(stem):]) for e in self.equipment_list
                   if e.equipment_id.startswith(stem)
                   and e.equipment_id[len(stem):].isdigit()]
        return f"{stem}{max(numbers, default=0) + 1:02d}"

    def add_equipment(self, name, category, quantity):
        eq = Equipment(self.generate_id(category), name, category, quantity)
        self.equipment_list.append(eq)
        self._commit(f"ADDED: {eq.name} ({eq.equipment_id}) | {eq.category} | Qty: {eq.quantity}")
        return eq

    def remove_equipment(self, equipment_ids):
        """Remove items by id. Returns the names that were blocked (still on loan)."""
        blocked = []
        removed = []
        for eq_id in equipment_ids:
            eq = self.find_equipment(eq_id)
            if eq is None:
                continue
            if self.active_transactions(equipment=eq):
                blocked.append(eq.name)
                continue
            self.equipment_list.remove(eq)
            removed.append(eq)
        if removed:
            self.changed.emit()
            messages = [f"REMOVED: {eq.name} ({eq.equipment_id})" for eq in removed]
            for message in messages:
                self.event_logged.emit(message)
            self.save("; ".join(messages))
        return blocked

    def move_units(self, equipment, source, target, count):
        if not equipment.move_units(source, target, count):
            raise TransactionError("Those units cannot be moved.")
        self._commit(f"MOVED: {count} x {equipment.name} ({equipment.equipment_id}) | "
                     f"{source.capitalize()} -> {target.capitalize()}")

    def _lookup_student(self, student_id, name):
        student = self.students.get(student_id)
        if student and student.name.casefold() != name.casefold():
            raise TransactionError(
                f"Student ID {student_id} is already registered to {student.name}.")
        return student or Student(student_id, name)

    def borrow(self, student_id, name, equipment, duration):
        student = self._lookup_student(student_id, name)
        if student.has_borrowed(equipment):
            raise TransactionError(f"{student.name} is already borrowing {equipment.name}.")
        if not student.can_borrow():
            raise TransactionError(
                f"{student.name} already holds the maximum of {Student.MAX_ITEMS} items.")
        if not equipment.borrow():
            raise TransactionError(f"No units of {equipment.name} are available.")

        self.students[student_id] = student
        tx = BorrowingTransaction(student, equipment, duration)
        self.transactions.append(tx)
        student.add_borrowed(equipment)

        due = tx.due_date.strftime("%b %d, %I:%M %p") if tx.due_date else "no fixed date"
        self._commit(f"BORROW: {tx} | Duration: {duration} | Due: {due}")
        return tx

    def return_item(self, student_id, name, equipment):
        student = self.students.get(student_id)
        if student is None:
            raise TransactionError(f"No borrowing record for Student ID {student_id}.")
        if student.name.casefold() != name.casefold():
            raise TransactionError(
                f"Student ID {student_id} is registered to {student.name}, not {name}.")
        matches = self.active_transactions(student_id, equipment)
        if not matches:
            raise TransactionError(
                f"{student.name} has not borrowed {equipment.name}.")

        tx = matches[0]
        if not tx.return_item():
            raise TransactionError("This item could not be returned.")
        student.remove_borrowed(equipment)
        self._commit(f"RETURN: {tx}")
        return tx

    def check_overdue(self):
        for tx in self.active_transactions():
            if tx.is_overdue and not tx.overdue_notified:
                tx.overdue_notified = True
                self.event_logged.emit(f"OVERDUE: {tx}")

    def _commit(self, message):
        self.changed.emit()
        self.event_logged.emit(message)
        self.save(message)

    def snapshot(self):
        """All data as plain dictionaries (the format used by the JSON file and the server)."""
        return {"equipment": [e.to_dict() for e in self.equipment_list],
                "students": [s.to_dict() for s in self.students.values()],
                "transactions": [t.to_dict() for t in self.transactions]}

    def _write_file(self):
        if not self.storage_file:
            return True
        try:
            with open(self.storage_file, "w", encoding="utf-8") as f:
                json.dump(self.snapshot(), f, indent=2)
            return True
        except OSError:
            return False

    def save(self, event=None):
        """Save locally, then push the same data to the server when it is connected."""
        saved = self._write_file()
        if not saved:
            self.sync_status.emit("Save failed")
        elif self.sync is not None and self.sync.connected:
            self.sync.push(self.snapshot(), event)   # SyncClient reports the result
        elif self.sync is not None:
            self.sync_status.emit("Offline - saved locally")
        else:
            self.sync_status.emit("Saved locally")

    def _parse(self, data):
        """Turn a dictionary of saved data into live objects (raises on bad data)."""
        equipment = [Equipment.from_dict(d) for d in data["equipment"]]
        by_id = {e.equipment_id: e for e in equipment}
        students = {}
        for d in data["students"]:
            s = Student.from_dict(d)
            students[s.student_id] = s
        transactions = []
        for d in data["transactions"]:
            tx = BorrowingTransaction.from_dict(
                d, students[d["student_id"]], by_id[d["equipment_id"]])
            transactions.append(tx)
            if tx.is_active:
                tx.student.add_borrowed(tx.equipment)
        return equipment, students, transactions

    def load(self):
        if not self.storage_file or not os.path.exists(self.storage_file):
            return
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            equipment, students, transactions = self._parse(data)
        except (OSError, ValueError, KeyError):
            self.sync_status.emit("Load failed")
            return

        self.equipment_list = equipment
        self.students = students
        self.transactions = transactions
        self.changed.emit()
        self.event_logged.emit(f"LOADED: {len(equipment)} equipment record(s) from file")
        self.sync_status.emit("Saved locally")

    def attach_sync(self, client):
        """Connect a SyncClient so local changes are pushed and remote changes applied."""
        self.sync = client
        client.state_received.connect(self.on_remote_state)
        client.conflict.connect(self.on_conflict)

    def _apply_state(self, state):
        """Replace everything with the server's data (does NOT push it back)."""
        try:
            equipment, students, transactions = self._parse(state)
        except (ValueError, KeyError):
            self.sync_status.emit("Sync failed - invalid server data")
            return False
        self.equipment_list = equipment
        self.students = students
        self.transactions = transactions
        self.changed.emit()
        self._write_file()
        return True

    def on_remote_state(self, state):
        if state.get("revision", 0) == 0 and self.equipment_list:
            self.save("Initial upload of local data")
            return
        if self._apply_state(state):
            event = state.get("event")
            self.event_logged.emit(f"REMOTE: {event}" if event
                                   else "SYNCED: latest data loaded from server")

    def on_conflict(self, state):
        if self._apply_state(state):
            self.event_logged.emit(
                "CONFLICT: another client saved first - latest data reloaded, please retry")