# Krok za krokem

Postup přípravy crawleru pro dokumenty nové firmy. V ukázkách je nová firma pojmenována `moje_firma`, jako vzor slouží implementace `ai_kucharka/company456`.

!!! tip "Nové soubory místo úprav"
    Vytvářejte nové soubory a složky a neupravujte soubory, které jsou součástí projektu (ukázkové implementace, konfigurace a notebooky). Při aktualizaci příkazem `git pull` pak nevzniknou konflikty.

## Krok 1: Prohlédnout dokumenty

Než začnete psát kód, projděte několik zakázek a pro každou hledanou informaci si poznamenejte:

- **ve kterých dokumentech je** (objednávka, protokol, …) a které dokumenty naopak použít nechcete (faktury, …),
- **jak je zapsaná**: v odstavci `Popisek: hodnota`, v tabulce vedle popisku, nebo jako sloupec tabulky s více řádky,
- **jaké má varianty popisků**, například `Zákazník`, `Odběratel` a `Customer`.

Podle zápisu zvolíte funkci pro hledání, viz [Jakou funkci použít](implementation.md#jakou-funkci-pouzit).

## Krok 2: Vytvořit složku implementace

Zkopírujte složku `ai_kucharka/company456` do `ai_kucharka/moje_firma`:

```text
ai_kucharka/moje_firma/
├── __init__.py
├── config.py
└── data.py
```

## Krok 3: Popisky

V `config.py` upravte slovníky s hledanými popisky a jejich variantami podle poznámek z kroku 1.

## Krok 4: Třída

V `data.py` přejmenujte třídu na `MojeFirmaData` a upravte ji pro své dokumenty, viz [Implementace](implementation.md).

## Krok 5: `__init__.py`

Upravte import na novou třídu:

```python
from .data import MojeFirmaData
```

## Krok 6: Konfigurace

Dokumenty každé zakázky musí být v samostatné složce uvnitř hlavní vstupní složky. Uvnitř složky zakázky mohou být dokumenty libovolně rozdělené do podsložek.

```text
Zakazky/
├── Zakazka_001/
│   ├── Objednavka.docx
│   └── Protokoly/Protokol.xlsx
└── Zakazka_002/
    └── Objednavka.doc
```

Zpracují se dokumenty Word (`.docx`, `.docm`, `.doc`) a Excel (`.xlsx`, `.xlsm`, `.xls`). Starší `.doc` a `.xls` se nejprve převedou na nové formáty, k čemuž je na Windows potřeba MS Office a na Linuxu a Macu [LibreOffice](https://www.libreoffice.org/).

Vytvořte `configs/moje_firma.local.toml` (soubory `.local.toml` git ignoruje):

```toml
data_class = "ai_kucharka.moje_firma.MojeFirmaData"
root_input = "C:/Data/Zakazky"
root_output = "results/MojeFirma"
auxiliary_folder = "auxiliary"
orders_skip = []
overwrite = true
```

| Hodnota | Význam |
|---------|--------|
| `data_class` | Implementace, která určuje, co se v dokumentech hledá. |
| `root_input` | Hlavní složka se složkami zakázek. |
| `root_output` | Složka pro výsledky, vytvoří se automaticky. |
| `auxiliary_folder` | Pomocná složka pro převedené dokumenty `.doc` a `.xls`. |
| `orders_skip` | Volitelně: seznam složek zakázek, které se mají přeskočit. |
| `overwrite` | Volitelně: `true` zpracuje znovu i zakázky, pro které již výsledek existuje. Výchozí `false`. |

Relativní cesty se vztahují ke složce, ze které se crawler spouští. Cesty zapisujte s dopřednými lomítky `/`, i na Windows. Při ladění se hodí `overwrite = true`, aby se zakázky po každé změně kódu zpracovaly znovu.

## Krok 7: Spuštění a kontrola

Nejprve spusťte crawler jen na jedné nebo dvou zakázkách:

```
ai-kucharka --config configs/moje_firma.local.toml Zakazka_001 Zakazka_002
```

Zkontrolujte:

- výsledky v `results/MojeFirma/*.json` – jsou nalezeny všechny hodnoty a ze správných dokumentů (`source`)?
- soubor `log.jsonl` – varování o nečitelných nebo nepřevedených dokumentech,
- chybějící hodnoty – pokud nějaká chybí, podívejte se, co crawler v dokumentu „vidí“:

```python
import logging

from ai_kucharka.core import ExcelFile, WordFile

file = WordFile("C:/Data/Zakazky/Zakazka_001/Objednavka.docx", logging.getLogger())
print(file.get_paragraphs())
for table in file.tables:
    print(table.table)
```

Častou příčinou je popisek, který se v dokumentu liší (překlep, jiné slovo); stačí jej přidat do seznamu variant v `config.py`.

Teprve když výsledky odpovídají, spusťte crawler na všech zakázkách. Zpracování velkého množství zakázek může trvat dlouho, crawler lze proto spustit na pozadí skriptem, který přijímá stejné parametry a použije `.venv` automaticky:

=== "Windows"

    ```
    .\convert.ps1 --config configs\moje_firma.local.toml
    ```

=== "Linux, Mac"

    ```
    ./convert.sh --config configs/moje_firma.local.toml
    ```

Výpis se ukládá do souborů `output.log` a `error.log`. Průběh zpracování (procenta) se zapisuje do `error.log`, takže tento soubor není prázdný ani při úspěšném běhu.

## Krok 8: Analýza výsledků

Zkopírujte `scripts/Company456/analysis.ipynb` do `scripts/MojeFirma/analysis.ipynb` a upravte v něm název třídy, konfigurační soubor a sestavení tabulky podle struktury vašeho `self.info`.
