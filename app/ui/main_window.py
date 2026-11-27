from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QCheckBox,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QMessageBox,
)
from PySide6.QtCore import Qt
from app.ui.ai_worker import AIWorker
from app.generator.models import PasswordSettings
from app.services.password_service import PasswordService


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.password_service = PasswordService()
        self.last_generation_settings = None
        self.last_analysis = None
        self.ai_worker = None

        self.setWindowTitle("AI Password Generator")
        self.setMinimumSize(605, 750)

        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)

        # Заголовок
        title = QLabel("AI Password Generator")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        main_layout.addWidget(title)

        # Настройки генерации
        self._create_generation_section(main_layout)

        # Результат генерации
        self._create_generated_password_section(main_layout)

        # Ручной ввод пароля
        self._create_manual_password_section(main_layout)

        # Результат анализа
        self._create_analysis_section(main_layout)

        # AI рекомендации
        self._create_ai_section(main_layout)

    def _create_generation_section(self, layout):
        group = QGroupBox("Настройки генерации")
        group_layout = QVBoxLayout()

        # Длина пароля
        length_layout = QHBoxLayout()

        length_label = QLabel("Длина пароля:")

        self.length_input = QSpinBox()
        self.length_input.setRange(4, 128)
        self.length_input.setValue(20)
        # self.length_input.setButtonSymbols(
        #     QSpinBox.ButtonSymbols.NoButtons
        # )

        length_layout.addWidget(length_label)
        length_layout.addWidget(self.length_input)

        group_layout.addLayout(length_layout)

        # Настройки наборов символов

        self.lowercase_checkbox = QCheckBox(
            "Строчные буквы (a-z)"
        )
        self.lowercase_checkbox.setChecked(True)

        self.uppercase_checkbox = QCheckBox(
            "Заглавные буквы (A-Z)"
        )
        self.uppercase_checkbox.setChecked(True)

        self.digits_checkbox = QCheckBox(
            "Цифры (0-9)"
        )
        self.digits_checkbox.setChecked(True)

        self.symbols_checkbox = QCheckBox(
            "Специальные символы"
        )
        self.symbols_checkbox.setChecked(True)

        self.ambiguous_checkbox = QCheckBox(
            "Исключить неоднозначные символы (O, 0, l, 1, I)"
        )

        # Первые три настройки располагаем в одной строке
        basic_options_layout = QHBoxLayout()

        basic_options_layout.addWidget(self.lowercase_checkbox)
        basic_options_layout.addWidget(self.uppercase_checkbox)
        basic_options_layout.addWidget(self.digits_checkbox)

        group_layout.addLayout(basic_options_layout)

        # Дополнительные настройки располагаем ниже
        additional_options_layout = QHBoxLayout()
        additional_options_layout.setAlignment(Qt.AlignLeft)
        additional_options_layout.setSpacing(30)

        additional_options_layout.addWidget(self.symbols_checkbox)
        additional_options_layout.addWidget(self.ambiguous_checkbox)

        group_layout.addLayout(additional_options_layout)

        # Кнопка генерации
        self.generate_button = QPushButton(
            "Сгенерировать пароль"
        )

        group_layout.addWidget(self.generate_button)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_generated_password_section(self, layout):
        group = QGroupBox("Сгенерированный пароль")
        group_layout = QVBoxLayout()

        self.generated_password_output = QLineEdit()
        self.generated_password_output.setReadOnly(True)
        self.generated_password_output.setPlaceholderText(
            "Здесь появится сгенерированный пароль"
        )

        group_layout.addWidget(self.generated_password_output)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_manual_password_section(self, layout):
        group = QGroupBox("Самостоятельный ввод пароля")
        group_layout = QVBoxLayout()

        self.manual_password_input = QLineEdit()
        self.manual_password_input.setPlaceholderText(
            "Введите пароль для анализа"
        )

        # Скрываем символы пароля
        self.manual_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.analyze_button = QPushButton(
            "Анализировать пароль"
        )

        group_layout.addWidget(self.manual_password_input)
        group_layout.addWidget(self.analyze_button)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_analysis_section(self, layout):
        group = QGroupBox("Результат анализа")
        group_layout = QVBoxLayout()

        self.analysis_output = QTextEdit()
        self.analysis_output.setReadOnly(True)
        self.analysis_output.setPlaceholderText(
            "Здесь появятся характеристики пароля"
        )
        self.analysis_output.setMaximumHeight(130)

        group_layout.addWidget(self.analysis_output)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_ai_section(self, layout):
        group = QGroupBox("AI-рекомендации")
        group_layout = QVBoxLayout()

        self.ai_output = QTextEdit()
        self.ai_output.setReadOnly(True)
        self.ai_output.setPlaceholderText(
            "Здесь будут отображаться рекомендации AI"
        )

        self.ai_output.setMaximumHeight(150)

        group_layout.addWidget(self.ai_output)

        group.setLayout(group_layout)
        layout.addWidget(group)

        self.ai_button = QPushButton(
            "Получить AI-рекомендации"
        )

        self.ai_button.setEnabled(False)

        group_layout.addWidget(self.ai_button)

    def _connect_signals(self):
        self.generate_button.clicked.connect(
            self.generate_password
        )

        self.analyze_button.clicked.connect(
            self.analyze_manual_password
        )

        self.ai_button.clicked.connect(
            self.request_ai_recommendations
        )

    def generate_password(self):
        try:
            settings = PasswordSettings(
                length=self.length_input.value(),
                use_lowercase=self.lowercase_checkbox.isChecked(),
                use_uppercase=self.uppercase_checkbox.isChecked(),
                use_digits=self.digits_checkbox.isChecked(),
                use_symbols=self.symbols_checkbox.isChecked(),
                exclude_ambiguous=self.ambiguous_checkbox.isChecked(),
            )

            result = self.password_service.generate_password(
                settings
            )

            self.generated_password_output.setText(
                result.password
            )

            self.last_generation_settings = settings
            self.last_analysis = result.analysis
            self.ai_output.clear()
            self.ai_button.setEnabled(self.ai_worker is None)
            self._display_analysis(result.analysis)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка настроек",
                str(error),
            )

    def analyze_manual_password(self):
        password = self.manual_password_input.text()

        if not password:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Введите пароль для анализа.",
            )
            return

        try:
            analysis = self.password_service.analyze_password(
                password
            )

            self._display_analysis(analysis)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка анализа",
                str(error),
            )

    def _display_analysis(self, analysis):
        entropy = (
            f"{analysis.entropy_bits:.2f} bits"
            if analysis.entropy_bits is not None
            else "Не определена"
        )

        result = (
            f"Длина: {analysis.length}\n"
            f"Строчные буквы: {'Да' if analysis.has_lowercase else 'Нет'}\n"
            f"Заглавные буквы: {'Да' if analysis.has_uppercase else 'Нет'}\n"
            f"Цифры: {'Да' if analysis.has_digits else 'Нет'}\n"
            f"Специальные символы: {'Да' if analysis.has_symbols else 'Нет'}\n"
            f"Размер алфавита: {analysis.alphabet_size}\n"
            f"Энтропия: {entropy}\n"
            f"Категория: {analysis.strength}"
        )

        self.analysis_output.setPlainText(result)

    def request_ai_recommendations(self):
        if self.last_generation_settings is None or self.last_analysis is None:
            QMessageBox.warning(
                self,
                "Нет данных для AI",
                "Сначала сгенерируйте пароль, чтобы получить рекомендации.",
            )
            return

        self.ai_button.setEnabled(False)
        self.ai_output.setPlainText("AI готовит рекомендации...")

        self.ai_worker = AIWorker(
            settings=self.last_generation_settings,
            analysis=self.last_analysis,
        )
        self.ai_worker.finished_successfully.connect(
            self._display_ai_recommendations
        )
        self.ai_worker.failed.connect(self._display_ai_error)
        self.ai_worker.finished.connect(self._finish_ai_request)
        self.ai_worker.start()

    def _display_ai_recommendations(self, recommendations: str):
        self.ai_output.setPlainText(recommendations)

    def _display_ai_error(self, error_message: str):
        self.ai_output.setPlainText(
            "Не удалось получить AI-рекомендации."
        )
        QMessageBox.warning(
            self,
            "Ошибка AI",
            error_message,
        )

    def _finish_ai_request(self):
        if self.ai_worker is None:
            return

        self.ai_worker.deleteLater()
        self.ai_worker = None
        self.ai_button.setEnabled(True)
