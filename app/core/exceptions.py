

class AppError(Exception):
    """Base exception for application errors."""


class ConfigurationError(AppError):
    """Raised when application configuration is invalid or missing."""


class PasswordGenerationError(AppError):
    """Raised when password generation fails."""


class PasswordAnalysisError(AppError):
    """Raised when password analysis fails."""


class AIServiceError(AppError):
    """Raised when an AI service operation fails."""


class AIConfigurationError(ConfigurationError):
    """Raised when AI service configuration is missing or invalid."""