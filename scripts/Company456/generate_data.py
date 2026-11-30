import os
import random
import shutil
import subprocess
import tempfile
from typing import Any

from docx import Document
from openpyxl import Workbook

ROOT = "data/Company456"

CZ_ORDER = ["Číslo zakázky", "Zákazník", "Materiál", "Počet vzorků", "Termín dodání"]
CZ_PROTOCOL = ["Číslo protokolu", "Revize", "Materiál", "Norma", "Teplota zkoušky [°C]", "Datum zkoušky"]
CZ_COLUMNS = ["Vzorek", "Rp0,2 [MPa]", "Rm [MPa]", "A [%]"]
EN_ORDER = ["Order number", "Customer", "Material", "Number of specimens", "Delivery date"]
EN_PROTOCOL = ["Protocol number", "Revision", "Material", "Standard", "Test temperature [°C]", "Test date"]
EN_COLUMNS = ["Specimen", "Yield strength [MPa]", "Tensile strength [MPa]", "Elongation [%]"]

LOREM = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua "
    "ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure "
    "in reprehenderit voluptate velit esse cillum fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt "
    "culpa qui officia deserunt mollit anim id est laborum"
).split()

rng = random.Random(0)


def lorem_paragraph() -> str:
    sentences = []
    for _ in range(rng.randint(3, 7)):
        words = rng.choices(LOREM, k=rng.randint(8, 18))
        sentences.append(" ".join(words).capitalize() + ".")
    return " ".join(sentences)


def add_lorem(document: Document, n_min: int, n_max: int) -> None:
    for _ in range(rng.randint(n_min, n_max)):
        document.add_paragraph(lorem_paragraph())


def write_order(path: str, title: str, items: list[tuple[str, str]], note: str) -> None:
    document = Document()
    document.add_heading(title, level=1)
    add_lorem(document, 2, 4)
    for label, value in items:
        document.add_paragraph(f"{label}: {value}")
    document.add_paragraph(note)
    add_lorem(document, 4, 8)
    document.save(path)


def write_protocol_excel(path: str, title: str, header: list[tuple[str, Any]], columns: list[str], rows: list[list[Any]], footer: str) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.append([title])
    sheet.append([])
    for label, value in header:
        sheet.append([label, value])
    sheet.append([])
    sheet.append(columns)
    for row in rows:
        sheet.append(row)
    sheet.append([])
    sheet.append([footer])
    workbook.save(path)


def write_protocol_word(path: str, title: str, header: list[tuple[str, Any]], columns: list[str], rows: list[list[Any]], footer: str) -> None:
    document = Document()
    document.add_heading(title, level=1)
    add_lorem(document, 2, 3)
    table = document.add_table(rows=0, cols=2)
    for label, value in header:
        cells = table.add_row().cells
        cells[0].text = label
        cells[1].text = str(value)
    add_lorem(document, 1, 2)
    document.add_paragraph("Výsledky zkoušky")
    table = document.add_table(rows=0, cols=len(columns))
    for row in [columns] + rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value)
    document.add_paragraph(footer)
    add_lorem(document, 3, 5)
    document.save(path)


def to_old_format(path: str, extension: str) -> None:
    # Converts .docx to .doc or .xlsx to .xls with LibreOffice and removes the original
    output_dir = tempfile.mkdtemp()
    subprocess.run(["soffice", "--headless", "--convert-to", extension, "--outdir", output_dir, path], check=True, capture_output=True)
    name = os.path.splitext(os.path.basename(path))[0]
    shutil.move(os.path.join(output_dir, f"{name}.{extension}"), os.path.splitext(path)[0] + f".{extension}")
    os.remove(path)


def cz_header(number: str, revision: int, material: str, date: str) -> list[tuple[str, Any]]:
    values = [number, revision, material, "ČSN EN ISO 6892-1", 23, date]
    return list(zip(CZ_PROTOCOL, values))


def order_101(folder: str) -> None:
    items = list(zip(CZ_ORDER, ["ZAK-2025-101", "Strojírny Pokorný s.r.o.", "S355J2", "3", "30.03.2025"]))
    os.makedirs(f"{folder}/01_Objednavka")
    os.makedirs(f"{folder}/02_Zkousky/Tah")
    os.makedirs(f"{folder}/03_Fakturace")
    write_order(f"{folder}/01_Objednavka/Objednavka.docx", "Objednávka zkoušek", items, "Vzorky dodá zákazník osobně.")
    rows = [["101-1", 372, 521, 26.5], ["101-2", 368, 517, 27.1], ["101-3", 375, 524, 25.8]]
    header = cz_header("P-2025-101", 1, "S355J2+N", "12.03.2025")
    write_protocol_excel(f"{folder}/02_Zkousky/Tah/Protokol_tah.xlsx", "PROTOKOL O ZKOUŠCE TAHEM", header, CZ_COLUMNS, rows, "Zpracoval: Ing. Karel Dvořák")
    items = [
        ("Faktura č.", "2025-0042"),
        ("Číslo zakázky", "FV-2025-0042"),
        ("Zákazník", "Pokorný Holding a.s."),
        ("Materiál", "Zkouška tahem, 3 ks"),
        ("Termín dodání", "Splatnost do 14.04.2025"),
        ("Částka", "18 500 Kč"),
    ]
    write_order(f"{folder}/03_Fakturace/Faktura.docx", "Faktura", items, "Splatnost 14 dní.")


def order_102(folder: str) -> None:
    items = list(zip(EN_ORDER, ["ZAK-2025-102", "Kovárna Brdy a.s.", "42CrMo4", "2", "15.04.2025"]))
    write_order(f"{folder}/Order.docx", "Test order", items, "Tests after quenching and tempering.")
    to_old_format(f"{folder}/Order.docx", "doc")
    rows = [["102-1", 912, 1043, 14.2], ["102-2", 905, 1038, 13.9]]
    header = list(zip(EN_PROTOCOL, ["P-2025-102", 1, "42CrMo4+QT", "EN ISO 6892-1", 23, "02.04.2025"]))
    write_protocol_excel(f"{folder}/Test_report.xlsx", "TENSILE TEST REPORT", header, EN_COLUMNS, rows, "Prepared by: Ing. Karel Dvořák")
    to_old_format(f"{folder}/Test_report.xlsx", "xls")


def order_103(folder: str) -> None:
    items = list(zip(CZ_ORDER[:4], ["ZAK-2025-103", "Hutní výroba Kladno s.r.o.", "C45", "3"]))
    os.makedirs(f"{folder}/Dokumenty")
    write_order(f"{folder}/Dokumenty/Objednavka.docx", "Objednávka zkoušek", items, "Termín bude upřesněn.")
    labels = ["Číslo protokolu", "Revize", "Materiál:", "Norma", "Teplota zkoušky  [°C]", "Datum zkoušky"]
    columns = ["Vzorek", "Rp0,2 [MPa]", "Rm  [MPa]", "A [%]"]
    os.makedirs(f"{folder}/Archiv")
    header = list(zip(labels, ["P-2025-103", 1, "C45+N", "ČSN EN ISO 6892-1", 23, "14.05.2025"]))
    rows = [["103-1", "0", "0", "0"], ["103-2", "0", "0", "0"], ["103-3", "0", "0", "0"]]
    write_protocol_word(f"{folder}/Archiv/Protokol.docx", "Protokol o zkoušce tahem", header, columns, rows, "Vzorek 103-2 přetržen mimo měřenou délku.")
    header = list(zip(labels, ["P-2025-103", 2, "C45+N", "ČSN EN ISO 6892-1", 23, "14.05.2025"]))
    rows = [["103-1", "365", "642,5", "21,3"], ["103-2", "358", "638", "-"], ["103-3", "371", "651", "20,8"]]
    write_protocol_word(f"{folder}/Protokol.docx", "Protokol o zkoušce tahem", header, columns, rows, "Vzorek 103-2 přetržen mimo měřenou délku. Revize 2: doplněny výsledky zkoušky.")


def main() -> None:
    if os.path.exists(ROOT):
        shutil.rmtree(ROOT)
    orders = {"ZAK101": order_101, "ZAK102": order_102, "ZAK103": order_103}
    for name, create in orders.items():
        folder = f"{ROOT}/{name}"
        os.makedirs(folder)
        create(folder)


if __name__ == "__main__":
    main()
