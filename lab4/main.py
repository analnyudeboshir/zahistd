import argparse
import sys


def recover_message(message1: bytes, message2: bytes, message3: bytes) -> bytes:
    #Відновлює повідомлення з трьох шифротекстів однакової довжини.
    if not (len(message1) == len(message2) == len(message3)):
        raise ValueError("Усі три шифротексти мають бути однакової довжини.")

    # Кожен ключ входить у вираз двічі, а x ^ x дорівнює нулю.
    return bytes(
        first ^ second ^ third
        for first, second, third in zip(message1, message2, message3)
    )


def configure_output() -> None:
    #Записує український текст у UTF-8 при перенаправленні виводу.
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if not stream.isatty():
            output = open(
                stream.fileno(), "w", encoding="utf-8", buffering=1, closefd=False
            )
            setattr(sys, name, output)


class UkrainianHelpFormatter(argparse.RawDescriptionHelpFormatter):
    def _format_usage(self, usage, actions, groups, prefix=None):
        if prefix is None:
            prefix = "Використання: python "
        return super()._format_usage(usage, actions, groups, prefix)


class UkrainianArgumentParser(argparse.ArgumentParser):
    def __init__(self, **kwargs):
        super().__init__(formatter_class=UkrainianHelpFormatter, add_help=False, **kwargs)
        self._positionals.title = "Аргументи"
        self._optionals.title = "Параметри"
        self.add_argument("-h", "--help", action="help", help="показати довідку й вийти")


def main() -> None:
    parser = UkrainianArgumentParser(
        description="Відновлення повідомлення за трьома шифротекстами XOR.",
        epilog=(
            "Приклад запуску\n"
            "  python main.py 00 41 00\n\n"
            "Без аргументів програма читає три рядки у форматі CodinGame."
        ),
    )
    parser.add_argument(
        "messages", nargs=3, metavar="HEX", help="три шифротексти однакової довжини в HEX"
    )
    try:
        messages = parser.parse_args().messages if sys.argv[1:] else [input() for _ in range(3)]
    except EOFError:
        parser.error("Передайте три шифротексти як аргументи або через стандартний ввід.")

    try:
        message1, message2, message3 = map(bytes.fromhex, messages)
    except ValueError:
        parser.error("Кожен шифротекст має складатися з пар шістнадцяткових цифр.")

    try:
        text = recover_message(message1, message2, message3).decode("ascii")
    except UnicodeDecodeError:
        parser.error("Відновлене повідомлення має бути в ASCII.")
    except ValueError as error:
        parser.error(str(error))
    print(text)


if __name__ == "__main__":
    configure_output()
    main()
