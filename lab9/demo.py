#Покрокова демонстрація шифрування та розшифрування AES-CTR.

import argparse
import base64
from secrets import token_bytes

from main import (
    COUNTER_SIZE,
    NONCE_SIZE,
    PYCRYPTODOME_ERROR,
    _ctr_steps,
    configure_output,
    decrypt,
    encrypt,
)


def show_steps(data: bytes, key: bytes, nonce: bytes) -> None:
    for counter_block, keystream, block, result in _ctr_steps(data, key, nonce):
        counter = int.from_bytes(counter_block[-COUNTER_SIZE:], "big")
        print(f"  Лічильник {counter} ({len(block)} байт даних)")
        print(f"    {'Блок лічильника':<20}  {counter_block.hex()}")
        print(f"    {'Байти потоку AES':<20}  {keystream.hex()}")
        print(f"    {'Вхідні байти':<20}  {block.hex()}")
        print(f"    {'Результат XOR':<20}  {result.hex()}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "message",
        nargs="?",
        default="Привіт, AES-CTR!",
        help="повідомлення для шифрування",
    )
    message = parser.parse_args().message
    data = message.encode("utf-8")
    key = token_bytes(32)
    try:
        payload = encrypt(data, key)
    except ImportError:
        parser.exit(2, f"Помилка: {PYCRYPTODOME_ERROR}\n")
    nonce, ciphertext = payload[:NONCE_SIZE], payload[NONCE_SIZE:]

    print("Шифрування")
    print(f"  {'Початковий текст':<22}  {message!r}")
    print(f"  {'Nonce':<22}  {nonce.hex()}")
    show_steps(data, key, nonce)
    print(f"  {'Пакет Base64':<22}  {base64.b64encode(payload).decode('ascii')}")

    print("\nДешифрування")
    show_steps(ciphertext, key, nonce)
    restored = decrypt(payload, key).decode("utf-8")
    print(f"  {'Відновлений текст':<22}  {restored!r}")


if __name__ == "__main__":
    configure_output()
    main()
