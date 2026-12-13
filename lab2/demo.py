#Покрокова демонстрація шифрування та дешифрування Енігмою.

import argparse

from main import (
    ALPHABET,
    ALPHABET_SIZE,
    apply_rotor,
    caesar_shift,
    configure_output,
    decode,
    encode,
)

# Таблиці підстановки з прикладу в умові CodinGame.
ROTORS = (
    "BDFHJLCPRTXVZNYEIWGAKMUSQO",
    "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    "EKMFLGDQVZNTOWYHXUSPAIBRCJ",
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Демонстрація шифрування Енігмою")
    parser.add_argument(
        "message", nargs="?", default="AAA", help="повідомлення з літер A–Z"
    )
    parser.add_argument(
        "--shift", type=int, default=4, help="початковий зсув від 0 до 25"
    )
    args = parser.parse_args()

    message = args.message
    if not 1 <= len(message) < 50 or any(letter not in ALPHABET for letter in message):
        parser.error("повідомлення має містити від 1 до 49 великих літер A–Z")
    if not 0 <= args.shift < ALPHABET_SIZE:
        parser.error("початковий зсув має бути від 0 до 25")

    print("Шифрування")
    print(f"  Початковий текст     {message}")
    print(f"  Початковий зсув      {args.shift}")
    current = caesar_shift(message, args.shift, direction=1)
    print(f"  Після зсуву Цезаря   {current}")
    for number, rotor in enumerate(ROTORS, start=1):
        current = apply_rotor(current, rotor)
        print(f"  Після ротора {number}       {current}")

    encrypted = encode(message, args.shift, ROTORS)
    print(f"  Шифротекст           {encrypted}")

    print("\nДешифрування")
    current = encrypted
    for number, rotor in zip(range(len(ROTORS), 0, -1), reversed(ROTORS)):
        current = apply_rotor(current, rotor, inverse=True)
        print(f"  Після ротора {number}       {current}")

    restored = decode(encrypted, args.shift, ROTORS)
    print(f"  Після зворотного зсуву   {restored}")


if __name__ == "__main__":
    configure_output()
    main()
