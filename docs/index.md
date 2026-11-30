# AI Kuchařka

## Co je AI Kuchařka

AI Kuchařka je nástroj pro automatické zpracování dokumentů. Prochází připravené složky, vyhledává podporované dokumenty a získává z nich předem definované informace. AI Kuchařku lze přizpůsobit různým typům dokumentace a způsobům zpracování. Společná část systému zůstává zachována a konkrétní pravidla lze definovat podle daného použití. Výsledkem jsou strukturovaná data, která lze dále kontrolovat, zpracovávat nebo analyzovat.

## Jak crawler funguje

Crawler dostane jako vstup složku s dokumenty. Složka může obsahovat další podsložky a dokumenty mohou být uložené v různých úrovních této struktury. Crawler složky postupně prochází, vyhledává podporované dokumenty a získává z nich požadované informace. Výsledek zpracování je uložen do souborů `.json`. Jde o textový formát, který lze otevřít v libovolném editoru nebo načíst v dalších programech.

```mermaid
flowchart TD
    folder["Složka s dokumenty"] --> walk["Procházení složek a podsložek"]
    walk --> load["Načtení dokumentů"]
    load --> extract["Získání požadovaných dat"]
    extract --> show["Zobrazení výsledků"]
```

