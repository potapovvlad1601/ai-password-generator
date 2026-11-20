import secrets
import string

from app.generator.models import PasswordSettings


class PasswordGenerator:
    def __init__(self, settings: PasswordSettings):
        self.settings = settings

    def generate(self) -> str:
        character_groups = self._get_character_groups()

        password = [
            secrets.choice(group)
            for group in character_groups
        ]

        all_characters = "".join(character_groups)

        remaining_length = self.settings.length - len(password)

        password.extend(
            secrets.choice(all_characters)
            for _ in range(remaining_length)
        )

        secrets.SystemRandom().shuffle(password)

        return "".join(password)

    def _get_character_groups(self) -> list[str]:
        groups = []

        if self.settings.use_lowercase:
            groups.append(string.ascii_lowercase)

        if self.settings.use_uppercase:
            groups.append(string.ascii_uppercase)

        if self.settings.use_digits:
            groups.append(string.digits)

        if self.settings.use_symbols:
            groups.append(string.punctuation)

        if self.settings.exclude_ambiguous:
            ambiguous_characters = "O0l1I"

            groups = [
                "".join(
                    char for char in group
                    if char not in ambiguous_characters
                )
                for group in groups
            ]

        return groups