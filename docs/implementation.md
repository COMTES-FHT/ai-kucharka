# Implementace

Implementace firmy je třída odvozená od `Data` v souboru `ai_kucharka/<firma>/data.py`. Tato část popisuje, jak ji napsat, v pořadí, v jakém crawler volá její metody (viz [Architektura](architecture.md#prubeh-zpracovani-jedne-zakazky)). Ukázky vychází z implementace `ai_kucharka/company456` a jejích dokumentů ze [Složitějšího příkladu](company456.md); celá implementace je na [konci stránky](#cela-implementace-company456).

## Kostra třídy

```python
import logging
from typing import Any

from ..core.data import Data, ExcelFile, Info, WordFile


class MojeFirmaData(Data):
    excel_file_cls = ExcelFile
    word_file_cls = WordFile

    def __init__(self, root: str, order_name: str, logger: logging.Logger) -> None:
        super().__init__(root, order_name, logger)
        self.info: dict[str, Any] = {}

    def extract_file_information(self, file: ExcelFile | WordFile) -> None:
        pass
```

- `excel_file_cls`, `word_file_cls` – třídy, kterými se načítají Excel a Word dokumenty. Obvykle stačí `ExcelFile` a `WordFile`; vlastní potomky lze vytvořit pro [vlastní metody hledání](#vlastni-metody-hledani).
- `__init__` – volá `super().__init__` a připraví prázdnou strukturu `self.info`, do které se ukládají výsledky.
- `extract_file_information` – jediná povinná metoda, volá se pro každý dokument zakázky.

Uvnitř metod jsou k dispozici atributy `self.order_name` (název složky zakázky), `self.root` (cesta k ní) a `self.logger` (zápis do [logu](outputs.md#log)).

## Struktura výsledků

`self.info` je obyčejný slovník a jeho strukturu určuje implementace. Vyplatí se ji navrhnout předem podle toho, jak se budou výsledky dále používat.

- **Jedna hodnota z více dokumentů** – stejná informace (například zákazník) může být ve více dokumentech, nebo se v nich může lišit. Ukládejte proto seznam hodnot, každou s cestou k dokumentu, ze kterého pochází, pomocí [`Info`](#info).
- **Tabulky** – řádky tabulky ukládejte jako seznam slovníků, jeden slovník pro každý řádek.
- **Skupiny údajů** – údaje, které patří k sobě (hlavička protokolu a jeho výsledky), ukládejte do jednoho slovníku.

`Company456` kombinuje všechny tři případy:

```python
self.info = {
    "order": {                          # údaje o zakázce, každý jako seznam Info
        "customer": [Info(value="Strojírny Pokorný s.r.o.", source=".../Objednavka.docx")],
        "material": [Info(value="S355J2", source=".../Objednavka.docx")],
    },
    "protocols": [                      # jeden slovník pro každý protokol
        {
            "source": ".../Protokol_tah.xlsx",
            "protocol_number": "P-2025-101",
            "material": "S355J2+N",
            "results": [                # jeden slovník pro každý vzorek
                {"specimen": "101-1", "tensile_strength": 521},
            ],
        },
    ],
}
```

Jednodušší `Company123` ukládá jen `{popisek: [Info, ...]}`.

### `Info`

Hodnota spolu s cestou k dokumentu, ze kterého pochází. Jde o obyčejný slovník, takže se ukládá do `.json` bez dalších úprav.

```python
Info(value="S355J2", source=file.name)  # {'value': 'S355J2', 'source': 'data/.../Objednavka.docx'}
```

`file.name` je cesta k původnímu dokumentu, u převedených `.doc` a `.xls` k originálu, ne k převedené kopii.

## Výběr dokumentů

Metoda `use_file` rozhodne, zda se z dokumentu mají získávat informace. Bez ní se použijí všechny Word a Excel dokumenty zakázky. Hodí se pro dokumenty, které obsahují stejné popisky jako hledané dokumenty, ale jiné hodnoty, například faktury:

```python
def use_file(self, file: ExcelFile | WordFile) -> bool:
    return "faktura" not in os.path.basename(file.name).lower()
```

Rozhodovat lze podle názvu (`file.name`), typu (`isinstance(file, WordFile)`) i obsahu dokumentu. Pokud nepoužitelné dokumenty neobsahují hledané popisky, `use_file` není potřeba – nic se z nich nezíská.

## Hledání informací

V metodě `extract_file_information` se pomocí funkcí dokumentu `file` hledají informace a ukládají se do `self.info`:

```python
def extract_file_information(self, file: ExcelFile | WordFile) -> None:
    if isinstance(file, WordFile):
        for key, value in file.find_labelled_paragraphs(ORDER_LABELS):
            self.info["order"][key].append(Info(value=clean_value(value), source=file.name))

    header = file.find_labelled_block(PROTOCOL_LABELS)
    if len(header) == 0:
        return
    results = file.find_labelled_table(RESULT_COLUMNS)
    self.info["protocols"].append({"source": file.name, **header, "results": results})
```

Hledané popisky a jejich varianty jsou ve slovnících v `config.py`, kde klíč je název, pod kterým se hodnota uloží:

```python
ORDER_LABELS = {
    "customer": ["Zákazník", "Odběratel", "Customer"],
    "material": ["Materiál", "Material"],
}
```

Popisky se porovnávají bez ohledu na velikost písmen, mezery navíc a dvojtečky na začátku a konci. Jinak musí odpovídat přesně, proto je vhodné uvádět všechny varianty.

### Jakou funkci použít

| Jak je informace zapsaná | Funkce | Word | Excel |
|--------------------------|--------|:----:|:-----:|
| Odstavec `Popisek: hodnota` | [`find_labelled_paragraphs`](#find_labelled_paragraphs) | ✓ | – |
| Buňka s hodnotou vedle buňky s popiskem | [`find_values_next_to_labels`](#find_values_next_to_labels) | ✓ | ✓ |
| Několik řádků `popisek \| hodnota` pod sebou | [`find_labelled_block`](#find_labelled_block) | ✓ | ✓ |
| Tabulka se záhlavím a řádky (např. vzorky) | [`find_labelled_table`](#find_labelled_table) | ✓ | ✓ |
| Blok buněk bez dalšího zpracování | [`find_blocks`](#find_blocks) | ✓ | ✓ |
| Cokoli jiného | [`get_paragraphs`](#get_paragraphs), [`tables`](#tables), [`load_sheet`](#load_sheet) | | |

Funkce pro tabulky prochází všechny tabulky Word dokumentu a u Excelu první list.

### `find_labelled_paragraphs`

Pouze Word. Najde odstavce ve tvaru `Popisek: hodnota` a vrátí dvojice `(klíč, hodnota)` v pořadí v dokumentu; odstavce s jinými popisky přeskočí.

```text
Zákazník: Strojírny Pokorný s.r.o.
Materiál: S355J2
```

```python
file.find_labelled_paragraphs({
    "customer": ["Zákazník", "Odběratel", "Customer"],
    "material": ["Materiál", "Material"],
})
# [('customer', 'Strojírny Pokorný s.r.o.'), ('material', 'S355J2')]
```

Jiný oddělovač než dvojtečku lze nastavit parametrem `separator`. Hodnoty jsou text, k převodu čísel slouží [`clean_value`](#clean_value).

### `find_values_next_to_labels`

Najde buňky s popiskem a vrátí hodnotu v buňce vpravo. S `adjacent=False` vrátí první neprázdnou buňku vpravo, což se hodí, když jsou mezi popiskem a hodnotou prázdné buňky.

| | |
|---|---|
| Materiál | S355J2+N |
| Norma | ČSN EN ISO 6892-1 |

```python
file.find_values_next_to_labels(["Materiál", "Norma"])
# ['S355J2+N', 'ČSN EN ISO 6892-1']
```

Vrací seznam všech nalezených hodnot bez rozlišení popisku. Pro více popisků najednou je proto vhodnější `find_labelled_block`.

### `find_labelled_block`

Přečte blok řádků `popisek | hodnota`. Blok začíná buňkou s popiskem **prvního klíče** a pokračuje dolů do prvního prázdného řádku. Řádky se známými popisky se uloží pod klíčem, ostatní pod původním popiskem.

| | |
|---|---|
| Číslo protokolu | P-2025-101 |
| Revize | 1 |
| Materiál | S355J2+N |
| Teplota zkoušky [°C] | 23 |

```python
file.find_labelled_block({
    "protocol_number": ["Číslo protokolu", "Protocol number"],
    "material": ["Materiál", "Material"],
    "temperature": ["Teplota zkoušky [°C]"],
})
# {'protocol_number': 'P-2025-101', 'Revize': 1, 'material': 'S355J2+N', 'temperature': 23}
```

Hodnoty jsou vyčištěné funkcí [`clean_value`](#clean_value), prázdné hodnoty se vynechají. Pokud blok nenajde, vrátí prázdný slovník.

### `find_labelled_table`

Přečte tabulku, jejíž záhlaví začíná popiskem **prvního klíče**. Každý řádek vrátí jako slovník; sloupce se známými názvy se uloží pod klíčem, ostatní pod původním názvem. Tabulka pokračuje dolů do první prázdné buňky v prvním sloupci.

| Vzorek | Rp0,2 [MPa] | Rm [MPa] | A [%] |
|--------|-------------|----------|-------|
| 101-1 | 372 | 521 | 26,5 |
| 101-2 | 368 | 517 | 27,1 |

```python
file.find_labelled_table({
    "specimen": ["Vzorek", "Specimen"],
    "tensile_strength": ["Rm [MPa]", "Tensile strength [MPa]"],
})
# [{'specimen': '101-1', 'Rp0,2 [MPa]': 372, 'tensile_strength': 521, 'A [%]': 26.5},
#  {'specimen': '101-2', 'Rp0,2 [MPa]': 368, 'tensile_strength': 517, 'A [%]': 27.1}]
```

Hodnoty jsou vyčištěné funkcí [`clean_value`](#clean_value), prázdné buňky jsou `None`. Vrací řádky ze všech nalezených tabulek.

### `find_blocks`

Najde v každé tabulce blok buněk začínající buňkou s jedním z popisků a vrátí jej jako `pandas.DataFrame` bez záhlaví. Blok pokračuje dolů do první prázdné buňky ve sloupci popisku a doprava do posledního neprázdného sloupce. Hodí se, když potřebujete blok zpracovat po svém.

```python
file.find_blocks(["Vzorek"])[0]
#         0            1         2      3
# 0  Vzorek  Rp0,2 [MPa]  Rm [MPa]  A [%]
# 1   101-1          372       521   26.5
# 2   101-2          368       517   27.1
```

### `find_rows`

Vybere sloupce z tabulek, jejichž záhlaví je ve známém řádku `header_row`. Alternativní názvy sloupce se zadávají jako n-tice, parametrem `skip_rows` lze přeskočit řádky pod záhlavím (například jednotky). Vrací všechny řádky s neprázdným prvním sloupcem až do konce tabulky. Pokud se záhlaví v různých dokumentech posouvá, je vhodnější `find_labelled_table`.

```python
file.find_rows(["Vzorek", ("Rm [MPa]", "Tensile strength [MPa]")], header_row=8)
```

### `get_paragraphs`

Pouze Word. Vrátí text všech neprázdných odstavců mimo tabulky, například pro hledání podle vlastních pravidel.

```python
file.get_paragraphs()
# ['Objednávka zkoušek', ..., 'Číslo zakázky: ZAK-2025-101', 'Zákazník: Strojírny Pokorný s.r.o.', ...]
```

### `tables`

Seznam všech tabulek dokumentu, obsah tabulky je v `table.table` jako pole buněk. Hodí se hlavně pro ladění.

```python
for table in file.tables:
    print(table.table)
```

### `load_sheet`

Pouze Excel. Načte list jako `pandas.DataFrame`. Názvy listů jsou v `file.sheet_names`, všechny listy najednou načte `file.load_sheets()`. Hodí se pro data na jiném než prvním listu, ve kterém funkce pro tabulky nehledají.

```python
sheet = file.load_sheet(file.sheet_names[1])
```

!!! warning "První řádek listu"
    Excel se načítá knihovnou `pandas`, která první řádek listu použije jako záhlaví. Funkce pro tabulky jej proto nevidí a popisky v prvním řádku listu nenajdou.

### Vlastní metody hledání

Pokud se stejný postup opakuje nebo je složitější, lze jej přesunout do vlastního potomka `WordFile` nebo `ExcelFile` a nastavit jej v `word_file_cls` nebo `excel_file_cls`. Dokument `file` je pak instancí této třídy:

```python
class MojeFirmaExcelFile(ExcelFile):
    def get_results(self) -> list[dict[str, Any]]:
        rows = self.find_labelled_table(RESULT_COLUMNS)
        return [row for row in rows if row["specimen"] is not None]


class MojeFirmaData(Data):
    excel_file_cls = MojeFirmaExcelFile
    word_file_cls = WordFile

    def extract_file_information(self, file: ExcelFile | WordFile) -> None:
        if isinstance(file, MojeFirmaExcelFile):
            self.info["results"] += file.get_results()
```

Vzorem je `DenikyExcelFile` v `ai_kucharka/comtes/deniky.py`.

## Čištění hodnot

Funkce z `ai_kucharka.utils`. `find_labelled_block` a `find_labelled_table` je používají automaticky, u ostatních funkcí je lze použít ručně.

### `clean_value`

Převede hodnotu na hodnotu vhodnou pro `.json`: sjednotí mezery, převede čísla zapsaná textem (i s desetinnou čárkou) na čísla, data na text ve formátu ISO a prázdné hodnoty (`""`, `-`, `n/a`, `na`) na `None`.

```python
clean_value(" 642,5 ")       # 642.5
clean_value("-")             # None
clean_value("  S355   J2 ")  # 'S355 J2'
```

### `parse_number`

Převede text s číslem na číslo, jiné hodnoty vrátí beze změny: `parse_number("1,5")` vrátí `1.5`.

### `split_unit`

Rozdělí popisek na název a jednotku v hranatých závorkách: `split_unit("Rm [MPa]")` vrátí `('Rm', 'MPa')`.

### `normalize_value`

Sjednotí zápis textu: Unicode znaky, nezlomitelné a vícenásobné mezery.

## Zpracování po projití dokumentů

Metoda `postprocess_information` se zavolá jednou po projití všech dokumentů zakázky. Hodí se pro úpravy, které potřebují informace ze všech dokumentů najednou, například odstranění duplicit nebo výběr jedné verze dokumentu. `Company456` v ní ponechává jen nejnovější revizi každého protokolu:

```python
def postprocess_information(self) -> None:
    latest = {}
    for protocol in self.info["protocols"]:
        number = protocol.get("protocol_number")
        if number not in latest or protocol.get("revision", 0) > latest[number].get("revision", 0):
            latest[number] = protocol
    self.info["protocols"] = list(latest.values())
```

## Zápis do logu

Problémy, které nemají zastavit zpracování, zapisujte do logu. Záznamy se ukládají do souboru `logs/log_<datum>_<čas>.jsonl` (viz [Log](outputs.md#log)) a lze je později hromadně projít:

```python
self.logger.warning("Protocol without results", extra={"file": file.name, "type": "no_results"})
```

Hodnota `type` slouží k seskupení záznamů stejného druhu, `file` určuje dokument.

## Ukládání výsledků

`self.info` se ukládá do `.json` automaticky, pokud obsahuje pouze slovníky, seznamy, řetězce, čísla, `None` a `Info`. Pokud obsahuje jiné objekty (například `pandas.DataFrame`), přepište metody `results_to_json()` a `results_from_json(results)`, které `self.info` převedou na uložitelné hodnoty a zpět. Vzorem je `ComtesData` v `ai_kucharka/comtes/data.py`.

## Celá implementace Company456

`config.py`:

```python
ORDER_LABELS = {
    "order_number": ["Číslo zakázky", "Order number"],
    "customer": ["Zákazník", "Odběratel", "Customer"],
    "material": ["Materiál", "Material"],
    "specimen_count": ["Počet vzorků", "Number of specimens"],
    "delivery_date": ["Termín dodání", "Delivery date"],
}

PROTOCOL_LABELS = {
    "protocol_number": ["Číslo protokolu", "Protocol number"],
    "revision": ["Revize", "Revision"],
    "material": ["Materiál", "Material"],
    "standard": ["Norma", "Standard"],
    "temperature": ["Teplota zkoušky [°C]", "Test temperature [°C]"],
    "date": ["Datum zkoušky", "Test date"],
}

RESULT_COLUMNS = {
    "specimen": ["Vzorek", "Specimen"],
    "yield_strength": ["Rp0,2 [MPa]", "Yield strength [MPa]"],
    "tensile_strength": ["Rm [MPa]", "Tensile strength [MPa]"],
    "elongation": ["A [%]", "Elongation [%]"],
}
```

`data.py`:

```python
import logging
import os
from typing import Any

from ..core.data import Data, ExcelFile, Info, WordFile
from ..utils import clean_value
from .config import ORDER_LABELS, PROTOCOL_LABELS, RESULT_COLUMNS


class Company456Data(Data):
    excel_file_cls = ExcelFile
    word_file_cls = WordFile

    def __init__(self, root: str, order_name: str, logger: logging.Logger) -> None:
        super().__init__(root, order_name, logger)
        self.info: dict[str, Any] = {
            "order": {key: [] for key in ORDER_LABELS},
            "protocols": [],
        }

    def use_file(self, file: ExcelFile | WordFile) -> bool:
        # Faktury obsahují stejné popisky jako objednávky, ale jiné hodnoty
        return "faktura" not in os.path.basename(file.name).lower()

    def extract_file_information(self, file: ExcelFile | WordFile) -> None:
        # Údaje o zakázce z odstavců "Popisek: hodnota" ve Wordu
        if isinstance(file, WordFile):
            for key, value in file.find_labelled_paragraphs(ORDER_LABELS):
                self.info["order"][key].append(Info(value=clean_value(value), source=file.name))

        # Protokol: hlavička a tabulka výsledků, ve Wordu i v Excelu
        header = file.find_labelled_block(PROTOCOL_LABELS)
        if len(header) == 0:
            return
        results = file.find_labelled_table(RESULT_COLUMNS)
        self.info["protocols"].append({"source": file.name, **header, "results": results})

    def postprocess_information(self) -> None:
        # Ponechá se jen nejnovější revize každého protokolu
        latest = {}
        for protocol in self.info["protocols"]:
            number = protocol.get("protocol_number")
            if number not in latest or protocol.get("revision", 0) > latest[number].get("revision", 0):
                latest[number] = protocol
        for protocol in self.info["protocols"]:
            if protocol not in latest.values():
                self.logger.info("Old revision skipped", extra={"file": protocol["source"], "type": "old_revision"})
        self.info["protocols"] = list(latest.values())
```
