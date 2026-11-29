# Kalendarz 2027

Generator tworzy 12 pionowych kart A3 (297 × 420 mm) w formatach PDF i PNG.
Na każdej karcie widać napisy i obramowania. Pole na zdjęcie, nagłówki dni
tygodnia, kratki i plakietki są bez wypełnienia.

## Uruchomienie na macOS

```sh
python3 -m venv .venv
.venv/bin/python3 -m pip install Pillow ReportLab
./generuj.sh all
```

`./generuj.sh all` tworzy komplet w obu formatach, a `./generuj.sh 5` tylko
kartę maja. Aby użyć istniejącego Pythona z Pillow i ReportLab, wskaż go
w zmiennej `KALENDARZ_PYTHON`.

## Pliki wynikowe

- `output/pdf/kalendarz_2027_MM_A3.pdf` — karta do druku z osadzoną czcionką
  Arial Bold oraz wektorowymi liniami i obramowaniami.
- `kalendarz_2027_MM_A3.png` — karta do druku z kanałem alfa (7016 × 9921 px,
  600 DPI), np. do nałożenia na zdjęcie w edytorze drukarni.
- `kalendarz_2027_MM_A3_preview.png` — przezroczysty podgląd o szerokości
  1800 px.

Do próby druku wybierz kartę maja w PDF i skalę 100%. Przy składaniu karty
ze zdjęciem użyj jasnego podłoża w obszarze kalendarium, żeby zachować
kontrast ciemnych opisów. Opisy świąt mają około 10,6 pkt. Generator wypisuje
do dwóch pełnych świąt nietypowych na dzień, zależnie od dostępnego miejsca.

Generator korzysta z `wydarzenia_rodzinne.csv`, `swieta_nietypowe_2027.json`
i listy polskich świąt zapisanej w kodzie.
