STATUSES = ("AVAILABLE", "BORROWED", "MAINTENANCE")
MOVABLE = ("AVAILABLE", "MAINTENANCE")
CATEGORY_PREFIXES = {
    "Electronics": "ELE",
    "Telecom": "TEL",
    "Assembly": "ASS",
    "Laboratory": "LAB",
}
CATEGORIES = list(CATEGORY_PREFIXES)
assert len(set(CATEGORY_PREFIXES.values())) == len(CATEGORY_PREFIXES), \
    "Duplicate category prefix in CATEGORY_PREFIXES"


def prefix_for(category):
    """ID prefix for a category (falls back to its first 3 letters if unlisted)."""
    return CATEGORY_PREFIXES.get(category, category[:3].upper())


class Equipment:
    def __init__(self, equipment_id, name, category, quantity):
        self.equipment_id = equipment_id
        self.name = name
        self.category = category
        self.quantity = quantity
        self.available = quantity
        self.maintenance = 0

    @property
    def borrowed(self):
        return self.quantity - self.available - self.maintenance

    @property
    def status(self):
        if self.maintenance >= self.quantity:
            return "MAINTENANCE"
        if self.available == 0:
            return "BORROWED"
        return "AVAILABLE"

    def borrow(self):
        if self.available > 0:
            self.available -= 1
            return True
        return False

    def return_equipment(self):
        if self.borrowed > 0:
            self.available += 1
            return True
        return False

    def set_status(self, status):
        if status == "AVAILABLE":
            self.available = self.quantity
            self.maintenance = 0
        elif status == "BORROWED":
            self.available = 0
            self.maintenance = 0
        elif status == "MAINTENANCE":
            self.available = 0
            self.maintenance = self.quantity

    def units(self, status):
        return {"AVAILABLE": self.available,
                "BORROWED": self.borrowed,
                "MAINTENANCE": self.maintenance}[status]

    def move_units(self, source, target, count):
        if source not in MOVABLE or target not in MOVABLE:
            return False
        if source == target or count < 1 or count > self.units(source):
            return False

        if source == "AVAILABLE":
            self.available -= count
        else:
            self.maintenance -= count

        if target == "AVAILABLE":
            self.available += count
        else:
            self.maintenance += count
        return True

    def to_dict(self):
        return {"equipment_id": self.equipment_id,
                "name": self.name,
                "category": self.category,
                "quantity": self.quantity,
                "available": self.available,
                "maintenance": self.maintenance}

    @classmethod
    def from_dict(cls, data):
        eq = cls(data["equipment_id"], data["name"],
                 data["category"], int(data["quantity"]))
        eq.available = int(data["available"])
        eq.maintenance = int(data["maintenance"])
        return eq