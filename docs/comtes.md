# COMTES

Implementace pro COMTES pracují s interními daty, která nejsou součástí repozitáře. Jejich konfigurace (`configs/*.local.toml`) proto nejsou sdílené.

| Implementace | Třída | Spuštění |
|--------------|-------|----------|
| Zakázky | `ai_kucharka.comtes.ComtesData` | `ai-kucharka --config configs/comtes.local.toml` |
| CPF protokoly | `ai_kucharka.cpf.CPFData` | `python -m scripts.CPF.convert_cpf` (konfigurace `configs/cpf.local.toml`) |
| Deníky | `ai_kucharka.comtes.DenikyData` | `python -m scripts.COMTES_Deniky.convert_deniky` |

Skripty ve složce `scripts` se spouští z kořenové složky projektu.

## Zakázky

Výsledky zakázek zpracovává notebook `scripts/COMTES_Analysis/analysis.ipynb`. Načte výsledky ze složky `root_output` konfigurace `configs/comtes.local.toml`, převede materiály a chemické složení na EDA a vytvoří v této složce soubory `results.xlsx` a `eda_info.csv`.

V konfiguraci lze nastavit `replace_source` – seznam dvojic `[původní, nová]` pro nahrazení začátku cest k dokumentům ve výstupech, například když jsou dokumenty na sdíleném disku dostupné pod jinou cestou:

```toml
replace_source = [["E:/Prodej", "//fileserver01/PRODEJ"]]
```

## CPF

`convert_cpf.py` vytváří jeden `.json` soubor pro každý protokol a jazyk, například `APR2603002_CPF_EN.json`. Soubor obsahuje přímo seznam získaných údajů (bez údajů o zakázce), aby jej mohly načíst navazující skripty ve složce `scripts/CPF`:

- `pdf_collector.py` – sběr PDF protokolů,
- `One_version_JSONs.py` – výběr jedné jazykové verze protokolu,
- `EDA_JSON_CONVERTER.py` – převod do formátu pro EDA,
- `json_to_excel_deduplicated.py` – export do Excelu.

Cesty jsou v těchto skriptech nastavené přímo na začátku souboru.

## Deníky

`convert_deniky.py` zpracovává deníky ze složky `data/Deniky` a výsledky ukládá do `results/Deniky`. Cesty lze změnit parametry `--root-input` a `--root-output`.
