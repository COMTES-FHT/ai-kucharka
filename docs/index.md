# AI Kuchařka

## Co je Python Crawler

Python Crawler je nástroj pro automatické zpracování dokumentů. Prochází připravené složky, vyhledává podporované dokumenty a získává z nich předem definované informace.

Crawler lze přizpůsobit různým typům dokumentace a způsobům zpracování. Společná část systému zůstává zachována a konkrétní pravidla lze definovat podle daného použití.

Výsledkem jsou strukturovaná data, která lze dále kontrolovat, zpracovávat nebo analyzovat.

Nejrychlejší cestou, jak crawler vyzkoušet, je [Rychlý start](quickstart.md).

---

## Jak crawler funguje

Crawler dostane jako vstup složku s dokumenty. Složka může obsahovat další podsložky a dokumenty mohou být uložené v různých úrovních této struktury.

Crawler složky postupně prochází, vyhledává podporované dokumenty a získává z nich požadované informace.

Výsledek zpracování je uložen do souborů `.json`. Jde o textový formát, který lze otevřít v libovolném editoru nebo načíst v dalších programech.

Pro kontrolu a další práci s výsledky slouží `analysis.ipynb`, pomocí kterého lze obsah `.json` souborů načíst a zobrazit v přehledné podobě.

```text
Složka s dokumenty
        ↓
Procházení složek a podsložek
        ↓
Načtení dokumentů
        ↓
Získání požadovaných dat
        ↓
.json
        ↓
analysis.ipynb
        ↓
Zobrazení výsledků
```

<!-- OBRÁZEK: Jednoduché schéma průchodu dat crawlerem -->

---

## Architektura: Core a specializované implementace

Crawler je rozdělen na společnou část `Core` a specializované implementace pro konkrétní typ dokumentace.

### Core

`Core` obsahuje společnou logiku crawleru. Díky tomu není potřeba vytvářet celý crawler znovu pro každé nové použití.

### Specializované implementace

Na `Core` navazují jednotlivé implementace, například:

- `Company123` – ukázková implementace s testovacími daty, viz [Rychlý start](quickstart.md)
- `COMTES`
- `CPF`

Ty určují, **co se má v dokumentech hledat a jak se mají nalezené informace zpracovat**. Postup pro vytvoření nové implementace je popsán v části [Nová implementace](development.md).

Zjednodušeně:

```text
              Core
                │
        ┌───────┴───────┐
        ▼               ▼
     COMTES             CPF
        │               │
        ▼               ▼
 vlastní pravidla   vlastní pravidla
```

<!-- OBRÁZEK: Architektura Core → COMTES / CPF -->
