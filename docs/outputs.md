# Výstupy a jejich použití

Po dokončení zpracování jsou výsledky uloženy do složky nastavené pomocí `root_output`.

Pro každý zpracovaný celek vzniká samostatný soubor `.json`.

Například:

```text
results/
└── Company123/
    ├── Zakazka001.json
    ├── Zakazka002.json
    └── Zakazka003.json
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

## Kontrola výstupů

Po dokončení crawleru stačí zkontrolovat výstupní složku a ověřit, že pro očekávané položky vznikly odpovídající `.json` soubory.

## Analýza výsledků

Pro podrobnější kontrolu a další zpracování slouží notebook:

```text
scripts/COMTES_Analysis/analysis.ipynb
```

`analysis.ipynb` načítá vytvořené `.json` soubory a umožňuje získaná data dále zpracovat, kontrolovat, analyzovat a zobrazit v přehlednější podobě.

Výsledná data lze podle potřeby připravit také pro další použití, například export do Excelu.

Celý proces lze zjednodušeně znázornit:

```text
Word / Excel
      ↓
   Crawler
      ↓
    .json
      ↓
analysis.ipynb
      ↓
Zpracování a analýza výsledků
```

<!-- OBRÁZEK: Screenshot otevřeného analysis.ipynb a zobrazených výsledků -->
