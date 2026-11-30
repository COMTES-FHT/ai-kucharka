# Spuštění crawleru

Crawler se spouští z kořenové složky projektu s aktivním prostředím `.venv`, viz [Rychlý start](quickstart.md).

## Spuštění

Bez dalších parametrů se použije výchozí konfigurace `configs/company123.toml`:

```bash
python convert.py
```

Pro použití jiného konfiguračního souboru:

```bash
python convert.py --config configs/moje.local.toml
```

Pokud chcete zpracovat pouze vybrané složky (zakázky) ze vstupního adresáře, uveďte jejich názvy za příkazem:

```bash
python convert.py Zakazka_001 Zakazka_002
```

Pokud žádné názvy neuvedete, crawler zpracuje všechny položky ve složce nastavené pomocí `root_input`.

## Spuštění na pozadí

Zpracování velkého množství zakázek může trvat dlouho. Crawler lze proto spustit na pozadí skriptem, který přijímá stejné argumenty jako `convert.py`. Prostředí není nutné aktivovat, skript použije `.venv` automaticky.

=== "Windows"

    ```
    .\convert.ps1 --config configs\moje.local.toml Zakazka_001
    ```

=== "Linux, Mac"

    ```
    ./convert.sh --config configs/moje.local.toml Zakazka_001
    ```

Výpis se ukládá do souborů `output.log` a `error.log`. Průběh zpracování (procenta) se zapisuje do `error.log`, takže tento soubor není prázdný ani při úspěšném běhu.

## Průběh a kontrola

Během spuštění se v terminálu zobrazují názvy právě zpracovávaných složek a celkový průběh.

<!-- OBRÁZEK: Screenshot úspěšného spuštění crawleru -->

*Příklad úspěšného spuštění crawleru. Hodnota `100 %` znamená, že byly zpracovány všechny nalezené položky.*

Po dokončení zkontrolujte:

- zda průběh dosáhl hodnoty `100 %`,
- zda se v terminálu neobjevila chyba,
- zda byly ve složce nastavené pomocí `root_output` vytvořeny očekávané `.json` soubory.

Varování o problematických dokumentech se zapisují do souboru `log.jsonl`.

Zakázky, pro které již výsledek existuje, se znovu nezpracovávají a použije se uložený výsledek. Pro nové zpracování nastavte v konfiguraci `overwrite = true`.
