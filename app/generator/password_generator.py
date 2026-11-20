import secrets
import string

from app.generator.models import PasswordSettings


class PasswordGenerator:
    def __init__(self, settings: PasswordSettings):
        self.settings = settings

    def generate(self) -> str:
        character_groups = self._get_character_groups()

        print("Settings length:", self.settings.length)
        print("Character groups:", len(character_groups))
        print("Group sizes:", [len(group) for group in character_groups])

        password = [
            secrets.choice(group)
            for group in character_groups
        ]

        all_characters = "".join(character_groups)

        remaining_length = self.settings.length - len(password)

        print("Initial password length:", len(password))
        print("Remaining length:", remaining_length)

        password.extend(
            secrets.choice(all_characters)
            for _ in range(remaining_length)
        )

        print("Length before shuffle:", len(password))

        secrets.SystemRandom().shuffle(password)

        result = "".join(password)

        print("Final password length:", len(result))

        return result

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