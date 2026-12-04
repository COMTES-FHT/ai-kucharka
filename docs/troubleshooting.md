# Nejčastější problémy a jejich řešení

## Crawler

### Crawler se nespustí

Ověřte, že je aktivní správné Python prostředí a jsou nainstalované potřebné knihovny.

```bash
uv pip install -e .
```

### Crawler nenajde vstupní data

Zkontrolujte cestu ke vstupním datům `root_input` v konfiguračním souboru.

```toml
root_input = "C:/Crawler/Vstupni_data"
```

Cesta musí směřovat na existující složku obsahující dokumenty určené ke zpracování.

### Nesprávný zápis cesty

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

### Nesprávná struktura vstupních dat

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

### Nevznikl očekávaný výstup

Zkontrolujte průběh crawleru v terminálu a cestu k výstupním datům `root_output`.

```toml
root_output = "results/Company123"
```

Ve výstupní složce by po úspěšném zpracování měly vzniknout odpovídající `.json` soubory. Varování k jednotlivým dokumentům jsou v nejnovějším souboru ve složce `logs`, viz [Log](outputs.md#log).

### Data se nezpracovala znovu

Pokud již pro danou položku existuje `.json` soubor, crawler standardně použije existující výsledek.

Pro nové zpracování lze v konfiguraci nastavit:

```toml
overwrite = true
```

Starší výsledky ve formátu `.pkl` se již nenačítají; zakázky se zpracují znovu.

### Použita nesprávná implementace

Zkontrolujte hodnotu `data_class` v konfiguračním souboru.

`data_class` určuje implementaci a tím pravidla, podle kterých crawler dokumenty zpracovává.

### Starší dokumenty `.doc` a `.xls` se nezpracují

Soubory `.doc` a `.xls` se před zpracováním převádí na `.docx` a `.xlsx`.

- **Linux, Mac**: převod provádí [LibreOffice](https://www.libreoffice.org/). Pokud není nainstalované, crawler skončí chybou `FileNotFoundError` s názvem `soffice`. Nainstalujte LibreOffice a spusťte crawler znovu.
- **Windows**: převod provádí MS Office. Nepovedený převod se zapíše do [logu](outputs.md#log) jako `failed_conversion`.

### Crawler na Windows „zamrzne“

Pokud zakázky obsahují soubory `.doc` nebo `.xls`, crawler na pozadí spustí Word a Excel. Při prvním spuštění po instalaci Office může Word nebo Excel zobrazit dialog (aktivace, nastavení soukromí, …), který je skrytý, a crawler na něj čeká. Otevřete Word a Excel ručně, dialogy potvrďte, aplikace zavřete a spusťte crawler znovu.

### Zavřou se otevřené dokumenty Word a Excel

Na Windows crawler před převodem prvního souboru `.doc` nebo `.xls` ukončí běžící Word (u `.xls` Excel), aby se převod nezasekl na jiném okně. Před spuštěním crawleru proto uložte a zavřete rozpracované dokumenty.

### Hodnota v Excelu se nenajde

- Funkce pro hledání v tabulkách procházejí pouze **první list**. Data z dalších listů lze načíst funkcí [`load_sheet`](implementation.md#load_sheet).
- **První řádek listu** se načítá jako záhlaví a funkce pro hledání jej nevidí. Popisky v prvním řádku nebudou nalezeny.
- Popisek se v dokumentu může lišit (překlep, jiné slovo, jiný jazyk). Přidejte jej do seznamu variant v `config.py`.

## Instalace a aktualizace

### `git pull` skončí chybou

Pokud jste upravili soubor, který je součástí projektu (například notebook ve složce `scripts`, i jen jeho spuštěním a uložením), `git pull` může skončit hláškou `Your local changes ... would be overwritten by merge`.

Pro zahození vlastních úprav souboru a stažení nové verze:

```
git restore scripts/Company456/analysis.ipynb
git pull
```

Pro zachování úprav je před aktualizací uložte stranou a poté vraťte:

```
git stash
git pull
git stash pop
```

Konfliktům předejdete, pokud vlastní úpravy provádíte v kopiích souborů, viz [Krok za krokem](company_steps.md).

### V terminálu jsou aktivní dvě prostředí

Pokud je na počítači nainstalovaná Anaconda nebo Miniconda, může být v terminálu zobrazeno `(base) (ai-kucharka)`. `(base)` je výchozí prostředí Condy, `(ai-kucharka)` prostředí projektu. Crawler se spouští z prostředí projektu, které bylo aktivováno jako poslední, takže to nevadí. Automatické aktivaci `(base)` lze zabránit příkazem:

```
conda config --set auto_activate_base false
```
