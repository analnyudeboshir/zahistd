import argparse
import sys
from string import ascii_letters


ALPHABET_SIZE = 26
# Частоти англійських літер від A до Z з умови CodinGame.
ENGLISH_FREQUENCIES = (
    8.08, 1.67, 3.18, 3.99, 12.56, 2.17, 1.80, 5.27, 7.24,
    0.14, 0.63, 4.04, 2.60, 7.38, 7.47, 1.91, 0.09, 6.42,
    6.59, 9.15, 2.79, 1.00, 1.89, 0.21, 1.65, 0.07,
)


def find_shift(message: str) -> int:
    #Повертає найімовірніший зсув шифру Цезаря.
    counts = [0] * ALPHABET_SIZE
    for char in message:
        if char in ascii_letters:
            counts[ord(char.lower()) - ord("a")] += 1

    letter_count = sum(counts)
    if letter_count == 0:
        return 0

    frequency_total = sum(ENGLISH_FREQUENCIES)
    expected_counts = [
        letter_count * frequency / frequency_total
        for frequency in ENGLISH_FREQUENCIES
    ]

    best_shift = 0
    best_score = float("inf")
    for shift in range(ALPHABET_SIZE):
        score = 0.0
        for index, expected in enumerate(expected_counts):
            # Після шифрування літера переходить на shift позицій уперед.
            encrypted_index = (index + shift) % ALPHABET_SIZE
            difference = counts[encrypted_index] - expected
            score += difference ** 2 / expected

        if score < best_score:
            best_score = score
            best_shift = shift

    return best_shift


def decrypt(message: str, shift: int) -> str:
    #Зсуває латинські літери назад, зберігаючи їхній регістр.
    result = []
    for char in message:
        if "A" <= char <= "Z":
            first_letter = ord("A")
        elif "a" <= char <= "z":
            first_letter = ord("a")
        else:
            result.append(char)
            continue

        index = (ord(char) - first_letter - shift) % ALPHABET_SIZE
        result.append(chr(first_letter + index))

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
    parser = UkrainianArgumentParser(
        description="Дешифрування шифру Цезаря за частотами літер.",
        epilog=(
            "Приклад запуску\n"
            '  python main.py "Cqn vdbndv xynwb jc 10:30. Yunjbn tnny hxda crltnc, '
            'jwm vnnc cqn anbc xo cqn paxdy wnja cqn nwcajwln."\n\n'
            "Без аргументів програма читає один рядок зі стандартного вводу."
        ),
    )
    parser.add_argument(
        "ciphertext", nargs="?", metavar="ШИФРОГРАМА", help="зашифрований текст, за потреби в лапках"
    )
    message = parser.parse_args().ciphertext
    if message is None:
        try:
            message = input()
        except EOFError:
            parser.error("Передайте шифрограму як аргумент або через стандартний ввід.")

    print(decrypt(message, find_shift(message)))


if __name__ == "__main__":
    configure_output()
    main()
