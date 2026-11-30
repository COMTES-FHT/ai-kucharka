from pathlib import Path
import re
import shutil


# ============================================================
# NASTAVENI CEST
# ============================================================

INPUT_DIR = Path(
    r"C:\Users\pmencl\Repository\ai-kucharka\results\cpf"
)

OUTPUT_DIR = Path(
    r"C:\Users\pmencl\OneDrive - COMTES FHT a.s\Plocha\Python crawler\Projekt\Test\Input_JSONs\2026"
)


# ============================================================
# PRIORITA JAZYKU
# ============================================================

LANGUAGE_PRIORITY = {
    "EN": 1,
    "CZ": 2,
    "DE": 3,
}


# ============================================================
# ROZPOZNANI SOUBORU
# ============================================================

# Ocekavany format napr.:
#
# 78_26_C_EN.json
# 78_26_C_CZ.json
# 78_26_C_DE.json
#
# Zaklad zakazky = 78_26_C
# Jazyk        = EN / CZ / DE

FILE_PATTERN = re.compile(
    r"^(?P<order>.+)_(?P<language>EN|CZ|DE)\.json$",
    re.IGNORECASE,
)


# ============================================================
# MAIN
# ============================================================

def main():

    print()
    print("=" * 70)
    print(" CPF JSON LANGUAGE SELECTOR")
    print("=" * 70)

    print(f"Vstup  : {INPUT_DIR}")
    print(f"Vystup : {OUTPUT_DIR}")
    print()

    # --------------------------------------------------------
    # Kontrola vstupu
    # --------------------------------------------------------

    if not INPUT_DIR.exists():

        print("CHYBA: Vstupni slozka neexistuje:")
        print(INPUT_DIR)

        return

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Nacteni JSON souboru
    # --------------------------------------------------------

    json_files = sorted(
        INPUT_DIR.rglob("*.json")
    )

    orders = {}

    ignored = []

    for json_file in json_files:

        match = FILE_PATTERN.match(
            json_file.name
        )

        if not match:

            ignored.append(
                json_file
            )

            continue

        order = match.group(
            "order"
        )

        language = match.group(
            "language"
        ).upper()

        orders.setdefault(
            order,
            []
        ).append(
            {
                "path": json_file,
                "language": language,
            }
        )

    # --------------------------------------------------------
    # Vyber nejlepsi varianty
    # --------------------------------------------------------

    selected = []

    for order, variants in sorted(
        orders.items()
    ):

        variants.sort(
            key=lambda item: LANGUAGE_PRIORITY[
                item["language"]
            ]
        )

        selected_variant = variants[0]

        selected.append(
            selected_variant
        )

        available = ", ".join(
            item["language"]
            for item in variants
        )

        print(
            f"{order}"
            f" | dostupne: {available}"
            f" | vybrano: {selected_variant['language']}"
        )

    # --------------------------------------------------------
    # Kopirovani
    # --------------------------------------------------------

    print()
    print("-" * 70)
    print("KOPIROVANI")
    print("-" * 70)
    print()

    copied = 0
    overwritten = 0

    for item in selected:

        source = item["path"]

        destination = (
            OUTPUT_DIR
            /
            source.name
        )

        if destination.exists():

            print(
                f"REPLACE  {source.name}"
            )

            overwritten += 1

        else:

            print(
                f"OK       {source.name}"
            )

        shutil.copy2(
            source,
            destination,
        )

        copied += 1

    # ========================================================
    # SHRNUTI
    # ========================================================

    print()
    print("=" * 70)
    print("HOTOVO")
    print("=" * 70)

    print(
        f"Nalezeno JSONu       : {len(json_files)}"
    )

    print(
        f"Unikatnich zakazek   : {len(orders)}"
    )

    print(
        f"Vybrano / zkopirovano: {copied}"
    )

    print(
        f"Prepsano ve vystupu  : {overwritten}"
    )

    print(
        f"Ignorovano           : {len(ignored)}"
    )

    print()

    print(
        "Priorita: EN > CZ > DE"
    )

    print()

    print(
        f"Vysledne JSONy jsou zde:"
    )

    print(
        OUTPUT_DIR
    )

    # --------------------------------------------------------
    # Ignorovane soubory
    # --------------------------------------------------------

    if ignored:

        print()
        print(
            "Soubory neodpovidajici vzoru:"
        )

        for file in ignored:

            print(
                f"  ! {file.name}"
            )


if __name__ == "__main__":
    main()