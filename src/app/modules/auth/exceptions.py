from app.core.exceptions import SDMSException


class InvalidCredentials(SDMSException):

    def __init__(self):
        super().__init__("Email ou mot de passe incorrect",401)