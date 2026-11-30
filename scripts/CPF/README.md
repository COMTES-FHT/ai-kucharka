# CPF – protokoly

Implementace `ai_kucharka.cpf.CPFData` pracuje s interními daty CPF, která nejsou součástí repozitáře. Konfigurace `configs/cpf.local.toml` proto není sdílená.

Skript se spouští z kořenové složky projektu:

```
python -m scripts.CPF.convert_cpf
```

`convert_cpf.py` vytváří jeden `.json` soubor pro každý protokol a jazyk, například `APR2603002_CPF_EN.json`. Soubor obsahuje přímo seznam získaných údajů (bez údajů o zakázce, `save_envelope = False`), aby jej mohly načíst navazující skripty v této složce:

- `pdf_collector.py` – sběr PDF protokolů,
- `One_version_JSONs.py` – výběr jedné jazykové verze protokolu,
- `EDA_JSON_CONVERTER.py` – převod do formátu pro EDA,
- `json_to_excel_deduplicated.py` – export do Excelu.

Cesty jsou v těchto skriptech nastavené přímo na začátku souboru.
