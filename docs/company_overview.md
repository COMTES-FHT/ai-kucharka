# Přehled

Ukázkové implementace `Company123` a `Company456` zpracovávají pouze ukázková data. Dokumenty každé firmy vypadají jinak: obsahují jiné informace, používají jiné popisky a mají jinou strukturu. Pro vlastní dokumenty je proto potřeba vytvořit **implementaci pro vlastní firmu**, která crawleru řekne, co a kde má hledat.

## Co implementace obsahuje

Implementace je krátký program v Pythonu, obvykle několik desítek řádků. Určuje:

- **které dokumenty se použijí**, například objednávky a protokoly, ale ne faktury,
- **co se z nich získá**, například zákazník, materiál a výsledky zkoušek,
- **jak se hodnoty hledají**, například odstavec `Zákazník: …` nebo tabulka se sloupcem `Rm [MPa]`,
- **jaké varianty popisků** se v dokumentech vyskytují, například `Zákazník`, `Odběratel` a `Customer`.

Vše ostatní, tedy procházení složek, převod starších formátů, načítání dokumentů, čištění hodnot a ukládání výsledků, zajišťuje společná část crawleru.

## Co je potřeba znát

- základy Pythonu (slovníky, seznamy, třídy),
- strukturu vlastních dokumentů – kde se hledané informace nacházejí a jak jsou zapsané.

Hledání v dokumentech zajišťují připravené funkce, není tedy nutné znát knihovny pro práci s Wordem a Excelem.

## Jak postupovat

1. [Architektura](architecture.md) – jak je crawler rozdělen a v jakém pořadí volá metody implementace.
2. [Implementace](implementation.md) – jak napsat třídu firmy a jaké funkce pro hledání v textu a tabulkách lze použít.
3. [Krok za krokem](company_steps.md) – postup od prohlédnutí dokumentů po kontrolu výsledků.

Jako vzor slouží implementace `ai_kucharka/company456` pro [Složitější příklad](company456.md), kterou lze zkopírovat a upravit.
