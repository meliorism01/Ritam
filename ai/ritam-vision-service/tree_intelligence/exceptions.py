class TreeIntelligenceError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class UnsupportedResolutionError(TreeIntelligenceError):
    def __init__(self, message: str):
        super().__init__("UNSUPPORTED_RESOLUTION", message)


class InsufficientImageQualityError(TreeIntelligenceError):
    def __init__(self, message: str):
        super().__init__("INSUFFICIENT_IMAGE_QUALITY", message)


class InvalidGeoreferencingError(TreeIntelligenceError):
    def __init__(self, message: str):
        super().__init__("INVALID_GEOREFERENCING", message)


class ModelUnavailableError(TreeIntelligenceError):
    def __init__(self, message: str):
        super().__init__("MODEL_UNAVAILABLE", message)
