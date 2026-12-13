#Демонстрація перестановки блоків і відновлення зображення.

import argparse
from pathlib import Path

from main import configure_output, encrypt, load_frame, load_restored_frame, report_image_errors


def run_demo(input_path: Path, directory: Path, seed: int) -> None:
    original_path = directory / "original.png"
    encrypted_path = directory / "encrypted.png"
    decrypted_path = directory / "decrypted.png"
    if input_path.resolve() in {
        original_path.resolve(),
        encrypted_path.resolve(),
        decrypted_path.resolve(),
    }:
        raise ValueError("Виберіть іншу папку для результатів, щоб зберегти вхідний файл.")

    original = load_frame(input_path)
    cols, rows = 4, 3
    shuffled, metadata = encrypt(original, cols, rows, seed)
    directory.mkdir(parents=True, exist_ok=True)
    original.save(original_path)
    shuffled.save(encrypted_path, pnginfo=metadata)
    restored = load_restored_frame(encrypted_path, seed)
    restored.save(decrypted_path)
    if original.tobytes() != restored.tobytes():
        raise ValueError("Пікселі відновленого кадру відрізняються від вхідного.")

    print("Перестановка блоків")
    print(f"  {'Початковий кадр':<22}  {original_path}")
    print(f"  {'Початковий стан':<22}  {seed}")
    print(f"  {'Сітка блоків':<22}  {cols} × {rows}")
    print(f"  {'Перемішаний кадр':<22}  {encrypted_path}")

    print("\nВідновлення кадру")
    print(f"  {'Відновлений кадр':<22}  {decrypted_path}")
    print(f"  {'Піксельна перевірка':<22}  Кадри збігаються")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", metavar="вхідний_файл", help="шлях до зображення")
    parser.add_argument("directory", type=Path, nargs="?", metavar="папка_результатів")
    parser.add_argument("--seed", type=int, default=44257, metavar="ЧИСЛО")
    args = parser.parse_args()

    input_path = args.input or Path(__file__).resolve().parent / "demo" / "original.png"
    directory = args.directory or Path("demo_results" if args.input is None else "demo")
    with report_image_errors(parser):
        run_demo(input_path, directory, args.seed)


if __name__ == "__main__":
    configure_output()
    main()
