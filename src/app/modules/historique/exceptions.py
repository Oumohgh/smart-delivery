from app.core.exceptions import NotFound


class HistoriqueColisNotFound(NotFound):
    def __init__(self):
        super().__init__("Colis introuvable")
