# Složitější příklad

Ukázková data `data/Company456` napodobují zkušebnu materiálů. Na rozdíl od [Rychlého startu](quickstart.md) obsahují typické problémy skutečných dokumentů: různé struktury složek, starší formáty, různé jazyky, nepodstatné dokumenty a nejednotně zapsané hodnoty.

## Ukázková data

Každá zakázka obsahuje objednávku a protokol o zkoušce tahem. Ve Word dokumentech je kromě hledaných údajů i běžný text.

```text
data/Company456/
├── ZAK101/
│   ├── 01_Objednavka/Objednavka.docx
│   ├── 02_Zkousky/Tah/Protokol_tah.xlsx
│   └── 03_Fakturace/Faktura.docx
├── ZAK102/
│   ├── Order.doc
│   └── Test_report.xls
└── ZAK103/
    ├── Dokumenty/Objednavka.docx
    ├── Protokol_rev1.docx
    └── Protokol_rev2.docx
```

| Zakázka | Co ukazuje |
|---------|------------|
| `ZAK101` | Dokumenty ve vnořených složkách. Faktura obsahuje stejné popisky jako objednávka, ale jiné hodnoty, a proto se přeskakuje. |
| `ZAK102` | Starší formáty `.doc` a `.xls` a dokumenty v angličtině (`Customer` místo `Zákazník`, `Tensile strength [MPa]` místo `Rm [MPa]`). |
| `ZAK103` | Protokol ve Wordu místo Excelu ve dvou revizích; starší revize `Protokol_rev1.docx` má místo výsledků samé nuly a použije se pouze novější `Protokol_rev2.docx`. Dále desetinná čárka (`642,5`), chybějící hodnota (`-`), nadbytečné mezery a dvojtečky v popiscích a chybějící termín dodání. |

!!! note "Starší formáty"
    Soubory `.doc` a `.xls` se před zpracováním převádí na `.docx` a `.xlsx`. Na Linuxu a Macu je k tomu potřeba [LibreOffice](https://www.libreoffice.org/), na Windows MS Office. Bez nich se zakázka `ZAK102` nezpracuje.

## Spuštění

=== "Windows"

    ```
    .venv\Scripts\activate
    ai-kucharka --config configs/company456.toml
    ```

=== "Linux, Mac"

    ```
    source .venv/bin/activate
    ai-kucharka --config configs/company456.toml
    ```

Výsledky se uloží do složky `results/Company456`, jeden soubor `.json` pro každou zakázku.

## Výsledky

Pro každou zakázku vzniknou údaje z objednávky a seznam protokolů s výsledky zkoušek. Hodnoty jsou sjednocené bez ohledu na jazyk a formát dokumentu, čísla jsou převedena na čísla a chybějící hodnoty na `null`. Zkrácený výsledek zakázky `ZAK103`:

```json
{
  "order": {
    "customer": [{"value": "Hutní výroba Kladno s.r.o.", "source": "data/Company456/ZAK103/Dokumenty/Objednavka.docx"}],
    "material": [{"value": "C45", "source": "data/Company456/ZAK103/Dokumenty/Objednavka.docx"}],
    "delivery_date": []
  },
  "protocols": [
    {
      "source": "data/Company456/ZAK103/Protokol_rev2.docx",
      "protocol_number": "P-2025-103",
      "material": "C45+N",
      "results": [
        {"specimen": "103-1", "yield_strength": 365, "tensile_strength": 642.5, "elongation": 21.3},
        {"specimen": "103-2", "yield_strength": 358, "tensile_strength": 638, "elongation": null}
      ]
    }
  ]
}
```

## Analýza výsledků

Notebook `scripts/Company456/analysis.ipynb` spojí údaje o zakázkách s výsledky zkoušek do tabulky s jedním řádkem pro každý vzorek, zobrazí chybějící hodnoty a průměrné výsledky podle materiálu a uloží tabulku do souboru `results/Company456/results.xlsx`. Sloupec `source` obsahuje odkazy, které otevřou zdrojový dokument.

```
jupyter notebook scripts/Company456
```

<!-- OBRÁZEK: Tabulka výsledků v analysis.ipynb pro Company456 -->

## Implementace

Celá implementace je ve složce `ai_kucharka/company456`:

- `config.py` – hledané popisky a jejich varianty (česky i anglicky),
- `data.py` – třída `Company456Data`, která určuje, které dokumenty se použijí a co se z nich získá.

Konfigurace je v souboru `configs/company456.toml`. Ukázková data lze znovu vytvořit skriptem `scripts/Company456/generate_data.py` (vyžaduje LibreOffice).
