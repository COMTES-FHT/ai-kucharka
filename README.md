# AI Kuchařka

[![CI](https://github.com/sadda/ai-kucharka/actions/workflows/ci.yml/badge.svg)](https://github.com/sadda/ai-kucharka/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-online-blue)](https://sadda.github.io/ai-kucharka/)

Python Crawler pro automatické zpracování dokumentů Word a Excel uložených ve složkách zakázek. Prochází jednotlivé zakázky, vyhledává podporované dokumenty a získává z nich předem definované informace, které ukládá do souborů `.json`. Zpracování lze přizpůsobit pro různé společnosti.

## Rychlý start

Po instalaci [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/sadda/ai-kucharka
cd ai-kucharka
uv venv --python 3.12
uv pip install -e .
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python convert.py                  # ukázková data, výsledky v results/Company123
```

## Dokumentace

[Dokumentace](https://sadda.github.io/ai-kucharka/) popisuje instalaci, konfiguraci, spuštění na vlastních datech, formát výstupů a vytvoření nové implementace.
