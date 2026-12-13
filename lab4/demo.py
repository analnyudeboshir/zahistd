#Покрокова демонстрація відновлення повідомлення за допомогою XOR.

import argparse

from main import configure_output, recover_message


EXAMPLE = (
    "391813c092a2d5ac9acb705dfe41be3df08de67d1145cbcc3f",
    "03adeae2c8c2f2336c8a8d312733c2456e76e0b2d9068adc3f",
    "72d0954e354045f09461dc4c911d0b58ff8963efb12c34303f",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "messages", nargs="*", metavar="HEX", help="три шифротексти у форматі HEX"
    )
    args = parser.parse_args()
    if args.messages and len(args.messages) != 3:
        parser.error("Передайте три шифротексти або запустіть демо без аргументів.")

    try:
        message1, message2, message3 = map(bytes.fromhex, args.messages or EXAMPLE)
    except ValueError:
        parser.error("Кожен шифротекст має складатися з пар шістнадцяткових цифр.")

    try:
        plaintext = recover_message(message1, message2, message3)
        decoded = plaintext.decode("ascii")
    except UnicodeDecodeError:
        parser.error("Відновлене повідомлення має бути в ASCII.")
    except ValueError as error:
        parser.error(str(error))

    print("Побайтовий XOR (HEX)")
    print("  M1 ^ M2 = K2   K2 ^ M3 = M    ASCII")
    for first, second, third, plain_byte in zip(message1, message2, message3, plaintext):
        intermediate = first ^ second
        print(
            f"  {first:02X} ^ {second:02X} = {intermediate:02X}   "
            f"{intermediate:02X} ^ {third:02X} = {plain_byte:02X}   {chr(plain_byte)!r}"
        )

    print("\nДешифрування")
    print(f"  {'Відновлений текст':<22}  {decoded}")


if __name__ == "__main__":
    configure_output()
    main()
