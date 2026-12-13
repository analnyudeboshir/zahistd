#Покрокова демонстрація пошуку п’ятизначного PIN.

from hashlib import md5

from main import UkrainianArgumentParser, configure_output, crack


def main() -> None:
    parser = UkrainianArgumentParser(
        description=__doc__, epilog="Приклад запуску\n  python demo.py"
    )
    parser.parse_args()

    target_hash = "86aa400b65433b608a9db30070ec60cd"
    print("Перебір PIN-коду")
    print(f"  {'Заданий MD5-хеш':<22}  {target_hash}")
    print("  Перші три кандидати")
    for pin in ("00000", "00001", "00002"):
        candidate_hash = md5(pin.encode("ascii")).hexdigest()
        print(f"    {pin:<20}  {candidate_hash}")

    print("    ...")
    found_pin = crack(target_hash)
    if found_pin is None:
        raise SystemExit("Збігу серед п’ятизначних PIN не знайдено.")

    found_hash = md5(found_pin.encode("ascii")).hexdigest()
    print("\nРезультат пошуку")
    print(f"  {'Знайдений PIN':<22}  {found_pin}")
    print(f"  {'MD5-хеш':<22}  {found_hash}")


if __name__ == "__main__":
    configure_output()
    main()
