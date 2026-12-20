from app.core.exceptions import Conflict, NotFound


class DestinataireNotFound(NotFound):
    def __init__(self):
        super().__init__("Destinataire introuvable")


class DestinataireInUse(Conflict):
    def __init__(self):
        super().__init__("Destinataire lié à des colis")
