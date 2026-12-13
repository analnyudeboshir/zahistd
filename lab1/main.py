import argparse
import json
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, List, Tuple


try:
    from PIL import Image, PngImagePlugin, UnidentifiedImageError
except ImportError:
    Image = None


STATE_COUNT = 65535
FEEDBACK_MASK = 0xB400  # Маска 16-бітного LFSR Галуа зі зсувом праворуч.
PNG_FIELD = "lfsr-scramble-v1"


def swap_table(block_count: int, seed: int) -> List[int]:
    #Визначає партнера для обміну на кожній позиції.
    if not 1 <= seed <= STATE_COUNT:
        raise ValueError("Значення --seed має бути від 1 до 65535.")
    if not 1 <= block_count <= STATE_COUNT:
        raise ValueError("Кількість блоків має бути від 1 до 65535.")

    # Відкидаємо залишок діапазону, щоб кожному індексу відповідала однакова кількість станів.
    limit = STATE_COUNT - STATE_COUNT % block_count
    state = seed
    partners = []
    while len(partners) < block_count:
        low_bit = state & 1
        state >>= 1
        if low_bit:
            state ^= FEEDBACK_MASK
        value = state - 1
        if value < limit:
            partners.append(value % block_count)
    return partners


def rearrange(
    image: "Image.Image", cols: int, rows: int, seed: int, reverse: bool = False
) -> "Image.Image":
    partners = swap_table(cols * rows, seed)
    block_width = image.width // cols
    block_height = image.height // rows

    positions = []
    for row in range(rows):
        for col in range(cols):
            positions.append((col * block_width, row * block_height))

    # Для дешифрування повторюємо ті самі обміни, починаючи з останнього.
    indices = range(len(partners))
    order = list(indices)
    if reverse:
        indices = reversed(indices)
    for index in indices:
        partner = partners[index]
        order[index], order[partner] = order[partner], order[index]

    result = Image.new(image.mode, image.size)
    for destination, source in enumerate(order):
        x, y = positions[source]
        block = image.crop((x, y, x + block_width, y + block_height))
        result.paste(block, positions[destination])
    return result


def padded_size(width: int, height: int, cols: int, rows: int) -> Tuple[int, int]:
    extra_width = (cols - width % cols) % cols
    extra_height = (rows - height % rows) % rows
    return width + extra_width, height + extra_height


def encrypt(
    image: "Image.Image", cols: int, rows: int, seed: int
) -> Tuple["Image.Image", "PngImagePlugin.PngInfo"]:
    if not (1 <= cols <= image.width and 1 <= rows <= image.height):
        raise ValueError(
            "Розміри сітки мають бути додатними й не перевищувати розміри зображення."
        )

    width, height = image.size
    # Доповнюємо краї, щоб усі блоки мали однакові розміри.
    canvas = Image.new(image.mode, padded_size(width, height, cols, rows))
    canvas.paste(image, (0, 0))
    result = rearrange(canvas, cols, rows, seed)
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text(PNG_FIELD, json.dumps([width, height, cols, rows]))
    return result, metadata


def decrypt(image: "Image.Image", seed: int) -> "Image.Image":
    try:
        dimensions = json.loads(image.info[PNG_FIELD])
    except (KeyError, ValueError):
        raise ValueError("Потрібен PNG із метаданими сітки, створений командою encrypt.")
    if (
        not isinstance(dimensions, list)
        or len(dimensions) != 4
        or any(type(value) is not int or value < 1 for value in dimensions)
    ):
        raise ValueError("Некоректні метадані сітки.")
    width, height, cols, rows = dimensions
    if (
        cols > width
        or rows > height
        or image.size != padded_size(width, height, cols, rows)
    ):
        raise ValueError("Метадані сітки не відповідають розмірам зображення.")
    restored = rearrange(image, cols, rows, seed, reverse=True)
    return restored.crop((0, 0, width, height))


def load_frame(path: Path) -> "Image.Image":
    with Image.open(path) as image:
        has_alpha = "A" in image.getbands() or "transparency" in image.info
        return image.convert("RGBA" if has_alpha else "RGB")


def load_restored_frame(path: Path, seed: int) -> "Image.Image":
    with Image.open(path) as image:
        return decrypt(image, seed)


def configure_output() -> None:
    """Записує український текст у UTF-8 при перенаправленні виводу."""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if not stream.isatty():
            output = open(
                stream.fileno(), "w", encoding="utf-8", buffering=1, closefd=False
            )
            setattr(sys, name, output)


@contextmanager
def report_image_errors(parser: argparse.ArgumentParser) -> Iterator[None]:
    if Image is None:
        parser.exit(2, "Помилка: установіть Pillow командою python -m pip install Pillow.\n")

    try:
        yield
    except ValueError as error:
        parser.exit(2, f"Помилка: {error}\n")
    except FileNotFoundError as error:
        parser.exit(2, f"Помилка: файл або папку не знайдено: {error.filename}\n")
    except PermissionError as error:
        parser.exit(2, f"Помилка: немає доступу до файлу або папки: {error.filename}\n")
    except UnidentifiedImageError:
        parser.exit(2, "Помилка: формат зображення невідомий або файл пошкоджений.\n")
    except Image.DecompressionBombError:
        parser.exit(2, "Помилка: зображення завелике для обробки.\n")
    except OSError:
        parser.exit(2, "Помилка: не вдалося прочитати, обробити або зберегти зображення.\n")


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
    encrypt_example = "python main.py encrypt photo.jpg encrypted.png --seed 44257"
    decrypt_example = "python main.py decrypt encrypted.png restored.png --seed 44257"
    parser = UkrainianArgumentParser(
        description="Перестановка блоків статичного кадру за допомогою LFSR.",
        epilog=(
            "Аргументи команд\n"
            "  ВХІДНИЙ_ФАЙЛ   зображення або PNG, створений командою encrypt\n"
            "  ВИХІДНИЙ_ФАЙЛ  шлях до вихідного PNG\n"
            "  --seed ЧИСЛО   однаковий початковий стан від 1 до 65535 для обох команд\n"
            "  --cols ЧИСЛО   кількість стовпців для encrypt (типово 4)\n"
            "  --rows ЧИСЛО   кількість рядків для encrypt (типово 3)\n\n"
            f"Приклад запуску\n  {encrypt_example}\n  {decrypt_example}"
        ),
    )
    commands = parser.add_subparsers(
        dest="command", metavar="{encrypt,decrypt}", help="виберіть операцію"
    )
    commands.required = True

    command_details = (
        ("encrypt", "переставити блоки зображення", "зображення JPG або PNG", encrypt_example),
        ("decrypt", "відновити порядок блоків", "PNG, створений командою encrypt", decrypt_example),
    )
    for name, description, input_help, example in command_details:
        command = commands.add_parser(
            name,
            help=description,
            description=description.capitalize() + ".",
            epilog=f"Приклад запуску\n  {example}",
        )
        command.add_argument("input", type=Path, metavar="ВХІДНИЙ_ФАЙЛ", help=input_help)
        command.add_argument(
            "output", type=Path, metavar="ВИХІДНИЙ_ФАЙЛ", help="шлях до вихідного PNG"
        )
        command.add_argument(
            "--seed", type=int, required=True, metavar="ЧИСЛО", help="початковий стан від 1 до 65535"
        )
        if name == "encrypt":
            command.add_argument(
                "--cols", type=int, default=4, metavar="ЧИСЛО", help="кількість стовпців (типово 4)"
            )
            command.add_argument(
                "--rows", type=int, default=3, metavar="ЧИСЛО", help="кількість рядків (типово 3)"
            )

    args = parser.parse_args()
    with report_image_errors(parser):
        if args.output.suffix.lower() != ".png":
            raise ValueError("Вихідний файл повинен мати розширення .png.")
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Вкажіть різні шляхи для вхідного й вихідного файлів.")

        if args.command == "encrypt":
            frame = load_frame(args.input)
            shuffled, metadata = encrypt(frame, args.cols, args.rows, args.seed)
            shuffled.save(args.output, pnginfo=metadata)
        else:
            restored = load_restored_frame(args.input, args.seed)
            restored.save(args.output)


if __name__ == "__main__":
    configure_output()
    main()
