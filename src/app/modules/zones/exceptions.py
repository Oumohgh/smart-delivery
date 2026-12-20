from app.core.exceptions import Conflict, NotFound


class ZoneNotFound(NotFound):
    def __init__(self):
        super().__init__("Zone introuvable")


class ZoneInUse(Conflict):
    def __init__(self):
        super().__init__("Zone liée à des livreurs ou à des colis")
