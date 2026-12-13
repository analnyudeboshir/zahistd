
import argparse
import sys
from string import ascii_uppercase
from typing import Sequence

ALPHABET = ascii_uppercase
ALPHABET_SIZE = len(ALPHABET)


def caesar_shift(message: str, initial_shift: int, direction: int) -> str:
    #Зсуває літери з урахуванням їхніх позицій і напряму зсуву.
    shifted_letters = []
    for position, letter in enumerate(message):
        letter_index = ord(letter) - ord("A")
        shift = direction * (initial_shift + position)
        shifted_index = (letter_index + shift) % ALPHABET_SIZE
        shifted_letters.append(ALPHABET[shifted_index])
    return "".join(shifted_letters)


def apply_rotor(message: str, rotor: str, *, inverse: bool = False) -> str:
    #Застосовує пряму або обернену підстановку одного ротора.
    source, target = (rotor, ALPHABET) if inverse else (ALPHABET, rotor)
    return message.translate(str.maketrans(source, target))


def encode(message: str, initial_shift: int, rotors: Sequence[str]) -> str:
    #Виконує позиційний зсув і підстановки роторів I, II та III.
    result = caesar_shift(message, initial_shift, direction=1)
    for rotor in rotors:
        result = apply_rotor(result, rotor)
    return result


def decode(message: str, initial_shift: int, rotors: Sequence[str]) -> str:
    #Скасовує підстановки у зворотному порядку й віднімає зсув.
    result = message
    for rotor in reversed(rotors):
        result = apply_rotor(result, rotor, inverse=True)
    return caesar_shift(result, initial_shift, direction=-1)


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
        description="Шифрування та дешифрування за моделлю Енігми.",
        epilog=(
            "Приклад запуску\n"
            "  python main.py ENCODE 4 BDFHJLCPRTXVZNYEIWGAKMUSQO "
            "AJDKSIRUXBLHWTMCQGZNPYFVOE EKMFLGDQVZNTOWYHXUSPAIBRCJ AAA\n\n"
            "Без аргументів програма читає шість рядків у форматі CodinGame."
        ),
    )
    operations = {"ENCODE": encode, "DECODE": decode}
    parser.add_argument(
        "operation", choices=operations, help="ENCODE для шифрування, DECODE для дешифрування"
    )
    parser.add_argument("shift", type=int, metavar="ЗСУВ", help="ціле число від 0 до 25")
    parser.add_argument(
        "rotors", nargs=3, metavar="РОТОР", help="три перестановки 26 великих літер A–Z"
    )
    parser.add_argument("message", metavar="ТЕКСТ", help="від 1 до 49 великих літер A–Z")

    if sys.argv[1:]:
        args = parser.parse_args()
        operation, shift = args.operation, args.shift
        rotors, message = args.rotors, args.message
    else:
        try:
            operation = input()
            shift = int(input())
            rotors = [input() for _ in range(3)]
            message = input()
        except (EOFError, ValueError):
            parser.error("Для формату CodinGame введіть шість рядків із цілим зсувом.")

    if operation not in operations:
        parser.error("Очікується режим ENCODE або DECODE.")
    if not 0 <= shift < ALPHABET_SIZE:
        parser.error("Початковий зсув має бути від 0 до 25.")
    if any("".join(sorted(rotor)) != ALPHABET for rotor in rotors):
        parser.error("Кожен ротор має містити всі 26 великих літер A–Z рівно по одному разу.")
    if not 1 <= len(message) <= 49 or any(letter not in ALPHABET for letter in message):
        parser.error("Повідомлення має містити від 1 до 49 великих літер A–Z.")

    print(operations[operation](message, shift, rotors))


if __name__ == "__main__":
    configure_output()
    main()
