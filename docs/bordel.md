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
