# Konfigurace a vstupní data

## Konfigurace

Nastavení crawleru je uloženo v konfiguračním souboru, výchozí je:

```text
configs/company123.toml
```

Vlastní konfiguraci vytvořte zkopírováním tohoto souboru do `configs/<název>.local.toml`. Soubory končící na `.local.toml` git ignoruje, takže v nich mohou být i cesty specifické pro váš počítač.

Výchozí konfigurace pro ukázková data:

```toml
data_class = "ai_kucharka.company123.Company123Data"
root_input = "data/Company123"
root_output = "results/Company123"
auxiliary_folder = "auxiliary"
orders_skip = [".DS_Store"]
```

Pro základní použití jsou důležité především tři hodnoty:

- `data_class` – určuje, **která implementace crawleru se použije** a podle jakých pravidel budou dokumenty zpracovány.
- `root_input` – cesta k hlavní složce obsahující vstupní Word a Excel dokumenty.
- `root_output` – umístění, kam crawler uloží výsledné `.json` soubory.

Další hodnoty:

- `auxiliary_folder` – pomocná složka pro převedené dokumenty (například starší formáty `.doc` a `.xls`).
- `orders_skip` – seznam složek, které se mají přeskočit.
- `overwrite` – pokud je `true`, zpracují se znovu i zakázky, pro které již výsledek existuje (výchozí `false`).
- `replace_source` – používá pouze analýza COMTES, viz [COMTES](comtes.md#zakazky).

<!-- OBRÁZEK: Ukázka konfiguračního souboru company123.toml -->

Cesty se doporučuje zapisovat s dopřednými lomítky `/`, například `root_input = "C:/Crawler/Vstupni_data"`, viz [Řešení problémů](troubleshooting.md#nespravny-zapis-cesty).

---

## Vstupní data

Do složky nastavené pomocí `root_input` se uloží dokumenty určené ke zpracování. Každá zakázka je v samostatné složce a crawler prochází také vnořené podsložky.

Například:

```text
Vstupni_data/
├── Zakazka_001/
│   ├── Nabidka.docx
│   └── Parametry.xlsx
│
├── Zakazka_002/
│   └── Dokumentace/
│       ├── Specifikace.docx
│       └── Vysledky.xlsx
│
└── Zakazka_003/
    └── Nabidka.docx
```

Konkrétní informace, které crawler z těchto dokumentů získává, závisejí na implementaci nastavené pomocí `data_class`.

<!-- OBRÁZEK: Příklad adresářové struktury vstupních dat -->
