from pathlib import Path
import re
import shutil


# ============================================================
# NASTAVENI CEST
# ============================================================

SOURCE_DIR = Path(
    r"C:\Users\pmencl\OneDrive - COMTES FHT a.s\Plocha\CPF\2024"
)

OUTPUT_DIR = Path(
    r"C:\Users\pmencl\OneDrive - COMTES FHT a.s\Plocha\Python crawler\Projekt\Test\pdfk ze složek\2024"
)


# ============================================================
# FILTR PDF
# ============================================================

# Bere pouze PDF soubory začínající:
#
# APR...
# PROT...
#
# Například:
#
# APR2603040_CPF_CZ.pdf
# APR2603040_CPF_EN.pdf
# APR2607023_CPF_DE.pdf
# APR2606038_CPF_DE_Tony.pdf
# APR2603013_CPF_EN bez DNV.pdf
#
# PROT123456.pdf
# PROT_123456_EN.pdf
# PROTOKOL_123456.pdf

PDF_PATTERN = re.compile(
    r"^(APR\d+|PROT)",
    re.IGNORECASE,
)


# ============================================================
# MAIN
# ============================================================

def main():

    print()
    print("=" * 70)
    print(" APR / PROT PDF COLLECTOR")
    print("=" * 70)

    print(f"Zdroj  : {SOURCE_DIR}")
    print(f"Výstup : {OUTPUT_DIR}")
    print()

    # --------------------------------------------------------
    # Kontrola zdrojové složky
    # --------------------------------------------------------

    if not SOURCE_DIR.exists():

        print("CHYBA: Zdrojová složka neexistuje:")
        print(SOURCE_DIR)

        return

    # --------------------------------------------------------
    # Vytvoření výstupní složky
    # --------------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Hledání PDF ve všech podsložkách
    # --------------------------------------------------------

    all_pdf_files = sorted(
        SOURCE_DIR.rglob("*.pdf")
    )

    pdf_files = [
        pdf
        for pdf in all_pdf_files
        if PDF_PATTERN.match(pdf.name)
    ]

    ignored_files = [
        pdf
        for pdf in all_pdf_files
        if not PDF_PATTERN.match(pdf.name)
    ]

    # --------------------------------------------------------
    # Statistiky před kopírováním
    # --------------------------------------------------------

    apr_files = [
        pdf
        for pdf in pdf_files
        if pdf.name.upper().startswith("APR")
    ]

    prot_files = [
        pdf
        for pdf in pdf_files
        if pdf.name.upper().startswith("PROT")
    ]

    print(
        f"Celkem nalezeno PDF : {len(all_pdf_files)}"
    )

    print(
        f"APR protokoly       : {len(apr_files)}"
    )

    print(
        f"PROT protokoly      : {len(prot_files)}"
    )

    print(
        f"Vybrano celkem      : {len(pdf_files)}"
    )

    print(
        f"Ignorovano          : {len(ignored_files)}"
    )

    print()

    # --------------------------------------------------------
    # Kopírování
    # --------------------------------------------------------

    copied = 0
    skipped = 0
    conflicts = 0

    for pdf in pdf_files:

        destination = (
            OUTPUT_DIR
            /
            pdf.name
        )

        # ----------------------------------------------------
        # Soubor už ve výstupu existuje
        # ----------------------------------------------------

        if destination.exists():

            # Stejný název + stejná velikost.
            # Považujeme za stejný soubor.

            if (
                destination.stat().st_size
                ==
                pdf.stat().st_size
            ):

                print(
                    f"SKIP      {pdf.name}"
                )

                skipped += 1

                continue

            # ------------------------------------------------
            # Stejný název, ale jiná velikost.
            #
            # Bezpečnost:
            # původní soubor ve výstupu NEPŘEPÍŠEME.
            # ------------------------------------------------

            print(
                f"KONFLIKT   {pdf.name}"
            )

            print(
                f"           Zdroj: {pdf}"
            )

            print(
                f"           Cil  : {destination}"
            )

            conflicts += 1

            continue

        # ----------------------------------------------------
        # Kopírování
        # ----------------------------------------------------

        shutil.copy2(
            pdf,
            destination,
        )

        print(
            f"OK        {pdf.name}"
        )

        copied += 1

    # ========================================================
    # VYSLEDEK
    # ========================================================

    print()
    print("=" * 70)
    print(" HOTOVO")
    print("=" * 70)

    print(
        f"APR protokoly  : {len(apr_files)}"
    )

    print(
        f"PROT protokoly : {len(prot_files)}"
    )

    print(
        f"Celkem vybrano : {len(pdf_files)}"
    )

    print(
        f"Zkopirovano    : {copied}"
    )

    print(
        f"Preskoceno     : {skipped}"
    )

    print(
        f"Konflikty      : {conflicts}"
    )

    print(
        f"Ignorovano     : {len(ignored_files)}"
    )

    print()
    print("PDF jsou zde:")
    print(OUTPUT_DIR)

    # ========================================================
    # PREHLED KONFLIKTU / IGNOROVANYCH
    # ========================================================

    if conflicts:

        print()
        print(
            "POZOR: některé soubory měly stejný název, "
            "ale jinou velikost."
        )

        print(
            "Tyto soubory nebyly přepsány."
        )

    if ignored_files:

        print()
        print("-" * 70)
        print(
            "IGNOROVANE PDF "
            "(nezačínají APR ani PROT):"
        )
        print("-" * 70)

        for pdf in ignored_files:

            print(
                f"  IGNORE  {pdf.name}"
            )


if __name__ == "__main__":
    main()