#Демонстрація частотного аналізу шифру Цезаря.

from main import configure_output, decrypt, find_shift


CIPHERTEXT = (
    "Cqn vdbndv xynwb jc 10:30. Yunjbn tnny hxda crltnc, "
    "jwm vnnc cqn anbc xo cqn paxdy wnja cqn nwcajwln."
)


def main() -> None:
    shift = find_shift(CIPHERTEXT)

    print("Частотний аналіз")
    print(f"  {'Шифротекст':<22}  {CIPHERTEXT}")
    print(f"  {'Знайдений зсув':<22}  {shift}")

    print("\nДешифрування")
    print(f"  {'Відновлений текст':<22}  {decrypt(CIPHERTEXT, shift)}")


if __name__ == "__main__":
    configure_output()
    main()
