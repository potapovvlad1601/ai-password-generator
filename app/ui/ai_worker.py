import asyncio

from PySide6.QtCore import QThread, Signal

from app.generator.models import PasswordSettings
from app.generator.password_analyzer import PasswordAnalysis


class AIWorker(QThread):
    finished_successfully = Signal(str)
    failed = Signal(str)

    def __init__(
        self,
        settings: PasswordSettings,
        analysis: PasswordAnalysis,
    ):
        super().__init__()

        self.settings = settings
        self.analysis = analysis

    def run(self):
        try:
            asyncio.run(self._get_recommendations())

        except Exception as error:
            self.failed.emit(str(error))

    async def _get_recommendations(self):
        # Импорт SDK и загрузка конфигурации выполняются только после нажатия
        # кнопки и в фоновом потоке, чтобы не задерживать показ главного окна.
        from app.ai.ai_assistant import AIAssistant
        from app.ai.anthropic_client import AnthropicClient

        client = AnthropicClient()
        try:
            assistant = AIAssistant(client)
            response = await assistant.get_security_advice(
                settings=self.settings,
                analysis=self.analysis,
            )
        finally:
            await client.aclose()

        self.finished_successfully.emit(response)
