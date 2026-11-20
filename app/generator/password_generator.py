import logging
import secrets

from app.generator.character_sets import get_character_groups
from app.generator.models import PasswordSettings

logger = logging.getLogger(__name__)


class PasswordGenerator:
    def __init__(self, settings: PasswordSettings):
        self.settings = settings

    def generate(self) -> str:
        groups = get_character_groups(self.settings)

        logger.debug(
            "Generating password: length=%d, groups=%d, group_sizes=%s",
            self.settings.length,
            len(groups),
            [len(g) for g in groups],
        )

        # По одному символу из каждой включённой группы.
        password = [secrets.choice(group) for group in groups]

        # Остальные символы берутся равномерно из общего пула.
        pool = "".join(groups)
        remaining = self.settings.length - len(password)
        password.extend(secrets.choice(pool) for _ in range(remaining))

        secrets.SystemRandom().shuffle(password)

        return "".join(password)