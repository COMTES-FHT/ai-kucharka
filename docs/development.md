# Nová implementace

Každá implementace je třída odvozená od `Data` z `ai_kucharka/core/data.py`. Nejjednodušším vzorem je `ai_kucharka/company123/data.py`.

Implementace určuje:

- `excel_file_cls`, `word_file_cls` – třídy pro načítání dokumentů (`ExcelFile`, `WordFile` nebo jejich potomci s vlastními metodami pro hledání informací),
- `use_file(file)` – které dokumenty se mají zpracovat (výchozí: všechny),
- `extract_file_information(file)` – co se má z jednoho dokumentu získat; výsledky se ukládají do atributu `self.info`,
- `postprocess_information()` – volitelné zpracování po projití všech dokumentů.

## Ukládání výsledků

Výsledky se ukládají do `.json` metodou `save` a načítají metodou `load`. Pokud `self.info` obsahuje pouze běžné hodnoty (slovníky, seznamy, řetězce, čísla), není potřeba nic dalšího.

Pokud obsahuje jiné objekty (například `InfoStr`), je nutné přepsat metody:

- `results_to_json()` – převede `self.info` na hodnoty uložitelné do JSON,
- `results_from_json(results)` – obnoví `self.info` z uložených hodnot.

Atribut třídy `save_envelope = False` způsobí, že se uloží pouze výsledky bez údajů o zakázce a dokumentech (používá CPF).

## Použití

Novou implementaci stačí uvést v konfiguraci:

```toml
data_class = "ai_kucharka.moje_firma.MojeFirmaData"
```

## Testy

```bash
uv pip install -e ".[dev]"
pytest
```
