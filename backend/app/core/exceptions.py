"""Custom domain exceptions and HTTP error handlers."""

from fastapi import HTTPException, status


class PlacementPrepException(HTTPException):
    """Base exception for application domain errors."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class EntityNotFoundException(PlacementPrepException):
    def __init__(self, entity_name: str, entity_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{entity_name} with identifier '{entity_id}' was not found.",
        )


class AccessDeniedException(PlacementPrepException):
    def __init__(self, detail: str = "You do not have permission to access this resource."):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class InvalidCredentialsException(PlacementPrepException):
    def __init__(self, detail: str = "Invalid email or password."):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
        )


class FileProcessingException(PlacementPrepException):
    def __init__(self, detail: str = "Failed to process the uploaded file."):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
        )
