# Instalace

## Co potřebuji před spuštěním

Pro práci s crawlerem je potřeba:

- **Git**
- **[uv](https://docs.astral.sh/uv/)** – nástroj pro instalaci Pythonu a knihoven
- **Visual Studio Code** nebo jiný editor
- přístup k repozitáři [AI Kuchařka](https://github.com/sadda/ai-kucharka)

Crawler vyžaduje **Python 3.11 nebo novější**. Pokud jej v počítači nemáte, `uv` jej stáhne automaticky.

Potřebné Python knihovny jsou definované přímo v projektu pomocí souboru `pyproject.toml`. Mezi používané knihovny patří například `pandas`, `numpy`, `openpyxl`, `python-docx`, `tqdm` a `xlrd`.

Všechny příkazy se spouští v terminálu.

---

## Instalace krok za krokem

**Krok 1.** Nainstalujte Git a uv podle [návodu Image Comparator](https://sadda.github.io/image-comparator/installation/#step-1-install-git-and-uv).

**Krok 2.** Stáhněte repozitář a nainstalujte jej:

```
git clone https://github.com/sadda/ai-kucharka
cd ai-kucharka
uv venv --python 3.12
uv pip install -e .
```

Tím se ve složce `.venv` vytvoří virtuální prostředí a nainstaluje se do něj projekt i potřebné knihovny.

**Krok 3.** Aktivujte prostředí:

=== "Windows"

    ```
    .venv\Scripts\activate
    ```

=== "Linux, Mac"

    ```
    source .venv/bin/activate
    ```

Prostředí je nutné aktivovat při každém otevření nového terminálu. Ve Visual Studio Code stačí jednou vybrat interpret `.venv` (**Python: Select Interpreter**).

<!-- OBRÁZEK: Otevřený projekt AI Kuchařka ve Visual Studio Code -->

Tím je základní prostředí crawleru připravené. Funkčnost lze ověřit spuštěním [ukázkového příkladu](quickstart.md).

---

## Aktualizace

Pro získání nejnovější verze spusťte ve složce `ai-kucharka`:

```
git pull
uv pip install -e .
```
