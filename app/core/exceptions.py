from fastapi import HTTPException, status


class FitFinderException(Exception):
    """Base exception for Fit Finder application."""

    def __init__(self, message: str = "An error occurred"):
        self.message = message
        super().__init__(self.message)


class ImageAnalysisError(FitFinderException):
    """Raised when image analysis fails."""

    pass


class ProductSearchError(FitFinderException):
    """Raised when product search fails."""

    pass


class S3UploadError(FitFinderException):
    """Raised when S3 operations fail."""

    pass


class DatabaseError(FitFinderException):
    """Raised when database operations fail."""

    pass


class SearchNotFoundError(FitFinderException):
    """Raised when a search record is not found."""

    pass


# HTTP Exceptions for API responses
def not_found_exception(detail: str = "Resource not found") -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def bad_request_exception(detail: str = "Bad request") -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


def internal_server_exception(detail: str = "Internal server error") -> HTTPException:
    return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)
