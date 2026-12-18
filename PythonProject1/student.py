class Student:
    MAX_ITEMS = 3
    
    def __init__(self, student_id, name, course=""):
        self.student_id = student_id
        self.name = name
        self.course = course
        self.borrowed_equipment = []

    def can_borrow(self):
        return len(self.borrowed_equipment) < self.MAX_ITEMS

    def has_borrowed(self, equipment):
        return equipment in self.borrowed_equipment

    def add_borrowed(self, equipment):
        self.borrowed_equipment.append(equipment)

    def remove_borrowed(self, equipment):
        if equipment in self.borrowed_equipment:
            self.borrowed_equipment.remove(equipment)

    def to_dict(self):
        return {"student_id": self.student_id,
                "name": self.name,
                "course": self.course}

    @classmethod
    def from_dict(cls, data):
        return cls(data["student_id"], data["name"], data.get("course", ""))