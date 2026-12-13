#Покрокова демонстрація методу малих і великих кроків.

from math import sqrt

from main import configure_output, discrete_log


def main() -> None:
    # Приклад із задачі Discrete Log Problem на CodinGame.
    g, h, q = 654, 4547, 11087
    step = int(sqrt(q - 2)) + 1
    exponent = discrete_log(g, h, q)
    block, tail = divmod(exponent, step)
    inverse_step = pow(g, q - 1 - step, q)

    print("Вхідні дані")
    print(f"  {'Рівняння':<22}  {g}^X mod {q} = {h}")
    print(f"  {'Розмір блока m':<22}  {step}")
    print(f"  {'Форма показника':<22}  X = i × m + j")

    print("\nМалі кроки")
    print("  Перші чотири записи таблиці G^j mod Q")
    for j in range(4):
        label = f"j = {j}"
        print(f"    {label:<20}  {pow(g, j, q)}")

    print("\nВеликі кроки")
    print(f"  {'Множник G^(-m) mod Q':<22}  {inverse_step}")
    for i in range(block + 1):
        residue = h * pow(inverse_step, i, q) % q
        label = f"i = {i}"
        print(f"  {label:<22}  H × G^(-i × m) mod Q = {residue}")

    print("\nРезультат пошуку")
    print(f"  {'Збіг у таблиці':<22}  j = {tail}, G^j mod Q = {pow(g, tail, q)}")
    print(f"  {'Знайдений показник':<22}  X = {block} × {step} + {tail} = {exponent}")
    print(f"  {'Перевірка':<22}  {g}^{exponent} mod {q} = {pow(g, exponent, q)}")


if __name__ == "__main__":
    configure_output()
    main()
