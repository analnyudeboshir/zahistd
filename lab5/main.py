#Повний перебір п’ятизначного PIN за MD5.

import argparse
import re
import sys
from hashlib import md5
from typing import Optional


PIN_LENGTH = 5
PIN_COUNT = 10 ** PIN_LENGTH


def crack(target_hash: str) -> Optional[str]:
    #Повертає PIN як рядок або None, якщо збігу немає.
    target_hash = target_hash.strip().lower()
    if re.fullmatch(r"[0-9a-f]{32}", target_hash) is None:
        raise ValueError("MD5-хеш має містити рівно 32 шістнадцяткові символи.")

    for number in range(PIN_COUNT):
        pin = str(number).zfill(PIN_LENGTH)
        if md5(pin.encode("ascii")).hexdigest() == target_hash:
            return pin
    return None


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
        description=__doc__,
        epilog="Приклад запуску\n  python main.py 827ccb0eea8a706c4c34a16891f84e7b",
    )
    parser.add_argument("target_hash", metavar="MD5-ХЕШ", help="рядок із 32 шістнадцяткових символів")
    args = parser.parse_args()

    try:
        pin = crack(args.target_hash)
    except ValueError as error:
        print(f"Помилка: {error}", file=sys.stderr)
        raise SystemExit(2)

    if pin is None:
        print("Збігу серед п’ятизначних PIN не знайдено.")
        raise SystemExit(1)

    print(pin)


if __name__ == "__main__":
    configure_output()
    main()
