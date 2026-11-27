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
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/input jsons 78 a 83"
)

PDF_DIR = Path(
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/pdfk ze slozek"
)

OUTPUT_DIR = Path(
    "C:/Users/pmencl/OneDrive - COMTES FHT a.s/Plocha/Python crawler/Projekt/Test/output"
)

# ============================================================

# EDA FOLDERY PODLE ROKU

# ============================================================

CPF_YEAR_FOLDER_IDS = {

    2026: "6afaf1ba9a24ff142e47f13c",  # CPF 2026

    # 2027: "SEM_ITEMID_CPF_2027",

}

# ============================================================

# TEST SERIES

# ============================================================

SERIES = {

    "tensile": "Tensile Test Series",

    "impact": "Impact Test Series",

    "hardness": "Hardness Test Series",

}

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

        (

            ("Hardness measurements", "hardness_measurements"),

            "Hardness Measurements",

            None,

        ),

        (

            ("Average", "average"),

            "Average Hardness",

            None,

        ),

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

    return re.sub(

        r"[^A-Za-z0-9]+",

        "_",

        str(value),

    ).strip("_")

def stable_id(seed: str) -> str:

    return hashlib.sha1(

        seed.encode("utf-8")

    ).hexdigest()[:24]

def detect_year(order_number: str) -> int:

    match = re.search(

        r"/(\d{2})/",

        order_number,

    )

    if not match:

        raise ValueError(

            f"Nelze určit rok z order_number: {order_number}"

        )

    return 2000 + int(match.group(1))

def number_or_text(value: Any) -> Any:

    if value is None:

        return None

    if isinstance(

        value,

        (int, float, bool),

    ):

        return value

    text = str(value).strip()

    if re.fullmatch(

        r"-?\d+(?:[,.]\d+)?",

        text,

    ):

        number = float(

            text.replace(",", ".")

        )

        if number.is_integer():

            return int(number)

        return number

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

# REPORT NUMBER

# ============================================================

def get_report_numbers(

    header: dict[str, Any],

):

    value = header.get(

        "report_number",

        [],

    )

    if not isinstance(value, list):

        value = [value]

    result = []

    for item in value:

        text = str(item)

        found = re.findall(

            r"APR\d+",

            text,

            flags=re.IGNORECASE,

        )

        if found:

            result.extend(found)

        elif text.strip():

            result.append(

                text.strip()

            )

    return list(

        dict.fromkeys(

            x.upper()

            for x in result

            if x

        )

    )

# ============================================================

# PDF

# ============================================================

def find_pdfs(

    report_number: str,

):

    if not PDF_DIR.exists():

        return []

    result = []

    # POZOR:

    # rglob = hleda i ve vsech podslozkach

    for pdf in PDF_DIR.rglob("*.pdf"):

        if pdf.name.upper().startswith(

            report_number.upper()

        ):

            result.append(

                pdf.name

            )

    return sorted(

        set(result)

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

        "type":

            "linktable",

        "sectags": [

            section

        ],

        "property":

            property_name,

        "linkval":

            linkval,

        "linkkey":

            linkkey,

        "itemid":

            itemid,

        "visible_":

            "all",

        "permission_group":

            "allreadonly",

        "child_":

            True,

        "version":

            1,

        "view_id": [

            itemid

        ],

    }

    if inherit:

        obj["inherit_"] = inherit

    return obj

# ============================================================

# METODA PRO TEST SERIES

# ============================================================

def method_for_series(

    methods,

    series_key,

):

    for method in methods:

        if method.get(

            "test_series"

        ) == series_key:

            return method

    return {}

# ============================================================

# TEST CODE / HEAT NUMBER

# ============================================================

def add_test_code_heat_attributes(

    order_attributes,

    header,

):

    pairs = header.get(

        "test_code_heat_number"

    )

    if not isinstance(

        pairs,

        list,

    ):

        return

    if not pairs:

        return

    test_codes = [

        str(

            item.get(

                "test_code",

                "",

            )

        ).strip()

        for item in pairs

        if item.get(

            "test_code"

        )

    ]

    heat_numbers = [

        str(

            item.get(

                "heat_number",

                "",

            )

        ).strip()

        for item in pairs

        if item.get(

            "heat_number"

        )

    ]

    if (

        test_codes

        and not any(

            a["property"] == "Test code"

            for a in order_attributes

        )

    ):

        order_attributes.append(

            attr(

                "Test code",

                "; ".join(

                    test_codes

                ),

                valuetype="string",

            )

        )

    if (

        heat_numbers

        and not any(

            a["property"] == "Heat number"

            for a in order_attributes

        )

    ):

        order_attributes.append(

            attr(

                "Heat number",

                "; ".join(

                    dict.fromkeys(

                        heat_numbers

                    )

                ),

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

        source_path.read_text(

            encoding="utf-8-sig"

        )

    )

    if (

        not isinstance(raw, list)

        or len(raw) != 1

    ):

        raise ValueError(

            "Očekávám univerzální JSON "

            "jako list s jedním záznamem."

        )

    record = raw[0]

    header = record.get(

        "header",

        {},

    )

    methods = record.get(

        "methods",

        [],

    )

    tests = record.get(

        "tests",

        {},

    )

    # ========================================================

    # LAB ORDER

    # ========================================================

    order_number = str(

        first(

            header.get(

                "order_number"

            )

        )

    ).strip()

    if not order_number:

        raise ValueError(

            "Chybí order_number."

        )

    report_numbers = (

        get_report_numbers(

            header

        )

    )

    year = detect_year(

        order_number

    )

    folder_id = (

        CPF_YEAR_FOLDER_IDS.get(

            year

        )

    )

    if not folder_id:

        raise ValueError(

            f"Pro rok {year} není "

            "definované EDA folder itemid."

        )

    order_safe = safe(

        order_number

    )

    prefix = (

        f"cpf:{order_safe}"

    )

    order_id = stable_id(

        f"{prefix}:order"

    )

    test_series_table_id = (

        stable_id(

            f"{prefix}:test-series-table"

        )

    )

    all_tests_table_id = (

        stable_id(

            f"{prefix}:all-tests-table"

        )

    )

    children = [

        test_series_table_id,

        all_tests_table_id,

    ]

    # ========================================================

    # HLAVICKA LAB ORDERU

    # ========================================================

    order_attributes = []

    for (

        property_name,

        key

    ) in HEADER_PROPERTIES:

        if key in header:

            order_attributes.append(

                attr(

                    property_name,

                    first(

                        header[key]

                    ),

                    valuetype="string",

                )

            )

    add_test_code_heat_attributes(

        order_attributes,

        header,

    )

    objects = []

    objects.append(

        {

            "itemid":

                order_id,

            "type":

                "generic_order",

            "treetags": [

                folder_id,

                "toplevel",

                "all",

            ],

            "viewtags": [

                "_generic"

            ],

            "name":

                order_number,

            "attributes":

                order_attributes,

            "link_id":

                f"dfe:{order_safe}:lab_order",

            "visible_":

                "all",

            "permission_group":

                "allreadonly",

            "toplevel_":

                True,

            "linkval": [

                f"ts:{order_id}"

            ],

            "children":

                children,

            "version":

                1,

            "view_id": [

                order_id

            ],

        }

    )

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

    # PDF REPORTS

    # ========================================================

    matched_pdfs = []

    missing_reports = []

    for report_number in report_numbers:

        pdf_files = (

            find_pdfs(

                report_number

            )

        )

        if not pdf_files:

            missing_reports.append(

                report_number

            )

            continue

        for pdf_name in pdf_files:

            if (

                pdf_name

                in matched_pdfs

            ):

                continue

            matched_pdfs.append(

                pdf_name

            )

            pdf_linktable_id = (

                stable_id(

                    f"{prefix}:"

                    f"pdf:{pdf_name}"

                )

            )

            children.append(

                pdf_linktable_id

            )

            objects.append(

                create_linktable(

                    pdf_linktable_id,

                    "Documents",

                    "PDF Reports",

                    pdf_name,

                    linkkey="name",

                )

            )

    # ========================================================

    # TEST SERIES + TESTY

    # ========================================================

    created_series = []

    test_count = 0

    for (

        series_key,

        series_label

    ) in SERIES.items():

        rows = (

            tests.get(

                series_key

            )

            or []

        )

        # Pokud dany typ zkousky

        # neexistuje, serii nevytvarime.

        if not rows:

            continue

        series_id = stable_id(

            f"{prefix}:"

            f"{series_key}:series"

        )

        tests_table_id = stable_id(

            f"{prefix}:"

            f"{series_key}:tests-table"

        )

        summary_id = stable_id(

            f"{prefix}:"

            f"{series_key}:summary"

        )

        test_link = (

            f"dfe:{order_safe}:"

            f"{series_key}:tests"

        )

        series_name = (

            f"{order_number} - "

            f"{series_label}"

        )

        method = (

            method_for_series(

                methods,

                series_key,

            )

        )

        # ====================================================

        # ATRIBUTY TEST SERIES

        # ====================================================

        series_attributes = [

            # KLIKACI LAB ORDER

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

                method.get(

                    "name",

                    ""

                ),

            ),

            attr(

                "Method Identification",

                method.get(

                    "identification",

                    ""

                ),

            ),

        ]

        if method.get(

            "specimen_type"

        ):

            series_attributes.append(

                attr(

                    "Specimen Type",

                    method[

                        "specimen_type"

                    ],

                )

            )

        # Customer Requirement pro konkretni test series.

        # Pozadavek se nacita z metody prirazene k aktualni serii.

        customer_requirement = method.get("customer_requirement")

        if customer_requirement:

            series_attributes.append(

                attr(

                    "Customer Requirement",

                    customer_requirement,

                    valuetype="string",

                )

            )

        # ====================================================

        # TEST SERIES OBJEKT

        # ====================================================

        objects.append(

            {

                "itemid":

                    series_id,

                "type":

                    "generic_test_series",

                "unique_fields_": [

                    "name"

                ],

                "toplevel_":

                    True,

                # TIMTO VZNIKNE

                # HIERARCHIE POD LAB ORDER

                "treetags": [

                    order_id

                ],

                "viewtags": [

                    "_generic"

                ],

                "name":

                    series_name,

                "attributes":

                    series_attributes,

                "link_id": [

                    f"dfe:"

                    f"{order_safe}:"

                    f"test_series"

                ],

                "pid":

                    order_id,

                "linkval": [

                    test_link

                ],

                "children": [

                    tests_table_id,

                    summary_id,

                ],

                "visible_":

                    "all",

                "permission_group":

                    "allreadonly",

                "version":

                    1,

                "view_id": [

                    series_id,

                    series_name,

                ],

            }

        )

        # ====================================================

        # TESTS LINKTABLE

        # ====================================================

        objects.append(

            create_linktable(

                tests_table_id,

                "Tests",

                "Tests",

                test_link,

                inherit="generic:tests",

            )

        )

        # ====================================================

        # TESTS SUMMARY

        # ====================================================

        objects.append(

            {

                "type":

                    "matoptimizer_forchildren",

                "property":

                    "Tests Summary",

                "child_":

                    True,

                "array": [],

                "sectags": [

                    "Tests"

                ],

                "target_spec": {

                    "link_id": {

                        "$in": [

                            test_link

                        ]

                    }

                },

                "visible_":

                    "all",

                "permission_group":

                    "allreadonly",

                "version":

                    1,

                "itemid":

                    summary_id,

                "view_id": [

                    summary_id

                ],

            }

        )

        # ====================================================

        # JEDNOTLIVE TESTY / SPECIMENY

        # ====================================================

        for (

            rank,

            row

        ) in enumerate(

            rows,

            start=1,

        ):

            specimen = str(

                row.get(

                    "Specimen",

                    f"specimen_{rank}",

                )

            )

            test_id = stable_id(

                f"{prefix}:"

                f"{series_key}:"

                f"test:{specimen}"

            )

            # =================================================

            # ATRIBUTY TESTU

            # =================================================

            test_attributes = [

                attr(

                    "Name",

                    specimen,

                ),

                # KLIKACI LAB ORDER

                attr(

                    "Lab Order",

                    order_number,

                    type="dblink",

                    linkkey="name",

                ),

                # KLIKACI TEST SERIES

                attr(

                    "Test Series",

                    series_name,

                    type="dblink",

                    linkkey="name",

                ),

            ]

            # =================================================

            # MERENE VELICINY

            # =================================================

            for (

                possible_keys,

                property_name,

                unit

            ) in TEST_FIELDS[

                series_key

            ]:

                exists, value = (

                    get_value(

                        row,

                        possible_keys,

                    )

                )

                if exists:

                    test_attributes.append(

                        attr(

                            property_name,

                            number_or_text(

                                value

                            ),

                            unit,

                        )

                    )

            # =================================================

            # TEST OBJEKT

            # =================================================

            objects.append(

                {

                    "itemid":

                        test_id,

                    "type":

                        "generic_test",

                    "unique_fields_": [

                        "name"

                    ],

                    "toplevel_":

                        True,

                    # TEST JE ZARAZEN POD PRISLUSNOU TEST SERIES.

                    "treetags": [

                        series_id

                    ],

                    "viewtags": [

                        "_generic"

                    ],

                    "name":

                        specimen,

                    "attributes":

                        test_attributes,

                    "link_id": [

                        test_link,

                        f"dfe:"

                        f"{order_safe}:"

                        f"all_tests",

                    ],

                    # TEST MA SOUCASNE NADRAZENY LAB ORDER.

                    "pid":

                        order_id,

                    "children":

                        [],

                    "visible_":

                        "all",

                    "permission_group":

                        "allreadonly",

                    "version":

                        1,

                    "view_id": [

                        test_id

                    ],

                    "ranks": {

                        order_id:

                            2.0,

                        series_id:

                            float(rank),

                    },

                }

            )

            test_count += 1

        created_series.append(

            series_key

        )

    # ========================================================

    # ULOZENI EDA JSONU

    # ========================================================

    output_path.write_text(

        json.dumps(

            objects,

            ensure_ascii=False,

            indent=2,

        ),

        encoding="utf-8",

    )

    return {

        "source":

            source_path.name,

        "output":

            output_path.name,

        "order":

            order_number,

        "reports":

            report_numbers,

        "pdfs":

            matched_pdfs,

        "missing_reports":

            missing_reports,

        "series":

            created_series,

        "tests":

            test_count,

        "objects":

            len(objects),

        "source_path": str(source_path),

        "output_path": str(output_path),

        "order_number": order_number,

        "report_numbers": report_numbers,

        "found_pdfs": matched_pdfs,

        "missing_pdfs": missing_reports,

        "created_test_series": created_series,

        "number_of_tests": test_count,

        "number_of_eda_objects": len(objects),

    }

# ============================================================

# MAIN

# ============================================================

def main():
    """Spustí hromadný převod CPF JSON souborů do EDA JSON."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print()
    print("=" * 72)
    print(" CPF -> EDA JSON CONVERTER")
    print("=" * 72)
    print(f"JSON input : {INPUT_DIR}")
    print(f"PDF folder : {PDF_DIR}")
    print(f"Output     : {OUTPUT_DIR}")
    print()

    # Diagnostika vstupních složek.
    print(f"INPUT_DIR exists: {'ANO' if INPUT_DIR.exists() else 'NE'}")
    print(f"PDF_DIR exists  : {'ANO' if PDF_DIR.exists() else 'NE'}")

    if not INPUT_DIR.exists():
        print(f"CHYBA: Vstupní složka JSON neexistuje: {INPUT_DIR}")
        return

    source_files = sorted(INPUT_DIR.rglob("*.json"))
    pdf_files = sorted(PDF_DIR.rglob("*.pdf")) if PDF_DIR.exists() else []

    print(f"\nNalezeno JSON souborů: {len(source_files)}")
    for path in source_files:
        print(f"  JSON: {path}")

    print(f"\nNalezeno PDF souborů: {len(pdf_files)}")
    for path in pdf_files:
        print(f"  PDF : {path}")

    if not source_files:
        print("\nCHYBA: Nebyly nalezeny žádné JSON soubory. Konverze nebyla spuštěna.")
        report_path = OUTPUT_DIR / "conversion_report.json"
        report = {
            "input_dir": str(INPUT_DIR),
            "pdf_dir": str(PDF_DIR),
            "input_json_count": 0,
            "pdf_count": len(pdf_files),
            "results": [],
            "errors": [{"source": None, "error": "Nebyly nalezeny žádné JSON soubory."}],
        }
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Report: {report_path}")
        return

    results = []
    errors = []

    print("\n" + "-" * 72)
    print("START KONVERZE")
    print("-" * 72 + "\n")

    for source_path in source_files:
        try:
            output_path = OUTPUT_DIR / f"{source_path.stem}_EDA.json"
            result = convert_file(source_path, output_path)
            # Doplňující údaje pro auditní report; původní JSON se nemění.
            result["source_path"] = str(source_path)
            result["output_path"] = str(output_path)
            result["order_number"] = result.get("order", "")
            result["report_numbers"] = result.get("reports", [])
            result["found_pdfs"] = result.get("pdfs", [])
            result["missing_pdfs"] = result.get("missing_reports", [])
            result["created_test_series"] = result.get("series", [])
            result["number_of_tests"] = result.get("tests", 0)
            result["number_of_eda_objects"] = result.get("objects", 0)
            results.append(result)

            print(f"OK  {result['order']}")
            print("    Series: " + (", ".join(result["series"]) or "NONE"))
            print(f"    Tests : {result['tests']}")
            if result["pdfs"]:
                print("    PDFs:")
                for pdf_name in result["pdfs"]:
                    print(f"       + {pdf_name}")
            else:
                print("    PDFs: NONE")
            if result["missing_reports"]:
                print("    MISSING PDF FOR REPORT:")
                for report_number in result["missing_reports"]:
                    print(f"       ! {report_number}")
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
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=" * 72)
    print(f"Hotovo: {len(results)} JSONů")
    if errors:
        print(f"Chyby: {len(errors)}")
    print(f"Report: {report_path}")
    print("=" * 72)

if __name__ == "__main__":

    main()