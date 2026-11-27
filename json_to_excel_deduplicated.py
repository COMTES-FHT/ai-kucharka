from pathlib import Path
import json
import re

import pandas as pd


# =========================================================
# NASTAVENÍ
# =========================================================

INPUT_FOLDER = Path(
    r"C:/Users/pmencl/Repository/ai-kucharka/results/cpf"
)

OUTPUT_FILE = Path(
    r"C:/Users/pmencl/Repository/ai-kucharka/results/cpf/crawler_tests2.xlsx"
)

# Priorita jazykových variant:
# EN má nejvyšší prioritu, následně CZ a DE.
LANGUAGE_PRIORITY = {
    "EN": 1,
    "CZ": 2,
    "DE": 3,
}


# =========================================================
# SJEDNOCENÍ NÁZVŮ SLOUPCŮ
# =========================================================

HEADER_ALIASES = {
    "heat": "heat_number",
    "heat_no": "heat_number",
    "heatnumber": "heat_number",
    "heat_number": "heat_number",

    "testcode": "test_code",
    "test_no": "test_code",
    "test_number": "test_code",
    "test_code": "test_code",

    "drawing": "drawing_number",
    "drawing_no": "drawing_number",
    "drawingnumber": "drawing_number",
    "drawing_number": "drawing_number",

    "material_name": "material",
    "material": "material",

    "order": "order_number",
    "order_no": "order_number",
    "ordernumber": "order_number",
    "order_number": "order_number",

    "report": "report_number",
    "report_no": "report_number",
    "reportnumber": "report_number",
    "report_number": "report_number",

    "comtes_job": "comtes_job_number",
    "comtes_job_no": "comtes_job_number",
    "comtes_job_number": "comtes_job_number",

    "rp0_2": "rp0_2",
    "rp02": "rp0_2",

    "temp": "temp",
    "temperature": "temp",
}


# =========================================================
# ATRIBUTY PODLE TEST SERIES
# =========================================================

SERIES_ATTRIBUTES = {
    "TENSILE": [
        "d0",
        "du",
        "l0",
        "lu",
        "rp0_2",
        "rm",
        "ag",
        "a",
        "z",
    ],

    "IMPACT": [
        "temp",
        "b",
        "w",
        "ligament",
        "ku2",
        "fracture",
    ],

    "HARDNESS": [
        "hardness_measurements",
    ],
}


# =========================================================
# NORMALIZACE NÁZVŮ
# =========================================================

def normalize_column_name(name):
    name = str(name).strip().lower()

    name = name.replace(",", "_")
    name = name.replace(".", "")
    name = name.replace(" ", "_")
    name = name.replace("-", "_")
    name = name.replace("/", "_")

    name = re.sub(r"_+", "_", name)

    return name.strip("_")


def normalize_header_name(name):
    name = normalize_column_name(name)
    return HEADER_ALIASES.get(name, name)


def normalize_series_name(series):
    if series is None:
        return ""

    return str(series).strip().upper()


# =========================================================
# ROZPOZNÁNÍ JAZYKA A DEDUPLIKACE PROTOKOLŮ
# =========================================================

def detect_language(*values):
    """
    Rozpozná jazyk podle názvu JSON souboru nebo hodnoty source.
    Očekávané příklady:
        APR2603002_CPF_EN.json
        APR2603002_CPF_DE.json
        APR2603002_CPF_CZ.json

    Jazyk musí být na konci názvu, případně před příponou.
    """

    for value in values:
        if not value:
            continue

        name = Path(str(value)).stem.upper()

        match = re.search(r"(?:^|[_\-.])(EN|CZ|DE)$", name)

        if match:
            return match.group(1)

    return None


def protocol_group_key(json_file, records):
    """
    Vytvoří identifikátor protokolu bez jazykového suffixu.

    Příklad:
        APR2603002_CPF_EN.json -> APR2603002_CPF
        APR2603002_CPF_DE.json -> APR2603002_CPF

    Cesta k nadřazené složce se zachovává, aby se nesloučily
    dva různé protokoly se stejným názvem v různých složkách.
    """

    stem = json_file.stem

    # Odstranění jazykového suffixu z názvu souboru.
    normalized_stem = re.sub(
        r"(?:[_\-.])(EN|CZ|DE)$",
        "",
        stem,
        flags=re.IGNORECASE
    )

    # Pokud jazyk není v názvu souboru, zkusíme source.
    if normalized_stem == stem and records:
        source = records[0].get("source")

        if source:
            source_stem = Path(str(source)).stem
            normalized_source = re.sub(
                r"(?:[_\-.])(EN|CZ|DE)$",
                "",
                source_stem,
                flags=re.IGNORECASE
            )

            if normalized_source != source_stem:
                normalized_stem = normalized_source

    return (
        str(json_file.parent.resolve()).lower(),
        normalized_stem.lower()
    )


def select_json_files(json_files):
    """
    Vybere maximálně jednu jazykovou variantu každého protokolu.

    Priorita:
        EN > CZ > DE

    Pokud existuje pouze jedna jazyková varianta, použije se.
    Soubory bez rozpoznaného jazyka se zachovají samostatně.
    """

    candidates = []
    selection_errors = []

    for json_file in json_files:
        try:
            records = load_json_file(json_file)
        except Exception as error:
            selection_errors.append({
                "json_file": str(json_file),
                "error": str(error),
            })
            continue

        language = detect_language(
            json_file.name,
            records[0].get("source") if records else None
        )

        key = protocol_group_key(json_file, records)

        candidates.append({
            "path": json_file,
            "records": records,
            "language": language,
            "group_key": key,
        })

    grouped = {}

    for candidate in candidates:
        key = candidate["group_key"]

        # Neznámý jazyk neslučujeme s ostatními soubory.
        if candidate["language"] is None:
            key = (
                key[0],
                key[1],
                str(candidate["path"].resolve()).lower()
            )

        grouped.setdefault(key, []).append(candidate)

    selected = []
    selection_log = []

    for group_key, variants in grouped.items():

        variants.sort(
            key=lambda item: (
                LANGUAGE_PRIORITY.get(item["language"], 99),
                str(item["path"]).lower()
            )
        )

        chosen = variants[0]
        selected.append(chosen)

        selection_log.append({
            "protocol": chosen["path"].stem,
            "selected_language": chosen["language"] or "UNKNOWN",
            "selected_file": str(chosen["path"]),
            "available_variants": " | ".join(
                f'{item["language"] or "UNKNOWN"}: {item["path"].name}'
                for item in variants
            ),
            "discarded_variants": " | ".join(
                item["path"].name
                for item in variants[1:]
            ),
        })

    selected.sort(key=lambda item: str(item["path"]).lower())

    return selected, selection_log, selection_errors


# =========================================================
# NORMALIZACE HODNOT
# =========================================================

def clean_text(value):
    if value is None:
        return None

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    text = str(value).strip()

    if not text:
        return None

    return text


def convert_value(value):
    """
    Převede jednoduché hodnoty na čísla.
    Identifikátory a složené hodnoty zůstanou textem.
    """

    if value is None:
        return None

    if isinstance(value, (int, float, bool)):
        return value

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    text = str(value).strip()

    if not text:
        return None

    if re.fullmatch(r"-?\d+", text):
        try:
            return int(text)
        except ValueError:
            pass

    if re.fullmatch(r"-?\d+[,.]\d+", text):
        try:
            return float(text.replace(",", "."))
        except ValueError:
            pass

    return text


def join_values(values):
    cleaned = []

    for value in values:
        value = clean_text(value)

        if value is not None:
            cleaned.append(value)

    if not cleaned:
        return None

    cleaned = list(dict.fromkeys(cleaned))

    if len(cleaned) == 1:
        return cleaned[0]

    return " | ".join(cleaned)


# =========================================================
# NORMALIZACE HLAVIČKY
# =========================================================

def normalize_header(header):
    result = {}

    for key, value in header.items():

        normalized_key = normalize_header_name(key)

        if isinstance(value, list):

            if not value:
                result[normalized_key] = None
                continue

            if all(isinstance(item, dict) for item in value):

                nested = {}

                for item in value:
                    for nested_key, nested_value in item.items():

                        nested_key = normalize_header_name(nested_key)

                        nested.setdefault(
                            nested_key,
                            []
                        ).append(nested_value)

                for nested_key, nested_values in nested.items():
                    result[nested_key] = join_values(nested_values)

            else:
                result[normalized_key] = join_values(value)

        elif isinstance(value, dict):

            for nested_key, nested_value in value.items():

                nested_key = normalize_header_name(nested_key)

                result[nested_key] = clean_text(nested_value)

        else:
            result[normalized_key] = clean_text(value)

    return result


# =========================================================
# NAČTENÍ JSONŮ
# =========================================================

def load_json_file(path):
    """
    Podporuje:
    - jeden JSON objekt
    - seznam JSON objektů
    """

    with path.open(
        "r",
        encoding="utf-8-sig"
    ) as file:

        data = json.load(file)

    if isinstance(data, dict):
        return [data]

    if isinstance(data, list):
        return data

    raise ValueError(
        "JSON neobsahuje objekt ani seznam objektů."
    )


# =========================================================
# POMOCNÉ FUNKCE
# =========================================================

def get_series_attributes(test_series):
    series = normalize_series_name(test_series)
    return SERIES_ATTRIBUTES.get(series, [])


def normalize_specimen_data(specimen_data):
    """
    Normalizuje všechny atributy konkrétního specimen.
    Žádný atribut z JSON se nezahazuje.
    """

    result = {}

    for key, value in specimen_data.items():

        normalized_key = normalize_header_name(key)

        if normalized_key == "specimen":
            continue

        result[normalized_key] = convert_value(value)

    return result


# =========================================================
# VSTUPNÍ SOUBORY A VÝBĚR JAZYKOVÉ VARIANTY
# =========================================================

all_json_files = sorted(
    INPUT_FOLDER.rglob("*.json")
)

if not all_json_files:
    raise FileNotFoundError(
        f"Ve složce {INPUT_FOLDER} nebyly nalezeny JSON soubory."
    )

selected_files, selection_log, selection_errors = select_json_files(
    all_json_files
)


# =========================================================
# HLAVNÍ TRANSFORMACE
# =========================================================

rows = []
sources = []
methods_output = []
errors = list(selection_errors)

for selected_file in selected_files:

    json_file = selected_file["path"]
    records = selected_file["records"]
    language = selected_file["language"]

    for record_index, record in enumerate(records, start=1):

        source = record.get("source")

        header = record.get("header") or {}
        methods = record.get("methods") or []
        tests = record.get("tests") or {}

        customer_requirement = record.get(
            "customer_requirement"
        )

        # ---------------------------------------------
        # HLAVIČKA
        # ---------------------------------------------

        normalized_header = normalize_header(header)

        # ---------------------------------------------
        # METODY
        # ---------------------------------------------

        methods_by_series = {}

        for method in methods:

            test_series = method.get("test_series")

            if not test_series:
                continue

            series_key = normalize_series_name(test_series)

            methods_by_series[series_key] = method

            methods_output.append({

                "source": source,
                "language": language,

                "test_series": test_series,

                "method_name": method.get("name"),

                "method_identification": method.get(
                    "identification"
                ),

                "method_specimen_type": method.get(
                    "specimen_type"
                ),

            })

        # ---------------------------------------------
        # PŘEHLED ZDROJE
        # ---------------------------------------------

        sources.append({

            "source": source,
            "language": language,

            "json_file": str(json_file),

            **normalized_header,

            "customer_requirement": customer_requirement,

        })

        # ---------------------------------------------
        # TESTY
        # ---------------------------------------------

        for test_series, specimens in tests.items():

            if not specimens:
                continue

            series_key = normalize_series_name(test_series)

            method = methods_by_series.get(
                series_key,
                {}
            )

            method_name = method.get("name")

            method_identification = method.get(
                "identification"
            )

            method_specimen_type = method.get(
                "specimen_type"
            )

            series_attributes = get_series_attributes(
                test_series
            )

            # -----------------------------------------
            # JEDEN SPECIMEN = JEDEN ŘÁDEK
            # -----------------------------------------

            for specimen_index, specimen_data in enumerate(
                specimens,
                start=1
            ):

                if not isinstance(specimen_data, dict):
                    continue

                specimen = (
                    specimen_data.get("Specimen")
                    or specimen_data.get("specimen")
                )

                test_results = normalize_specimen_data(
                    specimen_data
                )

                # Zajistí existenci všech atributů
                # příslušných konkrétní testovací sérii.

                for attribute in series_attributes:
                    test_results.setdefault(attribute, None)

                row = {

                    # Identifikace
                    "source": source,
                    "json_file": str(json_file),
                    "language": language,

                    # Společná hlavička
                    **normalized_header,

                    # Testovací série a metoda
                    "test_series": test_series,
                    "method_name": method_name,
                    "method_identification": method_identification,
                    "method_specimen_type": method_specimen_type,

                    # Konkrétní specimen
                    "specimen": specimen,

                    # Výsledky konkrétního specimen
                    **test_results,

                    # Zákaznický požadavek
                    "customer_requirement": customer_requirement,

                }

                row["test_id"] = (
                    f"{source}"
                    f"|{test_series}"
                    f"|{specimen or specimen_index}"
                    f"|{specimen_index}"
                )

                rows.append(row)


# =========================================================
# DATAFRAMES
# =========================================================

tests_df = pd.DataFrame(rows)
sources_df = pd.DataFrame(sources)
methods_df = pd.DataFrame(methods_output)
errors_df = pd.DataFrame(errors)
selection_df = pd.DataFrame(selection_log)

if tests_df.empty:
    raise ValueError(
        "Nebyl nalezen žádný test/specimen."
    )


# =========================================================
# POŘADÍ SLOUPCŮ
# =========================================================

preferred_columns = [

    # Identifikace
    "test_id",
    "source",
    "json_file",
    "language",

    # Hlavička
    "title",
    "comtes_job_number",
    "report_number",
    "order_number",
    "job_number",
    "test_code",
    "heat_number",
    "drawing_number",
    "material",
    "appendices",
    "order_received",
    "test_date",
    "report_date",

    # Testovací metoda
    "test_series",
    "method_name",
    "method_identification",
    "method_specimen_type",

    # Specimen
    "specimen",

    # Zákaznický požadavek
    "customer_requirement",

    # Společné výsledky
    "temp",

    # TENSILE
    "d0",
    "du",
    "l0",
    "lu",
    "rp0_2",
    "rm",
    "ag",
    "a",
    "z",

    # IMPACT
    "b",
    "w",
    "ligament",
    "ku2",
    "fracture",

    # HARDNESS
    "hardness_measurements",
]

for column in preferred_columns:
    if column not in tests_df.columns:
        tests_df[column] = None

extra_columns = sorted([
    column
    for column in tests_df.columns
    if column not in preferred_columns
])

tests_df = tests_df[
    preferred_columns + extra_columns
]


# =========================================================
# SEŘAZENÍ
# =========================================================

sort_columns = [
    column
    for column in [
        "comtes_job_number",
        "report_number",
        "test_series",
        "specimen",
    ]
    if column in tests_df.columns
]

if sort_columns:
    tests_df = tests_df.sort_values(
        by=sort_columns,
        na_position="last"
    )

tests_df = tests_df.reset_index(drop=True)


# =========================================================
# KONTROLA ATRIBUTŮ
# =========================================================

validation_rows = []

for _, row in tests_df.iterrows():

    series = normalize_series_name(
        row.get("test_series")
    )

    required_attributes = get_series_attributes(series)

    missing_attributes = [
        attribute
        for attribute in required_attributes
        if pd.isna(row.get(attribute))
    ]

    validation_rows.append({

        "test_id": row.get("test_id"),
        "source": row.get("source"),
        "language": row.get("language"),
        "test_series": row.get("test_series"),
        "specimen": row.get("specimen"),

        "missing_attributes": ", ".join(
            missing_attributes
        ),

        "missing_count": len(missing_attributes),

    })

validation_df = pd.DataFrame(validation_rows)


# =========================================================
# EXPORT DO EXCELU
# =========================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    tests_df.to_excel(
        writer,
        sheet_name="Tests",
        index=False
    )

    sources_df.to_excel(
        writer,
        sheet_name="Sources",
        index=False
    )

    methods_df.to_excel(
        writer,
        sheet_name="Methods",
        index=False
    )

    validation_df.to_excel(
        writer,
        sheet_name="Validation",
        index=False
    )

    selection_df.to_excel(
        writer,
        sheet_name="Language selection",
        index=False
    )

    if not errors_df.empty:
        errors_df.to_excel(
            writer,
            sheet_name="Errors",
            index=False
        )

    # ---------------------------------------------
    # FORMÁTOVÁNÍ
    # ---------------------------------------------

    for sheet_name, worksheet in writer.sheets.items():

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column_cells in worksheet.columns:

            max_length = 0

            for cell in column_cells:

                value = (
                    ""
                    if cell.value is None
                    else str(cell.value)
                )

                max_length = max(
                    max_length,
                    len(value)
                )

            column_letter = column_cells[0].column_letter

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max(max_length + 2, 10),
                45
            )


# =========================================================
# VÝSTUPNÍ KONTROLA
# =========================================================

print()
print("HOTOVO")
print("-" * 50)

print(f"Všech JSON souborů: {len(all_json_files)}")
print(f"Vybraných JSON souborů: {len(selected_files)}")
print(f"Vynechaných jazykových variant: {len(all_json_files) - len(selected_files)}")
print(f"Testů / specimenů: {len(tests_df)}")
print(f"Zdrojových dokumentů: {len(sources_df)}")
print(f"Metod: {len(methods_df)}")
print(f"Chyb při načítání: {len(errors_df)}")

print()

if not validation_df.empty:

    invalid_count = (
        validation_df["missing_count"] > 0
    ).sum()

    print(
        f"Specimenů s chybějícími atributy: {invalid_count}"
    )

    print(
        f"Specimenů bez chybějících atributů: "
        f"{len(validation_df) - invalid_count}"
    )

print()
print("Vybrané jazykové varianty:")

for item in selection_log:
    print(
        f'  {item["protocol"]}: '
        f'{item["selected_language"]} '
        f'({item["selected_file"]})'
    )

print()
print("Excel vytvořen:")
print(OUTPUT_FILE)
