from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

# ============================================================
# NASTAVENI CEST
# ============================================================

INPUT_DIR = Path(
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/Input_JSONs/2026"
)

PDF_DIR = Path(
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/pdfk ze slozek"
)

OUTPUT_DIR = Path(
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/Output_EDA_JSONs/2026"
)

# ============================================================
# EDA FOLDERY PODLE ROKU
# ============================================================

CPF_YEAR_FOLDER_IDS = {
    2026: "6afaf1ba9a24ff142e47f13c",  # CPF 2026
    # 2025: "SEM_DOPLN_ITEMID_CPF_2025",
    # 2024: "SEM_DOPLN_ITEMID_CPF_2024",
}

# ============================================================
# TEST SERIES A PDF JAZYKY
# ============================================================

SERIES = {
    "tensile": "Tensile Test Series",
    "impact": "Impact Test Series",
    "hardness": "Hardness Test Series",
}

PDF_LANGUAGES = (
    "CZ",
    "EN",
    "DE",
)

PDF_SECTION = "Documents"
PDF_PROPERTY = "PDF Reports"

# Platne prefixy cisel protokolu.
REPORT_NUMBER_PATTERN = re.compile(
    r"(?:APR|PROT)\d+",
    re.IGNORECASE,
)

# ============================================================
# HLAVICKA LAB ORDERU
# ============================================================

HEADER_PROPERTIES = [
    ("Lab Order Name", "title"),
    ("Lab Order ID", "order_number"),
    ("Report number", "report_number"),
    ("Appendices", "appendices"),
    ("Test code", "test_code"),
    ("Order received", "order_received"),
    ("Job number", "job_number"),
    ("Test date", "test_date"),
    ("Report date", "report_date"),
    ("Material", "material"),
    ("Heat number", "heat_number"),
    ("COMTES job number", "comtes_job_number"),
    ("Drawing number", "drawing_number"),
    ("Note", "note"),
]

# ============================================================
# VYSLEDKY JEDNOTLIVYCH TESTU
# ============================================================

TEST_FIELDS = {
    "tensile": [
        (("Temp.",), "Test Temperature", "°C"),
        (("d0",), "Original Diameter", "mm"),
        (("du",), "Final Diameter", "mm"),
        (("l0",), "Original Gauge Length", "mm"),
        (("lu",), "Final Gauge Length", "mm"),
        (("rp0,2", "rp0.2"), "Yield Strength 0.2 %", "MPa"),
        (("rm",), "Tensile Strength", "MPa"),
        (("ag",), "Uniform Elongation", "%"),
        (("a",), "Elongation After Fracture", "%"),
        (("z",), "Reduction Of Area", "%"),
    ],
    "impact": [
        (("Temp.",), "Test Temperature", "°C"),
        (("B",), "B", "mm"),
        (("W",), "W", "mm"),
        (("Ligament",), "Ligament", "mm"),
        (("KU2", "KV2"), "KV2", None),
        (("Fracture",), "Fracture", None),
    ],
    "hardness": [
        (("Hardness measurements", "hardness_measurements"), "Hardness Measurements", None),
        (("Average", "average"), "Average Hardness", None),
    ],
}

# ============================================================
# POMOCNE FUNKCE
# ============================================================

def first(value: Any, default: Any = "") -> Any:
    if isinstance(value, list):
        return value[0] if value else default
    if value is None:
        return default
    return value


def safe(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", str(value)).strip("_")


def stable_id(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:24]


def detect_year(order_number: str) -> int:
    match = re.search(r"/(\d{2})/", order_number)
    if not match:
        raise ValueError(f"Nelze určit rok z order_number: {order_number}")
    return 2000 + int(match.group(1))


def number_or_text(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (int, float, bool)):
        return value

    text = str(value).strip()
    if re.fullmatch(r"-?\d+(?:[,.]\d+)?", text):
        number = float(text.replace(",", "."))
        return int(number) if number.is_integer() else number

    return text


def attr(
    property_name: str,
    value: Any,
    unit: str | None = None,
    **extra: Any,
) -> dict[str, Any]:
    result = {
        "property": property_name,
        "value": value,
    }

    if unit:
        result["unit"] = unit

    result.update(extra)
    return result


def get_value(
    row: dict[str, Any],
    possible_keys: tuple[str, ...],
):
    for key in possible_keys:
        if key in row:
            return True, row[key]

    return False, None

# ============================================================
# REPORT NUMBER A PDF
# ============================================================

def get_report_numbers(header: dict[str, Any]) -> list[str]:
    """Nacte cisla protokolu zacinajici APR nebo PROT."""

    value = header.get("report_number", [])

    if not isinstance(value, list):
        value = [value]

    result = []

    for item in value:
        text = str(item)
        found = REPORT_NUMBER_PATTERN.findall(text)

        if found:
            result.extend(found)
        elif text.strip():
            # Zachova netypickou hodnotu, aby se neztratila v reportu.
            result.append(text.strip())

    return list(
        dict.fromkeys(
            item.upper()
            for item in result
            if item
        )
    )


def get_pdf_names(
    report_number: str,
) -> tuple[list[str], list[str], list[str]]:
    """
    Vrati:
        1. vsechny nazvy PDF, na ktere se vytvori EDA vazba,
        2. fyzicky nalezene PDF v PDF_DIR,
        3. ocekavane standardni PDF, ktere v PDF_DIR chybi.

    Vazby CZ, EN a DE vzniknou vzdy pro APR i PROT.
    Dalsi varianty, napriklad *_scan.pdf nebo *_Tony.pdf,
    se doplni podle skutecne nalezenych souboru v PDF_DIR.
    """

    expected_pdf_names = [
        f"{report_number}_CPF_{language}.pdf"
        for language in PDF_LANGUAGES
    ]

    discovered_pdf_names = []

    if PDF_DIR.exists():
        discovered_pdf_names = sorted(
            {
                pdf.name
                for pdf in PDF_DIR.rglob("*.pdf")
                if pdf.name.upper().startswith(report_number.upper())
            }
        )

    all_pdf_names = list(
        dict.fromkeys(
            expected_pdf_names + discovered_pdf_names
        )
    )

    discovered_upper = {
        pdf_name.upper()
        for pdf_name in discovered_pdf_names
    }

    missing_expected_pdf_names = [
        pdf_name
        for pdf_name in expected_pdf_names
        if pdf_name.upper() not in discovered_upper
    ]

    return (
        all_pdf_names,
        discovered_pdf_names,
        missing_expected_pdf_names,
    )

# ============================================================
# LINKTABLE
# ============================================================

def create_linktable(
    itemid,
    section,
    property_name,
    linkval,
    linkkey="link_id",
    inherit=None,
):
    obj = {
        "type": "linktable",
        "sectags": [section],
        "property": property_name,
        "linkval": linkval,
        "linkkey": linkkey,
        "itemid": itemid,
        "visible_": "all",
        "permission_group": "allreadonly",
        "child_": True,
        "version": 1,
        "view_id": [itemid],
    }

    if inherit:
        obj["inherit_"] = inherit

    return obj

# ============================================================
# METODA PRO TEST SERIES
# ============================================================

def method_for_series(methods, series_key):
    for method in methods:
        if method.get("test_series") == series_key:
            return method

    return {}

# ============================================================
# TEST CODE / HEAT NUMBER
# ============================================================

def add_test_code_heat_attributes(order_attributes, header):
    pairs = header.get("test_code_heat_number")

    if not isinstance(pairs, list) or not pairs:
        return

    test_codes = [
        str(item.get("test_code", "")).strip()
        for item in pairs
        if item.get("test_code")
    ]

    heat_numbers = [
        str(item.get("heat_number", "")).strip()
        for item in pairs
        if item.get("heat_number")
    ]

    if test_codes and not any(
        item["property"] == "Test code"
        for item in order_attributes
    ):
        order_attributes.append(
            attr(
                "Test code",
                "; ".join(test_codes),
                valuetype="string",
            )
        )

    if heat_numbers and not any(
        item["property"] == "Heat number"
        for item in order_attributes
    ):
        order_attributes.append(
            attr(
                "Heat number",
                "; ".join(dict.fromkeys(heat_numbers)),
                valuetype="string",
            )
        )

# ============================================================
# PREVOD JEDNOHO JSONU
# ============================================================

def convert_file(
    source_path: Path,
    output_path: Path,
):
    raw = json.loads(
        source_path.read_text(encoding="utf-8-sig")
    )

    if not isinstance(raw, list) or len(raw) != 1:
        raise ValueError(
            "Očekávám univerzální JSON jako list s jedním záznamem."
        )

    record = raw[0]
    header = record.get("header", {})
    methods = record.get("methods", [])
    tests = record.get("tests", {})

    # ========================================================
    # LAB ORDER
    # ========================================================

    order_number = str(
        first(header.get("order_number"))
    ).strip()

    if not order_number:
        raise ValueError("Chybí order_number.")

    report_numbers = get_report_numbers(header)

    if not report_numbers:
        raise ValueError(
            f"{order_number}: chybí report_number APR/PROT."
        )

    year = detect_year(order_number)
    folder_id = CPF_YEAR_FOLDER_IDS.get(year)

    if not folder_id:
        raise ValueError(
            f"Pro rok {year} není definované EDA folder itemid. "
            f"Doplň rok {year} do CPF_YEAR_FOLDER_IDS."
        )

    order_safe = safe(order_number)
    prefix = f"cpf:{order_safe}"

    order_id = stable_id(f"{prefix}:order")
    test_series_table_id = stable_id(f"{prefix}:test-series-table")
    all_tests_table_id = stable_id(f"{prefix}:all-tests-table")

    children = [
        test_series_table_id,
        all_tests_table_id,
    ]

    # ========================================================
    # HLAVICKA LAB ORDERU
    # ========================================================

    order_attributes = []

    for property_name, key in HEADER_PROPERTIES:
        if key in header:
            order_attributes.append(
                attr(
                    property_name,
                    first(header[key]),
                    valuetype="string",
                )
            )

    add_test_code_heat_attributes(
        order_attributes,
        header,
    )

    objects = [
        {
            "itemid": order_id,
            "type": "generic_order",
            "treetags": [
                folder_id,
                "toplevel",
                "all",
            ],
            "viewtags": ["_generic"],
            "name": order_number,
            "attributes": order_attributes,
            "link_id": f"dfe:{order_safe}:lab_order",
            "visible_": "all",
            "permission_group": "allreadonly",
            "toplevel_": True,
            "linkval": [f"ts:{order_id}"],
            "children": children,
            "version": 1,
            "view_id": [order_id],
        }
    ]

    # ========================================================
    # TEST SERIES / ALL TESTS TABULKY
    # ========================================================

    objects.append(
        create_linktable(
            test_series_table_id,
            "Tests",
            "Test Series",
            f"dfe:{order_safe}:test_series",
            inherit="generic:testseries",
        )
    )

    objects.append(
        create_linktable(
            all_tests_table_id,
            "Tests",
            "All Tests",
            f"dfe:{order_safe}:all_tests",
            inherit="generic:alltests",
        )
    )

    # ========================================================
    # PDF REPORTS / DOCUMENTS
    # ========================================================

    planned_pdf_links = []
    discovered_pdfs = []
    missing_expected_pdfs = []

    for report_number in report_numbers:
        (
            pdf_names,
            report_discovered_pdfs,
            report_missing_expected_pdfs,
        ) = get_pdf_names(report_number)

        discovered_pdfs.extend(report_discovered_pdfs)
        missing_expected_pdfs.extend(
            report_missing_expected_pdfs
        )

        for pdf_name in pdf_names:
            if pdf_name in planned_pdf_links:
                continue

            planned_pdf_links.append(pdf_name)

            pdf_linktable_id = stable_id(
                f"{prefix}:pdf:{pdf_name}"
            )

            children.append(pdf_linktable_id)

            objects.append(
                create_linktable(
                    pdf_linktable_id,
                    PDF_SECTION,
                    PDF_PROPERTY,
                    pdf_name,
                    linkkey="name",
                )
            )

    discovered_pdfs = list(dict.fromkeys(discovered_pdfs))
    missing_expected_pdfs = list(
        dict.fromkeys(missing_expected_pdfs)
    )

    # ========================================================
    # TEST SERIES + TESTY
    # ========================================================

    created_series = []
    test_count = 0

    for series_key, series_label in SERIES.items():
        rows = tests.get(series_key) or []

        if not rows:
            continue

        series_id = stable_id(
            f"{prefix}:{series_key}:series"
        )

        tests_table_id = stable_id(
            f"{prefix}:{series_key}:tests-table"
        )

        test_link = (
            f"dfe:{order_safe}:{series_key}:tests"
        )

        series_name = (
            f"{order_number} - {series_label}"
        )

        method = method_for_series(
            methods,
            series_key,
        )

        series_attributes = [
            attr(
                "Lab Order",
                order_number,
                type="dblink",
                linkkey="name",
            ),
            attr(
                "Test Type",
                series_label,
            ),
            attr(
                "Method",
                method.get("name", ""),
            ),
            attr(
                "Method Identification",
                method.get("identification", ""),
            ),
        ]

        if method.get("specimen_type"):
            series_attributes.append(
                attr(
                    "Specimen Type",
                    method["specimen_type"],
                )
            )

        customer_requirement = method.get(
            "customer_requirement"
        )

        if customer_requirement:
            series_attributes.append(
                attr(
                    "Customer Requirement",
                    customer_requirement,
                    valuetype="string",
                )
            )

        objects.append(
            {
                "itemid": series_id,
                "type": "generic_test_series",
                "unique_fields_": ["name"],
                "toplevel_": True,
                "treetags": [order_id],
                "viewtags": ["_generic"],
                "name": series_name,
                "attributes": series_attributes,
                "link_id": [
                    f"dfe:{order_safe}:test_series"
                ],
                "pid": order_id,
                "linkval": [test_link],
                "children": [tests_table_id],
                "visible_": "all",
                "permission_group": "allreadonly",
                "version": 1,
                "view_id": [
                    series_id,
                    series_name,
                ],
            }
        )

        objects.append(
            create_linktable(
                tests_table_id,
                "Tests",
                "Tests",
                test_link,
                inherit="generic:tests",
            )
        )

        for rank, row in enumerate(rows, start=1):
            specimen = str(
                row.get(
                    "Specimen",
                    f"specimen_{rank}",
                )
            )

            test_id = stable_id(
                f"{prefix}:{series_key}:test:{specimen}"
            )

            test_attributes = [
                attr("Name", specimen),
                attr(
                    "Lab Order",
                    order_number,
                    type="dblink",
                    linkkey="name",
                ),
                attr(
                    "Test Series",
                    series_name,
                    type="dblink",
                    linkkey="name",
                ),
            ]

            for (
                possible_keys,
                property_name,
                unit,
            ) in TEST_FIELDS[series_key]:
                exists, value = get_value(
                    row,
                    possible_keys,
                )

                if exists:
                    test_attributes.append(
                        attr(
                            property_name,
                            number_or_text(value),
                            unit,
                        )
                    )

            objects.append(
                {
                    "itemid": test_id,
                    "type": "generic_test",
                    "unique_fields_": ["name"],
                    "toplevel_": True,
                    "treetags": [series_id],
                    "viewtags": ["_generic"],
                    "name": specimen,
                    "attributes": test_attributes,
                    "link_id": [
                        test_link,
                        f"dfe:{order_safe}:all_tests",
                    ],
                    "pid": order_id,
                    "children": [],
                    "visible_": "all",
                    "permission_group": "allreadonly",
                    "version": 1,
                    "view_id": [test_id],
                    "ranks": {
                        order_id: 2.0,
                        series_id: float(rank),
                    },
                }
            )

            test_count += 1

        created_series.append(series_key)

    output_path.write_text(
        json.dumps(
            objects,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return {
        "source": source_path.name,
        "output": output_path.name,
        "order": order_number,
        "reports": report_numbers,
        "planned_pdf_links": planned_pdf_links,
        "discovered_pdfs": discovered_pdfs,
        "missing_expected_pdfs": missing_expected_pdfs,
        "pdfs": planned_pdf_links,
        "missing_reports": missing_expected_pdfs,
        "series": created_series,
        "tests": test_count,
        "objects": len(objects),
        "source_path": str(source_path),
        "output_path": str(output_path),
        "order_number": order_number,
        "report_numbers": report_numbers,
        "found_pdfs": discovered_pdfs,
        "missing_pdfs": missing_expected_pdfs,
        "created_test_series": created_series,
        "number_of_tests": test_count,
        "number_of_eda_objects": len(objects),
    }

# ============================================================
# MAIN
# ============================================================

def main():
    """Spustí hromadný převod CPF JSON souborů do EDA JSON."""

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print()
    print("=" * 72)
    print(" CPF -> EDA JSON CONVERTER (APR + PROT)")
    print("=" * 72)
    print(f"JSON input : {INPUT_DIR}")
    print(f"PDF folder : {PDF_DIR}")
    print(f"Output     : {OUTPUT_DIR}")
    print()

    print(
        f"INPUT_DIR exists: "
        f"{'ANO' if INPUT_DIR.exists() else 'NE'}"
    )

    print(
        f"PDF_DIR exists  : "
        f"{'ANO' if PDF_DIR.exists() else 'NE'}"
    )

    if not INPUT_DIR.exists():
        print(
            f"CHYBA: Vstupní složka JSON neexistuje: "
            f"{INPUT_DIR}"
        )
        return

    source_files = sorted(
        INPUT_DIR.rglob("*.json")
    )

    pdf_files = (
        sorted(PDF_DIR.rglob("*.pdf"))
        if PDF_DIR.exists()
        else []
    )

    print(f"\nNalezeno JSON souborů: {len(source_files)}")
    for path in source_files:
        print(f"  JSON: {path}")

    print(f"\nNalezeno PDF souborů: {len(pdf_files)}")
    for path in pdf_files:
        print(f"  PDF : {path}")

    if not source_files:
        print(
            "\nCHYBA: Nebyly nalezeny žádné JSON soubory. "
            "Konverze nebyla spuštěna."
        )

        report_path = OUTPUT_DIR / "conversion_report.json"
        report = {
            "input_dir": str(INPUT_DIR),
            "pdf_dir": str(PDF_DIR),
            "input_json_count": 0,
            "pdf_count": len(pdf_files),
            "results": [],
            "errors": [
                {
                    "source": None,
                    "error": "Nebyly nalezeny žádné JSON soubory.",
                }
            ],
        }

        report_path.write_text(
            json.dumps(
                report,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        print(f"Report: {report_path}")
        return

    results = []
    errors = []

    print("\n" + "-" * 72)
    print("START KONVERZE")
    print("-" * 72 + "\n")

    for source_path in source_files:
        try:
            output_path = (
                OUTPUT_DIR /
                f"{source_path.stem}_EDA.json"
            )

            result = convert_file(
                source_path,
                output_path,
            )

            results.append(result)

            print(f"OK  {result['order']}")
            print(
                "    Reports: "
                + (", ".join(result["reports"]) or "NONE")
            )
            print(
                "    Series : "
                + (", ".join(result["series"]) or "NONE")
            )
            print(f"    Tests  : {result['tests']}")

            print("    Planned PDF links:")
            for pdf_name in result["planned_pdf_links"]:
                print(f"       -> {pdf_name}")

            if result["discovered_pdfs"]:
                print("    PDFs found in PDF_DIR:")
                for pdf_name in result["discovered_pdfs"]:
                    print(f"       + {pdf_name}")
            else:
                print("    PDFs found in PDF_DIR: NONE")

            if result["missing_expected_pdfs"]:
                print("    Expected PDFs not found locally:")
                for pdf_name in result["missing_expected_pdfs"]:
                    print(f"       ! {pdf_name}")

            print()

        except Exception as exc:
            error = {
                "source": source_path.name,
                "source_path": str(source_path),
                "error": str(exc),
            }

            errors.append(error)

            print(f"ERROR {source_path.name}")
            print(f"      {exc}")
            print()

    report_path = OUTPUT_DIR / "conversion_report.json"

    report = {
        "input_dir": str(INPUT_DIR),
        "pdf_dir": str(PDF_DIR),
        "output_dir": str(OUTPUT_DIR),
        "input_json_count": len(source_files),
        "pdf_count": len(pdf_files),
        "converted_count": len(results),
        "error_count": len(errors),
        "results": results,
        "errors": errors,
    }

    report_path.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("=" * 72)
    print(f"Hotovo: {len(results)} JSONů")

    if errors:
        print(f"Chyby: {len(errors)}")

    print(f"Report: {report_path}")
    print("=" * 72)


if __name__ == "__main__":
    main()
