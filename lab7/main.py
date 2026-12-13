#Декодування QR-кодів версії 1 з готової матриці 21 × 21.

import argparse
import json
import sys
from itertools import islice
from pathlib import Path
from typing import Callable, Iterator, Sequence, Tuple


SIZE = 21
ALPHANUMERIC = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
# Індекс відповідає двом бітам рівня корекції: M, L, H, Q.
DATA_CODEWORDS = (16, 19, 9, 13)
MASKS = (
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
)
FORMAT_CELLS = (
    [(r, 8) for r in (0, 1, 2, 3, 4, 5, 7, 8)]
    + [(8, c) for c in (7, 5, 4, 3, 2, 1, 0)]
)
ECI_ENCODINGS = {3: "iso-8859-1", 20: "shift_jis", 26: "utf-8", 27: "ascii"}

def _read_format(matrix: Sequence[Sequence[int]]) -> Tuple[int, int]:
    #Повертає номер маски і кількість байтів даних.
    word = sum(
        matrix[row][col] << bit for bit, (row, col) in enumerate(FORMAT_CELLS)
    ) ^ 0x5412
    # BCH використовується лише для перевірки формату.
    remainder = word
    for bit in range(14, 9, -1):
        if remainder & (1 << bit):
            remainder ^= 0x537 << (bit - 10)
    if remainder:
        raise ValueError("Пошкоджено службові біти формату QR-коду.")
    return (word >> 10) & 7, DATA_CODEWORDS[word >> 13]


def _is_reserved(row: int, col: int) -> bool:
    return (
        row == 6
        or col == 6
        or (row < 9 and (col < 9 or col >= 13))
        or (row >= 13 and col < 9)
    )


def _data_bits(
    matrix: Sequence[Sequence[int]], mask: Callable[[int, int], bool]
) -> Iterator[int]:
    # Пари стовпців читаються від правого краю зі зміною напрямку.
    upwards = True
    for right in (20, 18, 16, 14, 12, 10, 8, 5, 3, 1):
        rows = range(SIZE - 1, -1, -1) if upwards else range(SIZE)
        for row in rows:
            for col in (right, right - 1):
                if not _is_reserved(row, col):
                    yield matrix[row][col] ^ mask(row, col)
        upwards = not upwards


class _BitReader:
    def __init__(self, bits: Sequence[int]) -> None:
        self.bits = bits
        self.offset = 0

    @property
    def remaining(self) -> int:
        return len(self.bits) - self.offset

    def read(self, width: int) -> int:
        if width > self.remaining:
            raise ValueError("Недостатньо бітів для заявленої довжини даних.")
        end = self.offset + width
        value = 0
        for bit in self.bits[self.offset:end]:
            value = (value << 1) | bit
        self.offset = end
        return value


def _read_eci(reader: _BitReader) -> str:
    first = reader.read(8)
    if first < 0x80:
        assignment = first
    elif first < 0xC0:
        assignment = ((first & 0x3F) << 8) | reader.read(8)
    elif first < 0xE0:
        assignment = ((first & 0x1F) << 16) | reader.read(16)
    else:
        raise ValueError("Некоректний префікс ECI.")
    if assignment not in ECI_ENCODINGS:
        raise ValueError(f"Непідтримуване кодування ECI {assignment}.")
    return ECI_ENCODINGS[assignment]


def _decode_data(reader: _BitReader) -> str:
    parts = []
    encoding = "iso-8859-1"
    while reader.remaining >= 4:
        mode = reader.read(4)
        if mode == 0:
            break
        if mode == 4:
            count = reader.read(8)
            parts.append(bytes(reader.read(8) for _ in range(count)).decode(encoding))
        elif mode == 1:
            count = reader.read(10)
            for start in range(0, count, 3):
                width = min(3, count - start)
                value = reader.read((0, 4, 7, 10)[width])
                if value >= 10 ** width:
                    raise ValueError("Некоректна група цифр у QR-коді.")
                parts.append(str(value).zfill(width))
        elif mode == 2:
            count = reader.read(9)
            for _ in range(count // 2):
                first, second = divmod(reader.read(11), len(ALPHANUMERIC))
                if first >= len(ALPHANUMERIC):
                    raise ValueError("Некоректна пара символів у QR-коді.")
                parts.append(ALPHANUMERIC[first] + ALPHANUMERIC[second])
            if count % 2:
                last = reader.read(6)
                if last >= len(ALPHANUMERIC):
                    raise ValueError("Некоректний символ у QR-коді.")
                parts.append(ALPHANUMERIC[last])
        elif mode == 7:
            encoding = _read_eci(reader)
        else:
            raise ValueError(f"Непідтримуваний режим QR-коду {mode:04b}.")
    return "".join(parts)


def _validate(qrcode: Sequence[Sequence[int]]) -> None:
    if (
        len(qrcode) != SIZE
        or any(len(row) != SIZE for row in qrcode)
        or any(type(bit) is not int or bit not in (0, 1) for row in qrcode for bit in row)
    ):
        raise ValueError("Потрібна матриця 21 × 21 із цілих чисел 0 та 1.")


def decode_qr(qrcode: Sequence[Sequence[int]]) -> str:
    #Декодує стандартну матрицю версії 1 за її службовими бітами.
    _validate(qrcode)
    mask_number, data_codewords = _read_format(qrcode)
    # У версії 1 байти корекції йдуть після всіх байтів даних.
    bits = list(islice(_data_bits(qrcode, MASKS[mask_number]), data_codewords * 8))
    return _decode_data(_BitReader(bits))


def scanner(qrcode: Sequence[Sequence[int]]) -> str:
    #Декодує один байтовий сегмент за правилами задачі Codewars.
    _validate(qrcode)
    reader = _BitReader(list(islice(_data_bits(qrcode, MASKS[0]), 76)))
    reader.read(4)
    count = reader.read(8)
    return bytes(reader.read(8) for _ in range(count)).decode("iso-8859-1")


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
        epilog=(
            "Приклад запуску\n"
            "  python main.py matrix.json\n"
            "  python main.py --kata matrix.json"
        ),
    )
    parser.add_argument(
        "matrix", type=Path, metavar="МАТРИЦЯ", help="JSON-файл із матрицею 21 × 21"
    )
    parser.add_argument(
        "--kata", action="store_true", help="декодувати за правилами задачі Codewars"
    )
    args = parser.parse_args()
    try:
        matrix = json.loads(args.matrix.read_text(encoding="utf-8-sig"))
        decode = scanner if args.kata else decode_qr
        print(decode(matrix))
    except (OSError, TypeError, ValueError) as error:
        parser.exit(1, f"Помилка: {error}\n")


if __name__ == "__main__":
    configure_output()
    main()
