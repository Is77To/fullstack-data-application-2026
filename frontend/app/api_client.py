class ApiError(Exception):
    """Erreur renvoyée par le backend."""

    def __init__(self, status_code: int, detail):
        super().__init__(f"{status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail