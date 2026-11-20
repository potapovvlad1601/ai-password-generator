from pydantic import BaseModel, Field, model_validator


class PasswordSettings(BaseModel):
    length: int = Field(default=16, ge=4, le=128)

    use_lowercase: bool = True
    use_uppercase: bool = True
    use_digits: bool = True
    use_symbols: bool = True

    exclude_ambiguous: bool = False

    @model_validator(mode="after")
    def validate_character_groups(self):
        if not any([
            self.use_lowercase,
            self.use_uppercase,
            self.use_digits,
            self.use_symbols,
        ]):
            raise ValueError(
                "At least one character group must be enabled."
            )

        enabled_groups = sum([
            self.use_lowercase,
            self.use_uppercase,
            self.use_digits,
            self.use_symbols,
        ])

        if self.length < enabled_groups:
            raise ValueError(
                "Password length must be greater than or equal "
                "to the number of enabled character groups."
            )

        return self