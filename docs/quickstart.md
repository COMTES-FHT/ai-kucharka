# Rychlý start

Repozitář obsahuje ukázková data `data/Company123` a konfiguraci `configs/company123.toml`, na kterých lze celý postup vyzkoušet bez vlastních dokumentů.

Po [instalaci](installation.md) aktivujte ve složce `ai-kucharka` prostředí a pusťte crawler.

=== "Windows"

    ```
    .venv\Scripts\activate
    python convert.py
    ```

=== "Linux, Mac"

    ```
    source .venv/bin/activate
    python convert.py
    ```

Crawler zpracuje dvě ukázkové zakázky `ZAK001` a `ZAK002` a výsledky uloží do složky `results/Company123`:

```text
results/
└── Company123/
    ├── ZAK001.json
    └── ZAK002.json
```

Každý soubor obsahuje informace nalezené v dokumentech zakázky (číslo zakázky, zákazník, materiál, cena, …) spolu s cestou k dokumentu, ze kterého pochází. Popis formátu je v části [Výstupy](outputs.md).

Pro zpracování vlastních dokumentů pokračujte částí [Konfigurace a vstupní data](configuration.md).
