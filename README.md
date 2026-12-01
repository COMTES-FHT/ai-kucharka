<p align="center">
  <a href="https://github.com/COMTES-FHT/ai-kucharka/actions/workflows/ci.yml"><img src="https://github.com/COMTES-FHT/ai-kucharka/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://comtes-fht.github.io/ai-kucharka/"><img src="https://img.shields.io/badge/docs-online-blue" alt="Dokumentace"></a>
  <a href="https://github.com/COMTES-FHT/ai-kucharka/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="Licence"></a>
</p>

<p align="center">
<img src="docs/images/banner.png" alt="AI Kuchařka">
</p>

<div align="center">
  <p align="center">AI Kuchařka je nástroj pro automatické zpracování dokumentů Word a Excel uložených ve složkách zakázek. Prochází jednotlivé zakázky, vyhledává podporované dokumenty a získává z nich předem definované informace, které ukládá do souborů <code>.json</code>. Zpracování lze přizpůsobit pro různé společnosti.</p>
  <a href="https://comtes-fht.github.io/ai-kucharka/">Dokumentace</a>
  ·
  <a href="https://comtes-fht.github.io/ai-kucharka/pdf/AI_kucharka.pdf">Metodika (PDF)</a>
  ·
  <a href="https://github.com/COMTES-FHT/ai-kucharka/issues/new?labels=enhancement">Navrhnout vylepšení</a>
</div>

## Příklad

Vstupem jsou složky zakázek s dokumenty v různé struktuře, formátech i jazycích:

```text
data/Company456/
├── ZAK101/
│   ├── 01_Objednavka/Objednavka.docx
│   ├── 02_Zkousky/Tah/Protokol_tah.xlsx
│   └── 03_Fakturace/Faktura.docx        nepoužije se
├── ZAK102/
│   ├── Order.doc                        starší formát, anglicky
│   └── Test_report.xls
└── ZAK103/
    ├── Dokumenty/Objednavka.docx
    ├── Protokol_rev1.docx               nahrazeno revizí 2
    └── Protokol_rev2.docx
```

Výsledkem je tabulka s jedním řádkem pro každý vzorek, kde údaje o zakázce i výsledky zkoušek mají odkaz na zdrojový dokument:

![Výsledky Company456](docs/images/results456.png)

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

Výsledky lze zobrazit v tabulce notebookem `scripts/Company123/analysis.ipynb`. Podrobný popis balíčku je v [dokumentaci](https://comtes-fht.github.io/ai-kucharka/), shrnutí projektu v [metodice (PDF)](https://comtes-fht.github.io/ai-kucharka/pdf/AI_kucharka.pdf).

## O projektu

<img src="docs/images/COMTES-FHT_CMYK.png" alt="COMTES FHT" width="300">

[COMTES FHT a.s.](https://www.comtesfht.cz) – soukromá výzkumná organizace zabývající se výzkumem a vývojem v oblasti kovových materiálů.

- **Název projektu:** Vývoj implementační metodiky AI pro strojírenské SME („AI Kuchařka“)
- **Číslo projektu:** 136RI00002
- **Program:** Podpora realizace projektů naplňujících RIS3 strategii Plzeňského kraje
