from fastapi import status

from app.exceptions.base import AlreadyExistError, AppError, NotFoundError


class AuthError(AppError):
    def __init__(
        self, message: str = "Not authorized", status=status.HTTP_401_UNAUTHORIZED
    ):
        super().__init__(message, status)


class UserAlreadyExistError(AlreadyExistError):
    def __init__(self):
        super().__init__("Username already in use")


class UserNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__("User not found")


class InvalidCredentialsError(AuthError):
    def __init__(self, message: str = "Invalid username or password"):
        super().__init__(message)


class InvalidTokenError(AuthError):
    pass


class UnauthorizedError(AuthError):
    pass


class NotAllowedError(AuthError):
    def __init__(self, message: str = "Not allowed", status=status.HTTP_403_FORBIDDEN):
        super().__init__(message, status)
