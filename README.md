# Kalendarz 2027

Generator tworzy 12 pionowych kart A3 (297 × 420 mm) w formacie PNG.
Na każdej karcie widać napisy i obramowania. Pole na zdjęcie, nagłówki dni
tygodnia, kratki i plakietki są bez wypełnienia.

## Uruchomienie na macOS

Generator wymaga Pythona 3.10 lub nowszego. Poniższe polecenia używają
Pythona 3.12. Jeśli masz Homebrew i brakuje polecenia `python3.12`,
zainstaluj je przez `brew install python@3.12`.

W katalogu projektu uruchom:

```sh
python3.12 -m venv .venv &&
  .venv/bin/python3 -m pip install Pillow &&
  ./generuj.sh all
```

`./generuj.sh all` tworzy komplet kart PNG, a `./generuj.sh 5` tylko
kartę maja. Aby użyć istniejącego Pythona z Pillow, wskaż go w zmiennej
`KALENDARZ_PYTHON`.

### Istniejące środowisko z Pythonem 3.9

Jeśli `.venv` używa Pythona 3.9, przenieś stare środowisko do kopii
zapasowej i utwórz je ponownie w Pythonie 3.12:

```sh
python3.12 --version &&
  backup="$(mktemp -d .venv-backup-XXXXXX)" &&
  mv .venv "$backup/" &&
  python3.12 -m venv .venv &&
  .venv/bin/python3 -m pip install Pillow &&
  ./generuj.sh all
```

## Pliki wynikowe

Każdy plik `kalendarz_2027_MM_A3.png` jest renderowany bezpośrednio
w rozmiarze 7016 × 9921 px (600 DPI). PNG ma bezstratną kompresję,
przezroczyste tło i osadzony profil kolorów sRGB.

Do próby druku wybierz kartę maja w PNG i skalę 100%. Przy składaniu karty
ze zdjęciem użyj jasnego podłoża w obszarze kalendarium, żeby zachować
kontrast ciemnych opisów. Opisy świąt mają około 10,6 pkt. Generator wypisuje
do dwóch pełnych świąt nietypowych na dzień, zależnie od dostępnego miejsca.

Generator korzysta z `wydarzenia_rodzinne.csv`, `swieta_nietypowe_2027.json`
i listy polskich świąt zapisanej w kodzie.
