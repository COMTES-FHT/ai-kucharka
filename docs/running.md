# Spuštění crawleru

Crawler se spouští pomocí souboru `convert.py`. Spuštění je možné přímo z editoru nebo pomocí terminálu. Před spuštěním musí být aktivní prostředí `.venv`, viz [Rychlý start](quickstart.md).

## Spuštění z editoru

Ve Visual Studio Code otevřete soubor `convert.py` a spusťte jej pomocí tlačítka **Run / Play**.

Při spuštění bez dalších parametrů se použije výchozí konfigurace:

```text
configs/company123.toml
```

## Spuštění z terminálu

Crawler lze spustit také z terminálu v kořenové složce projektu:

```bash
python convert.py
```

Pro použití jiného konfiguračního souboru:

```bash
python convert.py --config configs/moje.local.toml
```

## Spuštění vybraných složek

Pokud chcete zpracovat pouze vybrané složky (zakázky) ze vstupního adresáře, uveďte jejich názvy za příkazem:

```bash
python convert.py Zakazka_001 Zakazka_002
```

Pokud žádné názvy neuvedete, crawler zpracuje všechny položky ve složce nastavené pomocí `root_input`.

## Spuštění na pozadí (Windows)

Na Windows lze crawler spustit na pozadí skriptem `convert.ps1`, který přijímá stejné argumenty jako `convert.py`:

```powershell
.\convert.ps1 --config configs\moje.local.toml Zakazka_001
```

Výpis se ukládá do souborů `output.log` a `error.log`.

## Průběh zpracování

Během spuštění se v terminálu zobrazují názvy právě zpracovávaných složek a celkový průběh.

<!-- OBRÁZEK: Screenshot úspěšného spuštění crawleru ve VS Code -->

*Příklad úspěšného spuštění crawleru. Hodnota `100 %` znamená, že byly zpracovány všechny nalezené položky.*

Po dokončení jsou výsledné `.json` soubory uloženy do složky nastavené pomocí `root_output`. Varování o problematických dokumentech se zapisují do souboru `log.jsonl`.

Zakázky, pro které již výsledek existuje, se znovu nezpracovávají a použije se uložený výsledek. Pro nové zpracování nastavte v konfiguraci `overwrite = true`.

## Kontrola po spuštění

Po dokončení zkontrolujte:

- zda průběh dosáhl hodnoty `100 %`,
- zda se v terminálu neobjevila chyba,
- zda byly ve výstupní složce vytvořeny očekávané `.json` soubory.
