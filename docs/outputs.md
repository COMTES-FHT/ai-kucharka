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

<!-- OBRÁZEK: Složka results s vytvořenými .json soubory -->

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

Výjimkou je implementace CPF, která ukládá pouze obsah `results`, viz [COMTES](comtes.md).

V Pythonu lze výsledek načíst zpět:

```python
from ai_kucharka.company123 import Company123Data

data = Company123Data.load("results/Company123/ZAK001.json")
```

## Analýza výsledků

Pro další práci s výsledky ukázkových dat slouží notebook:

```text
scripts/Company123_Analysis/analysis.ipynb
```

Notebook načte vytvořené `.json` soubory, zobrazí je v přehledné tabulce (jeden řádek pro každou zakázku) a uloží ji do Excelu `results.xlsx`. Lze jej použít jako vzor pro analýzu vlastních dat.

Pro spuštění notebooku je potřeba nainstalovat Jupyter:

```bash
uv pip install jupyter
jupyter notebook scripts/Company123_Analysis
```

<!-- OBRÁZEK: Screenshot otevřeného analysis.ipynb a zobrazených výsledků -->
