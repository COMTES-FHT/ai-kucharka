from pathlib import Path
import re


SOURCE_DIR = Path(
    r"C:\Users\pmencl\OneDrive - COMTES FHT a.s\Plocha\CPF\ZAK2602031"
)

# Word protokol začínající APR + číslice
PROTOCOL_PATTERN = re.compile(
    r"^APR\d+.*\.docx$",
    re.IGNORECASE,
)


def main():

    if not SOURCE_DIR.exists():
        print("CHYBA: Složka neexistuje:")
        print(SOURCE_DIR)
        return

    folders = sorted(
        folder
        for folder in SOURCE_DIR.iterdir()
        if folder.is_dir()
    )

    with_protocol = []
    without_protocol = []

    for folder in folders:

        protocols = sorted(
            file
            for file in folder.rglob("*.docx")
            if PROTOCOL_PATTERN.match(file.name)
        )

        if protocols:
            with_protocol.append(
                (folder, protocols)
            )
        else:
            without_protocol.append(
                folder
            )

    print()
    print("=" * 70)
    print(" KONTROLA CPF SLOZEK")
    print("=" * 70)

    print(f"Celkem slozek        : {len(folders)}")
    print(f"S protokolem         : {len(with_protocol)}")
    print(f"Bez protokolu        : {len(without_protocol)}")

    print()

    # --------------------------------------------------------
    # SLOZKY S PROTOKOLEM
    # --------------------------------------------------------

    print("=" * 70)
    print(" SLOZKY S PROTOKOLEM")
    print("=" * 70)

    for folder, protocols in with_protocol:

        print(
            f"OK  {folder.name} "
            f"({len(protocols)} variant)"
        )

        for protocol in protocols:
            print(
                f"      {protocol.name}"
            )

    # --------------------------------------------------------
    # PRAZDNE / BEZ PROTOKOLU
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print(" SLOZKY BEZ WORD PROTOKOLU")
    print("=" * 70)

    if without_protocol:

        for folder in without_protocol:
            print(
                f"CHYBI  {folder.name}"
            )

    else:
        print("Žádná. Všechny složky mají protokol. ✅")

    # --------------------------------------------------------
    # FINÁLNÍ KONTROLA
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print(" VYSLEDEK")
    print("=" * 70)

    print(
        f"Unikatnich zakazek s protokolem: "
        f"{len(with_protocol)}"
    )

    print(
        f"Zakazek bez protokolu          : "
        f"{len(without_protocol)}"
    )

    print("=" * 70)

    if len(with_protocol) == 106:
        print()
        print("SEDÍ! Máš přesně 106 unikátních zakázek s protokolem. ✅")


if __name__ == "__main__":
    main()