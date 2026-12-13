#Шифрування та розшифрування в режимі AES-CTR.

import argparse
import sys
from pathlib import Path
from secrets import token_bytes
from typing import Iterator, Tuple

NONCE_SIZE = 12
COUNTER_SIZE = 16 - NONCE_SIZE
PYCRYPTODOME_ERROR = (
    "PyCryptodome недоступний. У Python 3.12 виконайте команду "
    "python -m pip install pycryptodome."
)


def encrypt(data: bytes, key: bytes) -> bytes:
    #Повертає пакет із nonce та шифротексту.
    nonce = token_bytes(NONCE_SIZE)
    return nonce + _apply_ctr(data, key, nonce)


def decrypt(payload: bytes, key: bytes) -> bytes:
    #Відновлює повідомлення з пакета, створеного функцією encrypt.
    if len(payload) < NONCE_SIZE:
        raise ValueError("У пакеті відсутній повний nonce.")
    nonce = payload[:NONCE_SIZE]
    return _apply_ctr(payload[NONCE_SIZE:], key, nonce)


def _apply_ctr(data: bytes, key: bytes, nonce: bytes) -> bytes:
    output = bytearray()
    for _, _, _, result in _ctr_steps(data, key, nonce):
        output.extend(result)
    return bytes(output)


def _ctr_steps(
    data: bytes, key: bytes, nonce: bytes
) -> Iterator[Tuple[bytes, bytes, bytes, bytes]]:
    #Видає блок лічильника, потік, вхідні байти та результат XOR.
    from Crypto.Cipher import AES

    # Виклик AES у режимі ECB застосовується до блоків лічильника.
    aes = AES.new(key, AES.MODE_ECB)
    for counter, offset in enumerate(range(0, len(data), AES.block_size)):
        counter_block = nonce + counter.to_bytes(COUNTER_SIZE, "big")
        block = data[offset : offset + AES.block_size]
        keystream = aes.encrypt(counter_block)[: len(block)]
        result = bytes(value ^ mask for value, mask in zip(block, keystream))
        yield counter_block, keystream, block, result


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
        description="Шифрування та дешифрування файлів AES-CTR.",
        epilog=(
            "Приклад запуску\n"
            "  python main.py encrypt message.txt encrypted.bin --key-file key.bin\n"
            "  python main.py decrypt encrypted.bin restored.txt --key-file key.bin"
        ),
    )
    operations = {"encrypt": encrypt, "decrypt": decrypt}
    parser.add_argument(
        "operation", choices=operations, help="encrypt для шифрування, decrypt для дешифрування"
    )
    parser.add_argument(
        "input", type=Path, metavar="ВХІДНИЙ_ФАЙЛ", help="шлях до початкового або зашифрованого файлу"
    )
    parser.add_argument(
        "output", type=Path, metavar="ВИХІДНИЙ_ФАЙЛ", help="шлях до нового файлу результату"
    )
    parser.add_argument(
        "--key-file", type=Path, metavar="ФАЙЛ", required=True,
        help="файл із ключем на 16, 24 або 32 байти",
    )
    args = parser.parse_args()

    try:
        key = args.key_file.read_bytes()
        if len(key) not in (16, 24, 32):
            raise ValueError("Файл ключа має містити рівно 16, 24 або 32 байти.")
        result = operations[args.operation](args.input.read_bytes(), key)
        output = args.output.open("xb")
        try:
            with output:
                output.write(result)
        except (OSError, KeyboardInterrupt):
            args.output.unlink()
            raise
    except ImportError:
        parser.exit(2, f"Помилка: {PYCRYPTODOME_ERROR}\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Помилка: {error}\n")


if __name__ == "__main__":
    configure_output()
    main()
