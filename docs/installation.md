# Instalace

Všechny příkazy se spouští v terminálu. Na Windows otevřete **PowerShell** (nabídka Start → napište „PowerShell“), na Linuxu a Macu aplikaci **Terminál**.

## Krok 1: Instalace Git a uv

[Git](https://git-scm.com/) slouží ke stažení projektu a [uv](https://docs.astral.sh/uv/) k instalaci Pythonu a potřebných knihoven.

=== "Windows"

    ```
    winget install --id Git.Git -e
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

=== "Linux"

    ```
    sudo apt install git
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Mac"

    ```
    xcode-select --install
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

Po instalaci terminál zavřete a otevřete znovu, aby byly příkazy `git` a `uv` dostupné.

## Krok 2: Stažení a instalace projektu

```
git clone https://github.com/COMTES-FHT/ai-kucharka
cd ai-kucharka
uv venv --python 3.12
uv pip install -e .
```

Tím se ve složce `.venv` vytvoří virtuální prostředí a nainstaluje se do něj projekt i potřebné knihovny.

## Aktualizace

Pro získání nejnovější verze spusťte ve složce `ai-kucharka`:

```
git pull
uv pip install -e .
```
