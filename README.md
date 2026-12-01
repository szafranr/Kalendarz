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
kontrast ciemnych opisów. Wszystkie opisy świąt i wydarzeń rodzinnych mają
standardowo około 10,6 pkt. Generator wypisuje do dwóch pełnych świąt
nietypowych na dzień, zależnie od dostępnego miejsca.

Oba generatory korzystają z `wydarzenia_rodzinne.csv`,
`swieta_typowe_2027.json`, `swieta_nietypowe_2027.json` i listy świąt
oficjalnych zapisanej w kodzie. Święta typowe, np. Walentynki i Sylwester,
są wypisywane z takim samym punktorem jak nietypowe i pojawiają się przed nimi.
W JSON-ie świąt nietypowych
kolejność wpisów w danym dniu wyznacza kolejność sprawdzania, czy zmieszczą
się one na karcie A3. Przy urodzinach z podanym rokiem początkowym generator
dopisuje wiek bez nawiasów, np. `Kamil 39 lat`. Rocznice mają nagłówek
z liczbą lat, np. `4. ROCZNICA`. W polu `osoba_opis` rocznicy wpisz opis
w dopełniaczu, np. `poznania się Gosi i Roberta`.
Imieniny mają wspólny wiersz typu i opisu, np. `Imieniny Gosi`. Długi wpis
jest zwężany z zachowaniem wysokości pisma. Plakietki wydarzeń typu `inne`
zawierają sam opis.
Wydarzenia typu `specjalne` mają niebieski tekst i obramowanie oraz pismo
o około 25% większe od standardowego w danym formacie. Plakietka zawiera
sam opis wydarzenia. Na A3 pierwsze słowo zajmuje osobny wiersz, a dalsza
część opisu trafia do kolejnego. Rozmiar pisma dopasowuje się do szerokości
plakietki.

Plik `swieta_smieszne_2027.json` zawiera wybrane nieoficjalne okazje
z [Fun Holidays – Timeanddate](https://www.timeanddate.com/holidays/fun/).
W obu formatach generator dodaje te wpisy na końcu dnia, jeśli pełny opis
mieści się w pozostałym miejscu w kratce.

## Kalendarz biurkowy 210 × 100 mm

```sh
./Biurkowy/generuj.sh all
```

`./Biurkowy/generuj.sh 5` tworzy kartę maja. Generator korzysta z tego samego
środowiska Python oraz z tych samych źródeł świąt i wydarzeń rodzinnych co A3.
Karty poziome zapisuje bezpośrednio w katalogu `Biurkowy`, np.
`Biurkowy/kalendarz_biurkowy_2027_05_210x100.png`.

PNG ma 4961 × 2362 px, 600 DPI, przezroczyste tło i profil sRGB. Miesiąc
ma układ tygodniowy od poniedziałku do niedzieli, z osobną kratką dla każdego
dnia. Siatka wypełnia kartę pod nagłówkiem. Górne 10 mm pozostaje wolne na
zszycie kart, a marginesy po bokach i na dole mają 3 mm. Do wydruku użyj
skali 100%.

Święta oficjalne i typowe mają pierwszeństwo przed wydarzeniami rodzinnymi
i świętami nietypowymi. Opisy i etykiety wydarzeń we wszystkich miesiącach
mają standardowo około 6,7 pkt. Wydarzenia rodzinne są w osobnych kolorowych
obramowaniach.
W ciasnej kratce pełny opis ma pierwszeństwo. Etykieta może trafić do tego
samego wiersza albo zostać pominięta. Wolne miejsce mieści do dwóch świąt
nietypowych.
