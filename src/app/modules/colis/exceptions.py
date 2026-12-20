from app.core.exceptions import Conflict, Forbidden, InvalidData, NotFound


class ColisNotFound(NotFound):
    def __init__(self):
        super().__init__("Colis introuvable")


class IncompatibleStatut(Conflict):
    """Le statut actuel du colis interdit l'opération."""


class LivreurNonAssigne(Forbidden):
    def __init__(self):
        super().__init__("Seul le livreur assigné peut effectuer cette opération")


class PreuveInvalide(InvalidData):
    """Le fichier ne satisfait pas les conditions d'une preuve de livraison."""
