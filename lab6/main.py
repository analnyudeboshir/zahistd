#Завадостійке кодування з потрійним повторенням бітів.

import argparse
import sys


BITS_PER_BYTE = 8
REPETITIONS = 3
ENCODED_BYTE_LENGTH = BITS_PER_BYTE * REPETITIONS


def encode(text: str) -> str:
    #Перетворює ASCII-текст на рядок із потроєними бітами.
    data = text.encode("ascii")
    result = []

    for byte in data:
        for bit in format(byte, "08b"):
            result.append(bit * REPETITIONS)

    return "".join(result)


def decode(bits: str) -> str:
    #Відновлює символи голосуванням більшістю в кожній трійці.
    if len(bits) % ENCODED_BYTE_LENGTH:
        raise ValueError("Довжина рядка має бути кратною 24.")
    if set(bits) - {"0", "1"}:
        raise ValueError("Кодований рядок може містити лише 0 та 1.")

    result = []
    for start in range(0, len(bits), ENCODED_BYTE_LENGTH):
        byte = 0
        for index in range(start, start + ENCODED_BYTE_LENGTH, REPETITIONS):
            triple = bits[index : index + REPETITIONS]
            majority_bit = int(triple.count("1") >= 2)
            byte = (byte << 1) | majority_bit
        result.append(chr(byte))

    return "".join(result)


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
    encode_example = "python main.py encode A"
    decode_example = "python main.py decode 100111000000000000000111"
    parser = UkrainianArgumentParser(
        description=__doc__,
        epilog=(
            "Аргументи команд\n"
            "  ТЕКСТ  рядок із символів ASCII для encode\n"
            "  БІТИ   двійковий рядок, довжина якого кратна 24, для decode\n\n"
            f"Приклад запуску\n  {encode_example}\n  {decode_example}"
        ),
    )
    commands = parser.add_subparsers(
        dest="command", metavar="{encode,decode}", help="виберіть операцію"
    )
    commands.required = True
    encode_command = commands.add_parser(
        "encode",
        help="закодувати текст ASCII",
        description="Кодування тексту ASCII.",
        epilog=f"Приклад запуску\n  {encode_example}",
    )
    encode_command.add_argument("text", metavar="ТЕКСТ", help="рядок із символів ASCII")
    decode_command = commands.add_parser(
        "decode",
        help="відновити текст із бітів",
        description="Декодування бітового рядка.",
        epilog=f"Приклад запуску\n  {decode_example}",
    )
    decode_command.add_argument(
        "bits", metavar="БІТИ", help="двійковий рядок, довжина якого кратна 24"
    )
    args = parser.parse_args()

    if args.command == "encode":
        try:
            print(encode(args.text))
        except UnicodeEncodeError:
            parser.error("Введіть текст із символів ASCII.")
        return

    try:
        print(decode(args.bits))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    configure_output()
    main()
