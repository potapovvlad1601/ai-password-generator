from dataclasses import dataclass

from app.generator.models import PasswordSettings
from app.generator.password_generator import PasswordGenerator
from app.generator.password_analyzer import PasswordAnalyzer
from app.generator.password_analyzer import PasswordAnalysis


@dataclass
class PasswordResult:
    password: str
    analysis: PasswordAnalysis


class PasswordService:
    def __init__(self):
        self.analyzer = PasswordAnalyzer()

    def generate_password(
        self,
        settings: PasswordSettings,
    ) -> PasswordResult:
        generator = PasswordGenerator(settings)

        password = generator.generate()

        analysis = self.analyzer.analyze(
            password=password,
            settings=settings,
        )

        return PasswordResult(
            password=password,
            analysis=analysis,
        )

    def analyze_password(
        self,
        password: str,
    ) -> PasswordAnalysis:
        return self.analyzer.analyze(password)