# Architektura

## Core a implementace pro jednotlivé firmy

Crawler je rozdělen na společnou část `core` a implementace pro jednotlivé firmy. `core` obsahuje vše, co je pro všechny firmy stejné: procházení složek, převod starších formátů, načítání Word a Excel dokumentů, hledání hodnot v textu a tabulkách a ukládání výsledků. Implementace firmy určuje pouze, **co se má v dokumentech hledat a jak se mají nalezené informace zpracovat**.

```mermaid
flowchart TD
    core["<b>core</b><br>složky, převod, načítání, hledání, ukládání"]
    core --> company123["Company123<br>(ukázka)"]
    core --> company456["Company456<br>(ukázka)"]
    core --> comtes["COMTES"]
    core --> cpf["CPF"]
```

Nová firma proto nepotřebuje psát celý crawler znovu, ale jen jednu třídu s pravidly pro své dokumenty.

## Složky projektu

```text
ai-kucharka/
├── ai_kucharka/
│   ├── core/            společná část
│   ├── utils.py         pomocné funkce (čištění hodnot, …)
│   ├── office.py        převod .doc a .xls
│   ├── company123/      implementace jednotlivých firem
│   ├── company456/
│   └── …
├── configs/             konfigurační soubory
├── data/                vstupní dokumenty (ukázková data)
├── results/             výstupy crawleru (vytváří se při spuštění)
└── scripts/             analýza výsledků pro jednotlivé firmy
```

Implementace jedné firmy se skládá z těchto souborů:

| Soubor | Obsah |
|--------|-------|
| `ai_kucharka/<firma>/config.py` | Hledané popisky a jejich varianty. |
| `ai_kucharka/<firma>/data.py` | Třída odvozená od `Data` s pravidly pro dokumenty. |
| `ai_kucharka/<firma>/__init__.py` | Zpřístupní třídu pro konfiguraci. |
| `configs/<firma>.local.toml` | Konfigurace: implementace, vstupní a výstupní složka. |
| `scripts/<firma>/analysis.ipynb` | Volitelně: analýza výsledků. |

## Průběh zpracování jedné zakázky

Pro každou složku zakázky vytvoří crawler objekt třídy nastavené v `data_class` a postupně zavolá její metody:

```mermaid
flowchart TD
    extract_files["extract_files"] --> document
    subgraph document ["pro každý dokument"]
        use_file{"use_file"} -- ano --> extract_info["extract_file_information"]
    end
    document --> postprocess["postprocess_information"]
    postprocess --> save["save"]
```

| Metoda | Co dělá | Implementace |
|--------|---------|--------------|
| `extract_files` | Najde Word a Excel dokumenty zakázky. | ne |
| `use_file` | Rozhodne, zda se dokument použije. Výchozí: všechny dokumenty. | volitelně |
| `extract_file_information` | Získá informace z dokumentu a uloží je. | povinně |
| `postprocess_information` | Zpracuje informace po projití všech dokumentů. Výchozí: nic. | volitelně |
| `save` | Uloží informace do `results/<zakázka>.json`. | ne |

Pokud výsledek zakázky již existuje, crawler jej pouze načte metodou `load()` a dokumenty znovu nezpracovává (viz `overwrite` v [konfiguraci](company_steps.md#krok-6-konfigurace)).

Jak napsat metody implementace a jaké funkce pro hledání v dokumentech lze použít, popisuje část [Implementace](implementation.md).
