from app.core.exceptions import Conflict, NotFound


class LivreurNotFound(NotFound):
    def __init__(self):
        super().__init__("Livreur introuvable")


class LivreurInUse(Conflict):
    def __init__(self):
        super().__init__("Livreur lié à des colis")
