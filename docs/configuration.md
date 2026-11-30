# Vlastní data

Tato část popisuje, jak spustit crawler na vlastních dokumentech s již existující implementací. Jak vytvořit implementaci pro novou firmu, popisuje část [Nová firma](company_overview.md).

## Vstupní data

Dokumenty každé zakázky musí být v samostatné složce uvnitř hlavní vstupní složky. Uvnitř složky zakázky mohou být dokumenty libovolně rozdělené do podsložek.

```text
Vstupni_data/
├── Zakazka_001/
│   ├── Nabidka.docx
│   └── Parametry.xlsx
├── Zakazka_002/
│   └── Dokumentace/
│       ├── Specifikace.doc
│       └── Vysledky.xls
└── Zakazka_003/
    └── Nabidka.docx
```

Crawler zpracovává dokumenty Word (`.docx`, `.docm`, `.doc`) a Excel (`.xlsx`, `.xlsm`, `.xls`). Dočasné soubory začínající `~` a skryté soubory se přeskočí.

!!! note "Starší formáty"
    Soubory `.doc` a `.xls` se před zpracováním převádí na `.docx` a `.xlsx`. Na Windows je k tomu potřeba MS Office, na Linuxu a Macu [LibreOffice](https://www.libreoffice.org/). Převedené kopie se ukládají do pomocné složky a původní soubory zůstanou beze změny.

## Konfigurace

Nastavení crawleru je v konfiguračním souboru. Vlastní konfiguraci vytvořte zkopírováním `configs/company123.toml` do `configs/<název>.local.toml`. Soubory končící na `.local.toml` git ignoruje, takže mohou obsahovat cesty specifické pro váš počítač.

```toml
data_class = "ai_kucharka.company123.Company123Data"
root_input = "C:/Data/Zakazky"
root_output = "results/MojeData"
auxiliary_folder = "auxiliary"
orders_skip = []
overwrite = false
```

| Hodnota | Význam |
|---------|--------|
| `data_class` | Implementace, která určuje, co se v dokumentech hledá. |
| `root_input` | Hlavní složka se složkami zakázek. |
| `root_output` | Složka pro výsledky, vytvoří se automaticky. |
| `auxiliary_folder` | Pomocná složka pro převedené dokumenty `.doc` a `.xls`. |
| `orders_skip` | Volitelně: seznam složek zakázek, které se mají přeskočit. |
| `overwrite` | Volitelně: `true` zpracuje znovu i zakázky, pro které již výsledek existuje. Výchozí `false`. |

Relativní cesty se vztahují ke složce, ze které se crawler spouští. Cesty zapisujte s dopřednými lomítky `/`, i na Windows; zpětná lomítka `\` mají v konfiguraci zvláštní význam.

## Spuštění

Crawler se spouští z kořenové složky projektu s aktivním prostředím `.venv`, viz [Rychlý start](quickstart.md):

```
ai-kucharka --config configs/moje.local.toml
```

Pro zpracování jen vybraných zakázek uveďte jejich názvy za příkazem:

```
ai-kucharka --config configs/moje.local.toml Zakazka_001 Zakazka_002
```

Bez parametru `--config` se použije ukázková konfigurace `configs/company123.toml`.

### Spuštění na pozadí

Zpracování velkého množství zakázek může trvat dlouho. Crawler lze proto spustit na pozadí skriptem, který přijímá stejné parametry. Prostředí není nutné aktivovat, skript použije `.venv` automaticky.

=== "Windows"

    ```
    .\convert.ps1 --config configs\moje.local.toml
    ```

=== "Linux, Mac"

    ```
    ./convert.sh --config configs/moje.local.toml
    ```

Výpis se ukládá do souborů `output.log` a `error.log`. Průběh zpracování (procenta) se zapisuje do `error.log`, takže tento soubor není prázdný ani při úspěšném běhu.

## Kontrola

Po dokončení zkontrolujte, že:

- průběh dosáhl `100 %` a v terminálu se neobjevila chyba,
- ve složce `root_output` vznikl soubor `.json` pro každou zakázku, viz [Výstupy](outputs.md),
- soubor `log.jsonl` neobsahuje varování o nečitelných nebo nepřevedených dokumentech.

Zakázky, pro které již výsledek existuje, se znovu nezpracovávají a použije se uložený výsledek. Pro nové zpracování nastavte `overwrite = true`.

Při problémech pokračujte částí [Řešení problémů](troubleshooting.md).
