# COMTES – deníky

Implementace `ai_kucharka.comtes.DenikyData` zpracovává deníky 3D tisku. Data nejsou součástí repozitáře.

Skript se spouští z kořenové složky projektu:

```
python -m scripts.COMTES_Deniky.convert_deniky
```

Deníky se čtou ze složky `data/Deniky` a výsledky se ukládají do `results/Deniky`. Cesty lze změnit parametry `--root-input` a `--root-output`, opětovné zpracování existujících výsledků zapne `--overwrite`.
