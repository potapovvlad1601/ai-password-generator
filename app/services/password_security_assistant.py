from dataclasses import dataclass

from app.services.password_service import PasswordResult


@dataclass
class PasswordSecurityResult:
    password_result: PasswordResult
    ai_recommendations: str