# Nejčastější problémy a jejich řešení

## Crawler se nespustí

Ověřte, že je aktivní správné Python prostředí a jsou nainstalované potřebné knihovny.

```bash
uv pip install -e .
```

## Crawler nenajde vstupní data

Zkontrolujte cestu ke vstupním datům `root_input` v konfiguračním souboru.

```toml
root_input = "C:/Crawler/Vstupni_data"
```

Cesta musí směřovat na existující složku obsahující dokumenty určené ke zpracování.

## Nesprávný zápis cesty

Pokud crawler vstupní data nenajde, zkontrolujte také způsob zápisu cesty.

Doporučuje se používat dopředná lomítka `/`:

```toml
root_input = "C:/Crawler/Vstupni_data"
```

Pozor na zpětná lomítka `\`, která mohou způsobit problémy při zápisu cesty.

Stejný způsob zápisu lze použít také pro výstupní cestu:

```toml
root_output = "C:/Crawler/results"
```

## Nesprávná struktura vstupních dat

Jednotlivé zpracovávané celky musí být umístěny v samostatných složkách ve vstupním adresáři.

Například:

```text
Vstupni_data/
├── Nabidka_001/
│   ├── Nabidka.docx
│   └── Parametry.xlsx
├── Nabidka_002/
│   └── Nabidka.docx
└── Nabidka_003/
    └── Dokumentace/
        └── Parametry.xlsx
```

Dokumenty mohou být umístěny také ve vnořených podsložkách.

## Nevznikl očekávaný výstup

Zkontrolujte průběh crawleru v terminálu a cestu k výstupním datům `root_output`.

```toml
root_output = "results/Company123"
```

Ve výstupní složce by po úspěšném zpracování měly vzniknout odpovídající `.json` soubory. Varování k jednotlivým dokumentům jsou v souboru `log.jsonl`.

## Data se nezpracovala znovu

Pokud již pro danou položku existuje `.json` soubor, crawler standardně použije existující výsledek.

Pro nové zpracování lze v konfiguraci nastavit:

```toml
overwrite = true
```

Starší výsledky ve formátu `.pkl` se již nenačítají; zakázky se zpracují znovu.

## Použita nesprávná implementace

Zkontrolujte hodnotu `data_class` v konfiguračním souboru.

`data_class` určuje implementaci a tím pravidla, podle kterých crawler dokumenty zpracovává.
