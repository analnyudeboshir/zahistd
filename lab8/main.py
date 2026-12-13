import argparse
import sys
from math import sqrt


def discrete_log(base: int, target: int, modulus: int) -> int:
    #Повертає найменший невід’ємний показник або -1 за відсутності збігу.  Модуль має бути непарним простим числом, а основа й цільовий    залишок мають лежати в діапазоні від 1 до modulus - 1.
    # За малою теоремою Ферма достатньо перевірити 0 <= x < modulus - 1.
    step = int(sqrt(modulus - 2)) + 1
    baby_steps = {}
    residue = 1
    for exponent in range(step):
        baby_steps.setdefault(residue, exponent)
        residue = residue * base % modulus

    # Цей степінь дає обернений елемент до base**step за модулем modulus.
    giant_factor = pow(base, modulus - 1 - step, modulus)
    residue = target
    for block in range(0, modulus - 1, step):
        tail = baby_steps.get(residue)
        if tail is not None and block + tail < modulus - 1:
            return block + tail
        residue = residue * giant_factor % modulus

    return -1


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
        description="Пошук показника X, для якого G^X mod Q = H.",
        epilog=(
            "Приклад запуску\n"
            "  python main.py 654 4547 11087\n\n"
            "Без аргументів програма читає один рядок G H Q у форматі CodinGame."
        ),
    )
    parser.add_argument("base", type=int, metavar="G", help="основа степеня")
    parser.add_argument("target", type=int, metavar="H", help="потрібний залишок")
    parser.add_argument("modulus", type=int, metavar="Q", help="непарний простий модуль")

    if sys.argv[1:]:
        args = parser.parse_args()
        base, target, modulus = args.base, args.target, args.modulus
    else:
        try:
            base, target, modulus = map(int, input().split())
        except (EOFError, ValueError):
            parser.error("Введіть три цілі числа G H Q.")

    if not 3 <= modulus < 50_000_000_000:
        parser.error("Модуль Q має бути від 3 до 49 999 999 999.")
    divisors = range(3, int(sqrt(modulus)) + 1, 2)
    if modulus % 2 == 0 or any(modulus % divisor == 0 for divisor in divisors):
        parser.error("Модуль Q має бути непарним простим числом.")
    if not (0 < base < modulus and 0 < target < modulus):
        parser.error("Числа G і H мають бути додатними й меншими за Q.")
    print(discrete_log(base, target, modulus))


if __name__ == "__main__":
    configure_output()
    main()
