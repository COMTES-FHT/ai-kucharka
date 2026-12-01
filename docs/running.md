# Spuštění crawleru

Crawler se spouští z kořenové složky projektu s aktivním prostředím `.venv`, viz [Rychlý start](quickstart.md).

## Spuštění

Bez dalších parametrů se použije výchozí konfigurace `configs/company123.toml`:

```bash
ai-kucharka
```

Pro použití jiného konfiguračního souboru:

```bash
ai-kucharka --config configs/moje.local.toml
```

Pokud chcete zpracovat pouze vybrané složky (zakázky) ze vstupního adresáře, uveďte jejich názvy za příkazem:

```bash
ai-kucharka Zakazka_001 Zakazka_002
```

Pokud žádné názvy neuvedete, crawler zpracuje všechny položky ve složce nastavené pomocí `root_input`.

## Spuštění na pozadí

Zpracování velkého množství zakázek může trvat dlouho. Crawler lze proto spustit na pozadí skriptem, který přijímá stejné argumenty jako příkaz `ai-kucharka`. Prostředí není nutné aktivovat, skript použije `.venv` automaticky.

=== "Windows"

    ```
    .\convert.ps1 --config configs\moje.local.toml Zakazka_001
    ```

=== "Linux, Mac"

    ```
    ./convert.sh --config configs/moje.local.toml Zakazka_001
    ```

Výpis se ukládá do souborů `output.log` a `error.log`. Průběh zpracování (procenta) se zapisuje do `error.log`, takže tento soubor není prázdný ani při úspěšném běhu.
