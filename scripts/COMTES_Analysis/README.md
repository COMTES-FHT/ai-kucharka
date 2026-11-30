# COMTES – zakázky

Implementace `ai_kucharka.comtes.ComtesData` pracuje s interními daty COMTES, která nejsou součástí repozitáře. Konfigurace `configs/comtes.local.toml` proto není sdílená.

Crawler se spouští z kořenové složky projektu:

```
ai-kucharka --config configs/comtes.local.toml
```

## Analýza výsledků

Výsledky zpracovává notebook `scripts/COMTES_Analysis/analysis.ipynb`. Načte výsledky ze složky `root_output` konfigurace `configs/comtes.local.toml`, převede materiály a chemické složení na EDA a vytvoří v této složce soubory `results.xlsx` a `eda_info.csv`.

Převodní tabulky materiálů a chemického složení nejsou součástí repozitáře; patří do složky `ai_kucharka/comtes/resources`.

V konfiguraci lze nastavit `replace_source` – seznam dvojic `[původní, nová]` pro nahrazení začátku cest k dokumentům ve výstupech, například když jsou dokumenty na sdíleném disku dostupné pod jinou cestou:

```toml
replace_source = [["E:/Prodej", "//fileserver01/PRODEJ"]]
```
