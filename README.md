# AI Kuchařka

[![CI](https://github.com/COMTES-FHT/ai-kucharka/actions/workflows/ci.yml/badge.svg)](https://github.com/COMTES-FHT/ai-kucharka/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-online-blue)](https://comtes-fht.github.io/ai-kucharka/)

AI Kuchařka je nástroj pro automatické zpracování dokumentů Word a Excel uložených ve složkách zakázek. Prochází jednotlivé zakázky, vyhledává podporované dokumenty a získává z nich předem definované informace, které ukládá do souborů `.json`. Zpracování lze přizpůsobit pro různé společnosti.

## Rychlý start

Po instalaci [Git](https://git-scm.com/) a [uv](https://docs.astral.sh/uv/) spusťte:

```bash
git clone https://github.com/COMTES-FHT/ai-kucharka
cd ai-kucharka
uv venv --python 3.12
uv pip install -e .
source .venv/bin/activate          # Windows: .venv\Scripts\activate
ai-kucharka                        # ukázková data, výsledky v results/Company123
```

Výsledky lze zobrazit v tabulce notebookem `scripts/Company123_Analysis/analysis.ipynb`.

## Dokumentace

[Dokumentace](https://comtes-fht.github.io/ai-kucharka/) popisuje instalaci, ukázkový příklad, konfiguraci, spuštění na vlastních datech, formát výstupů a vytvoření nové implementace.
