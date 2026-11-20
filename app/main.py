from app.core.config import settings
from app.generator.models import PasswordSettings
from app.generator.password_generator import PasswordGenerator
from app.generator.password_analyzer import PasswordAnalyzer


def main():
    # 1. Generator settings
    generator_settings = PasswordSettings(
        length=20,
        use_lowercase=True,
        use_uppercase=True,
        use_digits=True,
        use_symbols=True,
        exclude_ambiguous=True,
    )

    # 2. Generate password
    generator = PasswordGenerator(generator_settings)
    password = generator.generate()

    # 3. Analyze password
    analyzer = PasswordAnalyzer()
    analysis = analyzer.analyze(
        password,
        generator_settings,
    )

    print(f"Application: {settings.app_name}")
    print(f"Password: {password}")

    print("\nPassword analysis:")
    print(f"Length: {analysis.length}")
    print(f"Lowercase: {analysis.has_lowercase}")
    print(f"Uppercase: {analysis.has_uppercase}")
    print(f"Digits: {analysis.has_digits}")
    print(f"Symbols: {analysis.has_symbols}")
    print(f"Alphabet size: {analysis.alphabet_size}")
    print(f"Entropy: {analysis.entropy_bits:.2f} bits")
    print(f"Strength: {analysis.strength}")


if __name__ == "__main__":
    main()