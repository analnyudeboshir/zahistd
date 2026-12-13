#Покрокове декодування QR-коду зі словом Warrior.

from itertools import islice

from main import MASKS, _BitReader, _data_bits, configure_output, scanner


# Стандартна матриця з текстом Warrior, рівнем H і маскою 0.
WARRIOR = (
    "111111101011001111111",
    "100000100010001000001",
    "101110100100001011101",
    "101110101000101011101",
    "101110100010101011101",
    "100000100111101000001",
    "111111101010101111111",
    "000000000111100000000",
    "001011101011110001001",
    "101111011001001101011",
    "101010111011111011111",
    "100110000010110110001",
    "010000110001110011011",
    "000000001111111011000",
    "111111100110110110011",
    "100000101000010010001",
    "101110101111111101011",
    "101110100011111111010",
    "101110101110101110001",
    "100000100110001000010",
    "111111100101111000011",
)


def main() -> None:
    matrix = [[int(bit) for bit in row] for row in WARRIOR]
    print("Матриця QR-коду версії 1 (21 × 21)")
    for row in WARRIOR:
        modules = "".join("██" if bit == "1" else "  " for bit in row)
        print(f"  {modules}")

    masked = list(islice(_data_bits(matrix, lambda row, col: False), 12))
    bits = list(islice(_data_bits(matrix, MASKS[0]), 76))
    reader = _BitReader(bits)
    mode = reader.read(4)
    length = reader.read(8)
    print("\nЧитання модулів і зняття маски")
    print(f"  {'Порядок читання':<22}  Пари стовпців із нижнього правого кута")
    print(f"  {'Перші 12 бітів':<22}  {''.join(map(str, masked))}")
    print(f"  {'Умова інверсії':<22}  (рядок + стовпець) % 2 == 0")
    print(f"  {'Після зняття маски':<22}  {''.join(map(str, bits[:12]))}")

    print("\nДекодування")
    print(f"  {'Режим':<22}  {mode:04b} (байтовий)")
    print(f"  {'Довжина':<22}  {length:08b} ({length} байтів)")
    print("  Біти      HEX   Символ")
    for _ in range(length):
        byte = reader.read(8)
        print(f"  {byte:08b}  0x{byte:02X}  {chr(byte)}")
    print(f"  {'Відновлений текст':<22}  {scanner(matrix)}")


if __name__ == "__main__":
    configure_output()
    main()
