# Rychlý start

Repozitář obsahuje ukázková data `data/Company123` a konfiguraci `configs/company123.toml`, na kterých lze celý postup vyzkoušet bez vlastních dokumentů.

Po [instalaci](installation.md) aktivujte ve složce `ai-kucharka` prostředí a pusťte crawler.

=== "Windows"

    ```
    .venv\Scripts\activate
    ai-kucharka
    ```

=== "Linux, Mac"

    ```
    source .venv/bin/activate
    ai-kucharka
    ```

Crawler zpracuje dvě ukázkové zakázky `ZAK001` a `ZAK002` a výsledky uloží do složky `results/Company123`:

```text
results/
└── Company123/
    ├── ZAK001.json
    └── ZAK002.json
```

Každý soubor obsahuje informace nalezené v dokumentech zakázky (číslo zakázky, zákazník, materiál, cena, …) spolu s cestou k dokumentu, ze kterého pochází. Popis formátu je v části [Výstupy](outputs.md).

## Analýza výsledků

Výsledky lze zobrazit v přehledné tabulce a uložit do Excelu notebookem `scripts/Company123_Analysis/analysis.ipynb`. Ve stejném terminálu nainstalujte Jupyter a otevřete notebook:

```
uv pip install jupyter
jupyter notebook scripts/Company123_Analysis
```

V prohlížeči otevřete `analysis.ipynb` a spusťte všechny buňky (**Run → Run All Cells**). Notebook zobrazí tabulku s jedním řádkem pro každou zakázku a uloží ji do souboru `results.xlsx` ve složce notebooku. Podrobnosti jsou v části [Výstupy](outputs.md#analyza-vysledku).

<!-- OBRÁZEK: Tabulka výsledků v analysis.ipynb -->

## Další kroky

Pro zpracování vlastních dokumentů pokračujte částí [Konfigurace a vstupní data](configuration.md).
