from fastapi import status


class AppError(Exception):
    def __init__(
        self,
        message: str = "An unexpected error occurred.",
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    ):
        self.message = message
        self.status = status
        super().__init__(self.message)


class NotFoundError(AppError):
    def __init__(
        self,
        message: str = "Item not found.",
    ):
        super().__init__(message, status.HTTP_404_NOT_FOUND)


class AlreadyExistError(AppError):
    def __init__(
        self,
        message: str = "Item already exist.",
    ):
        super().__init__(message, status.HTTP_409_CONFLICT)


class InvalidInputError(AppError):
    def __init__(
        self,
        message: str = "Invalid input.",
        status=status.HTTP_422_UNPROCESSABLE_CONTENT,
    ):
        super().__init__(message, status)
