# Výstupy a jejich použití

Po dokončení zpracování jsou výsledky uloženy do složky nastavené pomocí `root_output`.

Pro každý zpracovaný celek vzniká samostatný soubor `.json`.

Například:

```text
results/
└── Company123/
    ├── ZAK001.json
    └── ZAK002.json
```

## Formát `.json`

`.json` je textový formát, který lze otevřít v libovolném editoru nebo načíst v dalších programech. Každý soubor obsahuje:

```json
{
  "data_class": "Company123Data",
  "root": "data/Company123/ZAK001",
  "order_name": "ZAK001",
  "file_names": ["data/Company123/ZAK001/Zakazka20261558126575.docx"],
  "metadata": {"original_name": ["..."], "converted_name": ["..."], "base_name": ["..."], "type": ["word"]},
  "results": {
    "Číslo zakázky": [
      {"value": "ZAK-2026-001", "source": "data/Company123/ZAK001/Zakazka20261558126575.docx"}
    ]
  }
}
```

- `data_class` – implementace, která soubor vytvořila,
- `root`, `order_name` – zpracovaná složka a název zakázky,
- `file_names`, `metadata` – nalezené dokumenty,
- `results` – získané informace; jejich struktura závisí na implementaci.

Implementace může nastavit `save_envelope = False`; pak soubor obsahuje pouze obsah `results`.

V Pythonu lze výsledek načíst zpět:

```python
from ai_kucharka.company123 import Company123Data

data = Company123Data.load("results/Company123/ZAK001.json")
```

## Log

Problémy, které nezastaví zpracování (nečitelný soubor, nepovedený převod, chybějící tabulka, …), se zapisují do logu. Každé spuštění crawleru vytvoří nový soubor ve složce `logs`, pojmenovaný podle data a času spuštění:

```text
logs/
├── log_2026-12-04_09-15-02.jsonl
└── log_2026-12-04_14-40-37.jsonl
```

Logy předchozích spuštění se tedy nepřepisují ani nesměšují. Staré soubory lze kdykoliv smazat.

Soubor je ve formátu `.jsonl`: každý řádek je jeden záznam ve formátu `.json`:

```json
{"message": "Unreadable file", "file": "data/Company123/ZAK001/Zakazka.docx", "type": "unreadable_file"}
```

- `message` – popis problému,
- `type` – druh problému, slouží k seskupení záznamů,
- `file` – dokument, kterého se záznam týká,
- případně další pole podle implementace (např. `error`).

Pro hromadné procházení se hodí načíst log do tabulky:

```python
import pandas as pd

log = pd.read_json("logs/log_2026-12-04_14-40-37.jsonl", lines=True)
log["type"].value_counts()
```

Pokud je zakázka již zpracovaná a `overwrite = false`, výsledek se pouze načte a do logu se pro ni nic nezapíše.

## Analýza výsledků

Pro další práci s výsledky ukázkových dat slouží notebook:

```text
scripts/Company123/analysis.ipynb
```

Notebook načte vytvořené `.json` soubory, zobrazí je v přehledné tabulce (jeden řádek pro každou zakázku) a uloží ji do Excelu `results.xlsx` ve složce `root_output`. Lze jej použít jako vzor pro analýzu vlastních dat.

Notebook se otevře příkazem:

```bash
jupyter notebook scripts/Company123
```

![Tabulka výsledků Company123](images/results123.png)
