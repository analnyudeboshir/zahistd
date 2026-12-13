#Покрокова демонстрація завадостійкого кодування.

import argparse

from main import ENCODED_BYTE_LENGTH, REPETITIONS, configure_output, decode, encode


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", default="hey", help="непорожній текст ASCII")
    args = parser.parse_args()
    if not args.text:
        parser.error("Для демонстрації введіть хоча б один символ.")

    try:
        encoded = encode(args.text)
    except UnicodeEncodeError:
        parser.error("Введіть текст із символів ASCII.")

    received = list(encoded)
    flipped_positions = (0, 4, 8)
    for index in flipped_positions:
        received[index] = "1" if received[index] == "0" else "0"
    damaged = "".join(received)

    byte_starts = range(0, len(encoded), ENCODED_BYTE_LENGTH)
    original_bits = " ".join(format(ord(char), "08b") for char in args.text)
    encoded_bytes = " ".join(
        encoded[start : start + ENCODED_BYTE_LENGTH] for start in byte_starts
    )
    damaged_bytes = " ".join(
        damaged[start : start + ENCODED_BYTE_LENGTH] for start in byte_starts
    )

    print("Кодування")
    print(f"  {'Початковий текст':<22}  {args.text}")
    print(f"  {'Байти ASCII':<22}  {original_bits}")
    print(f"  {'Кодовані блоки':<22}  {encoded_bytes}")

    print("\nДекодування")
    print(f"  {'Отримані блоки':<22}  {damaged_bytes}")
    print("  Голосування у спотворених трійках")
    for index in flipped_positions:
        start = index - index % REPETITIONS
        number = start // REPETITIONS + 1
        original_triple = encoded[start : start + REPETITIONS]
        triple = damaged[start : start + REPETITIONS]
        recovered = "1" if triple.count("1") >= 2 else "0"
        label = f"Трійка {number}"
        print(f"    {label:<20}  {original_triple} → {triple} → {recovered}")
    print(f"  {'Відновлений текст':<22}  {decode(damaged)}")


if __name__ == "__main__":
    configure_output()
    main()
