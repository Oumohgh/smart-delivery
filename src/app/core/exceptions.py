class SDMSException(Exception):

    def __init__(self, message: str, status_code: int):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFound(SDMSException):
    def __init__(self, message: str):
        super().__init__(message, 404)


class Conflict(SDMSException):
    def __init__(self, message: str):
        super().__init__(message, 409)


class Forbidden(SDMSException):
    def __init__(self, message: str):
        super().__init__(message, 403)


class InvalidData(SDMSException):
    def __init__(self, message: str):
        super().__init__(message, 422)
