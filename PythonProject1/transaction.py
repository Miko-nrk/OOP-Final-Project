from datetime import datetime, timedelta

DURATIONS = {
    "1 Hour": timedelta(hours=1),
    "3 Hours": timedelta(hours=3),
    "1 Day": timedelta(days=1),
    "3 Days": timedelta(days=3),
    "5 Days": timedelta(days=5),
    "1 Week": timedelta(weeks=1),
    "More than 1 Week": None,
}


class BorrowingTransaction:
    def __init__(self, student, equipment, duration="1 Day", borrowed_at=None):
        self.student = student
        self.equipment = equipment
        self.duration = duration
        self.borrowed_at = borrowed_at or datetime.now()
        length = DURATIONS.get(duration)
        self.due_date = self.borrowed_at + length if length else None
        self.returned_at = None
        self.status = "Borrowed"
        self.overdue_notified = False

    @property
    def is_active(self):
        return self.status == "Borrowed"

    @property
    def is_overdue(self):
        return (self.is_active
                and self.due_date is not None
                and datetime.now() > self.due_date)

    def return_item(self):
        if not self.is_active:
            return False
        if not self.equipment.return_equipment():
            return False
        self.status = "Returned"
        self.returned_at = datetime.now()
        return True

    def __str__(self):
        return (f"{self.student.name} ({self.student.student_id}) -> "
                f"{self.equipment.name} ({self.equipment.equipment_id})")

    def to_dict(self):
        return {"student_id": self.student.student_id,
                "equipment_id": self.equipment.equipment_id,
                "duration": self.duration,
                "borrowed_at": self.borrowed_at.isoformat(),
                "returned_at": self.returned_at.isoformat() if self.returned_at else None,
                "status": self.status}

    @classmethod
    def from_dict(cls, data, student, equipment):
        tx = cls(student, equipment, data["duration"],
                 datetime.fromisoformat(data["borrowed_at"]))
        tx.status = data["status"]
        if data.get("returned_at"):
            tx.returned_at = datetime.fromisoformat(data["returned_at"])
        return tx