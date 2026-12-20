from app.core.exceptions import Conflict, NotFound


class ClientNotFound(NotFound):
    def __init__(self):
        super().__init__("Client expéditeur introuvable")


class ClientInUse(Conflict):
    def __init__(self):
        super().__init__("Client expéditeur lié à des colis")
