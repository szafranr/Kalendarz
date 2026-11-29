# Kalendarz 2027

Generator tworzy 12 kart A3 w pionie (297 × 420 mm, 7016 × 9921 px, 600 DPI).
Na każdej karcie widać napisy i obramowania. Tło całej strony, w tym pole na
zdjęcie, nagłówki dni tygodnia, kratki i plakietki, jest przezroczyste.

## Uruchomienie na macOS

```sh
python3 -m venv .venv
.venv/bin/python3 -m pip install Pillow
./generuj.sh all
```

`./generuj.sh 1` tworzy tylko kartę stycznia. Aby użyć istniejącego Pythona
z Pillow, wskaż go w zmiennej `KALENDARZ_PYTHON`.

Pliki `kalendarz_2027_MM_A3.png` są kartami do druku, a pliki
`kalendarz_2027_MM_A3_preview.png` ich przezroczystymi miniaturami.
Generator korzysta z `wydarzenia_rodzinne.csv`, `swieta_nietypowe_2027.json`
i listy polskich świąt zapisanej w kodzie.
