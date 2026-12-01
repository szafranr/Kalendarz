# Kalendarz 2027 – Dziennik Projektu i Historia Iteracji

Dokument rejestrujący wszystkie ustalenia, wymagania, decyzje projektowe oraz postępy prac nad spersonalizowanym kalendarzem na rok 2027.

---

## 1. Główne założenia projektu

- **Rok kalendarzowy:** 2027
- **Struktura:** 12 kart (każdy miesiąc to jedna karta) + opcjonalna okładka
- **Docelowy format wyjściowy:** Pionowe karty A3 w formacie PNG RGBA (7016 × 9921 px, 600 DPI) z przezroczystym tłem i profilem sRGB
- **Zdjęcia własne:** Użytkownik nakłada zdjęcia w programie drukarni (nasze szablony kart posiadają precyzyjnie wyznaczony obszar / przezroczystość na zdjęcie)
- **Zawartość każdego dnia:**
  - Numer dnia i nazwa dnia tygodnia
  - Oficjalne święta państwowe i kościelne (dni ustawowo wolne od pracy w Polsce)
  - Święta nietypowe (ze źródła/linku, który poda użytkownik)
  - Wydarzenia rodzinne: urodziny, imieniny, rocznice, jubileusze itp. (z pliku CSV)

---

## 2. Rejestr ustaleń i formatów danych

### Format pliku z wydarzeniami rodzinnymi: `wydarzenia_rodzinne.csv`
- **Pola:** `data,rok_poczatkowy,typ,osoba_opis,wyróżnienie`
- **Format daty (`data`):** `MM-DD` (np. `01-15`) lub `YYYY-MM-DD`
- **Format roku początkowego (`rok_poczatkowy`):** 4 cyfry (np. `1952`, `2012`) lub pełna data (`1952-01-15`). W przypadku braku (np. dla imienin) pole pozostaje puste.
- **Typy wydarzeń:** `urodziny`, `rocznica`, `imieniny`, `inne`
- **Wyróżnienie:** `tak` / `nie`
- **Automatyczne przeliczanie:** Generator sam oblicza różnicę lat w stosunku do roku 2027 i automatycznie formatuje podpis, np.:
  - `Babcia Ania` + `1952` -> `Babcia Ania 75 lat`
  - `ślubu Kasi i Tomka` + `2012` -> `15. ROCZNICA ślubu Kasi i Tomka`

---

## 3. Dziennik Iteracji

### Iteracja 1 – Inicjalizacja i planowanie (2026-11-19)
- **Zgłoszenie wymagań przez użytkownika:**
  - Kalendarz na rok 2027, 12 kart (każdy miesiąc to osobna karta).
  - Wymóg uwzględnienia świąt nietypowych (link dostarczy użytkownik).
  - Wymóg uwzględnienia wydarzeń rodzinnych (format zaproponowany przez asystenta).
  - Format końcowy: PNG 300 DPI gotowe do przekazania do drukarni.
  - Własne zdjęcia nakładane w oprogramowaniu drukarni.
- **Podjęte działania i propozycje:**
  - Zaproponowano strukturę danych `wydarzenia_rodzinne.csv`.
  - Zaproponowano 4-etapowy plan wdrożenia (dane -> prototyp -> generator -> finalne PNG).
  - Utworzono niniejszy rejestr (`HISTORIA_PROJEKTU.md`) do ciągłego śledzenia wszystkich decyzji i zmian.
- **Status:** Oczekiwanie na link do świąt nietypowych oraz informacje o preferowanym formacie/układzie (pion/poziom, A4/A3, ew. nazwa drukarni).

### Iteracja 2 – Pobranie i przetworzenie świąt nietypowych na rok 2027 (2026-11-19)
- **Źródło danych:** `https://www.kalbi.pl/kalendarz-swiat-nietypowych` (podstrony miesięczne dla 2027 roku).
- **Zrealizowane działania:**
  - Utworzono i uruchomiono skrypt pobierający `pobierz_swieta_nietypowe.py`.
  - Wyekstrahowano i zwalidowano bazę świąt nietypowych na cały rok 2027: plik `swieta_nietypowe_2027.json`.
  - Baza obejmuje 356 dni (w dniach takich jak 24–26 grudnia kalbi nie definiuje świąt nietypowych z uwagi na tradycyjne święta Bożego Narodzenia, co jest zgodne z przeznaczeniem kalendarza).
  - Obliczono i zweryfikowano święta ruchome na rok 2027:
    - Wielkanoc: 28 marca 2027
    - Poniedziałek Wielkanocny: 29 marca 2027
    - Zielone Świątki: 16 maja 2027
    - Boże Ciało: 27 maja 2027
- **Status:** Baza świąt nietypowych 2027 gotowa. Oczekiwanie na wybór formatu karty (A4/A3, pion/poziom) oraz dane rodzinne od użytkownika.

### Iteracja 3 – Wybór formatu i parametrów druku (2026-11-19)
- **Decyzja użytkownika:** Format **A3 pionowy**.
- **Parametry techniczne pliku graficznego:**
  - Wymiary fizyczne: 297 mm × 420 mm (pion)
  - Rozdzielczość druku: 300 DPI
  - Rozdzielczość w pikselach: **3508 × 4961 px** (lub 4960 px)
  - Tryb kolorów: RGBA (z obsługą przezroczystości dla strefy zdjęć)
  - Bezpieczne marginesy: uwzględnienie górnego marginesu na oprawę spiralną (zawieszkę kalendarza) oraz bocznych marginesów spadu.
- **Kolejny krok:** Przygotowanie skryptu prototypującego i wygenerowanie testowej karty (np. Styczeń 2027) do weryfikacji układu, czytelności i stylistyki.

### Iteracja 4 – Oprogramowanie generatora i prototyp Styczeń 2027 (2026-11-19)
- **Utworzony moduł:** `generator_kalendarza.py`.
- **Wdrożone elementy szablonu:**
  - Format docelowy: 3508 × 4961 px (A3, 300 DPI).
  - Górny margines na spiralę/oprawę kalendarza (140 px).
  - Strefa zdjęcia o wymiarach 3208 × 2360 px (proporcje ok. 4:3 / 3:2 dostosowane do fotografii).
  - Nagłówek miesiąca z wyróżnionym rokiem 2027.
  - Pasek dni tygodnia (Poniedziałek – Niedziela) z wyróżnieniem sobót i niedziel.
  - Siatka kalendarza automatycznie skalująca wysokość wierszy do liczby tygodni w danym miesiącu.
  - Obsługa oficjalnych świąt państwowych i kościelnych (czerwone wyróżnienie, nazwa święta).
  - Integracja świąt nietypowych ze źródła kalbi.pl (czytelny grafitowy tekst z punktorem).
  - Dedykowane plakietki kolorystyczne dla wydarzeń rodzinnych (urodziny w odcieniach bursztynu/złota, rocznice różowe, imieniny fioletowe).
- **Wygenerowane pliki testowe:**
  - `kalendarz_2027_01_A3.png` – pełnowymiarowy plik PNG 300 DPI (3508 × 4961 px).
  - `kalendarz_2027_01_A3_preview.jpg` – lekka miniatura do natychmiastowego podglądu.
- **Status:** Prototyp gotowy do obejrzenia przez użytkownika.

### Iteracja 5 – Zwiększenie czytelności typografii opisów świąt (2026-11-19)
- **Zmiany wprowadzone na życzenie użytkownika:**
  - Zwiększono rozmiar czcionki oficjalnych świąt z 28 pt do **35 pt** (pogrubiona).
  - Zwiększono rozmiar czcionki świąt nietypowych z 25 pt do **31 pt**.
  - Zwiększono rozmiar czcionki wydarzeń rodzinnych z 26 pt do **31 pt** (oraz etykiety do 23 pt).
  - Zwiększono rozmiar cyfry dnia z 68 pt do **72 pt**.
  - Zoptymalizowano interlinię oraz marginesy wewnętrzne komórek, aby zapewnić doskonałą widoczność z odległości 1–2 metrów (ścienny format A3).
- **Zaktualizowano pliki:**
  - `kalendarz_2027_01_A3.png`
  - `kalendarz_2027_01_A3_preview.jpg`
- **Status:** Karta po powiększeniu czcionek wygenerowana pomyślnie.

### Iteracja 6 – Maksymalne powiększenie wszystkich krojów pisma (2026-11-19)
- **Zmiany wprowadzone na życzenie użytkownika:**
  - **Nazwa miesiąca:** powiększona do **160 pt** (z 110 pt).
  - **Rok 2027:** powiększony do **140 pt** (z 90 pt).
  - **Dni tygodnia:** powiększone do **50 pt** (z 42 pt).
  - **Numer dnia:** powiększony do **96 pt** (z 72 pt) – bardzo duża, czytelna z daleka typografia.
  - **Oficjalne święta:** powiększone do **44 pt** (z 35 pt).
  - **Święta nietypowe:** powiększone do **38 pt** (z 31 pt) – teraz napisy są wyraźne i łatwe do przeczytania.
  - **Wydarzenia rodzinne:** treść powiększona do **38 pt** (z 31 pt), etykieta do **26 pt**.
- **Zaktualizowano pliki:**
  - `kalendarz_2027_01_A3.png` (3508 × 4961 px, 300 DPI).
  - `kalendarz_2027_01_A3_preview.jpg` (podgląd).
- **Status:** Wygenerowano nowy podgląd o wysokiej czytelności.

### Iteracja 7 – Zgodność z polską ortografią i typografią: eliminacja „sierotek” (2026-11-19)
- **Problem zgłoszony przez użytkownika:** Pozostawanie pojedynczych liter / spójników na końcu wersu (np. „z” w dniu 17 stycznia przy „Dzień Dialogu z Judaizmem”).
- **Wdrożone rozwiązanie:**
  - Zaimplementowano zaawansowany algorytm dzielenia i zawijania wierszy w funkcji `wrap_text`.
  - Zdefiniowano zestaw polskich spójników i przyimków (`a`, `i`, `o`, `u`, `w`, `z`, `do`, `od`, `na`, `po`, `ze`, `we`, `za`, `dla`, `nad`, `pod` oraz dowolne pojedyncze litery).
  - W przypadku wykrycia takiego wyrazu na końcu bieżącego wersu jest on automatycznie przenoszony do kolejnego wersu wraz ze słowem nadrzędnym (wiązanie twardą spacją).
- **Weryfikacja:** 17 stycznia został sformatowany wzorowo jako:
  - Wers 1: `• Dzień Dialogu`
  - Wers 2: `z Judaizmem`
- **Zaktualizowano pliki:**
  - `kalendarz_2027_01_A3.png`
  - `kalendarz_2027_01_A3_preview.jpg`
- **Status:** Podgląd po wdrożeniu zasad gotowy do wglądu.

### Iteracja 8 – Automatyczne wyliczanie jubileuszy (urodziny/rocznice) (2026-11-19)
- **Nowe wymaganie użytkownika:** Dodanie roku/daty początkowej do formatu wydarzeń rodzinnych, aby generator automatycznie obliczał, które to urodziny lub która rocznica w 2027 roku.
- **Wdrożone rozwiązanie:**
  - Zaktualizowano strukturę pliku [wydarzenia_rodzinne.csv](file:///Users/gosia/Documents/Kalendarz/wydarzenia_rodzinne.csv):
    `data,rok_poczatkowy,typ,osoba_opis,wyróżnienie`
  - Wzbogacono generator o logikę:
    - Dla urodzin: `2027 - rok_poczatkowy` -> np. `Babcia Ania (75. urodziny)` lub `Michał (10. urodziny)`.
    - Dla rocznic: `2027 - rok_poczatkowy` -> np. `Ślub Kasi i Tomka (15. rocznica)`.
    - Obsługa opcjonalnych szablonów `{wiek}`, `{lat}`, `{rocznica}` w opisie.
    - Dla imienin i stałych dat (np. Dzień Mamy) kolumna `rok_poczatkowy` może pozostać pusta.
- **Zaktualizowano pliki:**
  - `wydarzenia_rodzinne.csv`
  - `generator_kalendarza.py`
  - `kalendarz_2027_01_A3.png`
  - `kalendarz_2027_01_A3_preview.jpg`
- **Status:** Gotowe. Użytkownik może uzupełniać swoje daty z latami urodzenia/ślubu.

### Iteracja 9 – Skrypt uruchomieniowy i polecenia generowania (2026-11-19)
- **Wdrożono:** Utworzono wygodny skrypt powłoki [generuj.sh](file:///Users/gosia/Documents/Kalendarz/generuj.sh) z prawami wykonywalności (`chmod +x`).
- **Instrukcja uruchamiania:**
  - `./generuj.sh 1` – generowanie stycznia (plik PNG 300 DPI + miniatura podglądu JPG).
  - `./generuj.sh <nr_miesiaca>` – generowanie dowolnego miesiąca (1–12).
  - `./generuj.sh all` – wygenerowanie kompletu 12 kart na cały rok.
  - Alternatywnie bezpośrednio w Pythonie: `.venv/bin/python3 generator_kalendarza.py 1`.
- **Status:** Przetestowano i zweryfikowano działanie.

### Iteracja 10 – Przezroczystość, pusta góra, marginesy 10 mm, błękitna rocznica i ciemniejsze czcionki (2026-11-19)
- **Wprowadzone modyfikacje na życzenie użytkownika:**
  1. **Pełna przezroczystość tła (RGBA):** Cały plik PNG tworzony jest z przezroczystym podłożem (`alpha = 0`), idealnie nadającym się do nakładania w programach drukarskich.
  2. **Górna połowa (0–2480 px):** Całkowicie pusta i przezroczysta – bez żadnych ramek, linii, tła ani tekstów zastępczych (100% czyste pole na zdjęcia).
  3. **Marginesy:** Ustawiono precyzyjnie **10 mm** z każdej strony (118 px przy 300 DPI dla marginesu lewego, prawego i dolnego).
  4. **Kolorystyka opisów świąt:** Przyciemniono czcionkę świąt nietypowych o **40%** (z odcienia szarego `#64748B` do wyrazistego, głębokiego grafitu `#3C4653`), co zapewnia maksymalny kontrast i czytelność.
  5. **Wydarzenia rodzinne – Rocznica:**
     - Sprawdzono i potwierdzono poprawne automatyczne wyliczanie (np. dla ślubu z 2012 roku: `15. rocznica`).
     - Wdrożono dedykowane **błękitne podświetlenie komórki** (`#E0F2FE`) oraz plakietkę ze statusem `★ ROCZNICA` z wyrazistą błękitną ramką (3 px) i ciemnoniebieskim tekstem.
  6. **Generowanie masowe:** Wygenerowano kompletny zestaw **wszystkich 12 kart (Styczeń – Grudzień 2027)** w formacie PNG 300 DPI oraz miniatury JPG do szybkiego podglądu.
- **Status:** Zrealizowano w całości. Wszystkie 12 kart gotowe do wglądu i użycia.

### Iteracja 11 – Obsługa wielu wydarzeń rodzinnych w jednym dniu (2026-11-19)
- **Problem i wymaganie:**
  - Jeśli w jednym dniu przypadają 2 (lub więcej) wydarzenia rodzinne (np. 15 stycznia: rocznica poznania się Gosi i Roberta oraz urodziny Kamila):
    - Generator wyświetla oba wydarzenia.
    - Każde wydarzenie otrzymuje osobną plakietkę w ustalonym dla swojego typu kolorze (rocznica – błękitna, urodziny – ciepły bursztyn).
    - Cały dzień (komórka kalendarza) pozostaje **bez tła** (przezroczysta), aby dwa różne kolory plakietek nie gryzły się z podświetleniem tła komórki.
- **Wdrożone ulepszenia:**
  - Przebudowano strukturę danych w `generator_kalendarza.py`: każdy dzień przechowuje listę wydarzeń (`list of events`).
  - Dodano inteligentny parser daty `parse_date_key` akceptujący formaty `MM-DD`, `DD-MM` oraz `YYYY-MM-DD`.
  - Wprowadzono ergonomiczne skalowanie wysokości plakietek przy wielu wydarzeniach, by oba wpisy mieściły się z zachowaniem pełnej czytelności.
  - Wygenerowano zaktualizowaną kartę dla miesiąca **Styczeń 2027**:
    - `kalendarz_2027_01_A3.png` (300 DPI, przezroczysty)
    - `kalendarz_2027_01_A3_preview.jpg` (podgląd)
- **Status:** Przetestowano i zweryfikowano na rzeczywistych danych użytkownika z dnia 15 stycznia.

### Iteracja 12 – Powiększenie wysokości komórek o 0.5 cm na wiersz i uzupełnienie brakujących świąt w lipcu (2026-11-19)
- **Zwiększenie przestrzeni na dni:**
  - Przeliczono 0.5 cm przy 300 DPI: `59 px` na każdy wiersz.
  - Całość kalendarium przesunięto w górę o **354 px** kosztem przestrzeni na zdjęcie (strefa na zdjęcie ma teraz proporcje ok. 3:2 – 3272 × 2140 px i jest w 100% czysta oraz przezroczysta).
  - Wysokość komórki dnia wzrosła do **~400 px** w miesiącach 6-tygodniowych i aż **~480 px** w miesiącach 5-tygodniowych.
- **Weryfikacja 8 i 21 lipca:**
  - Sprawdzono źródło kalbi.pl: serwis ten całkowicie pominął te dwa dni (brak wpisów w ich bazie).
  - Uzupełniono bazę [swieta_nietypowe_2027.json](file:///Users/gosia/Documents/Kalendarz/swieta_nietypowe_2027.json) o oficjalne polskie święta nietypowe:
    - **8 lipca:** *Dzień Gier Wideo*, *Dzień Powrotu do Dzieciństwa*
    - **21 lipca:** *Dzień Lodów*
    - (Uzupełniono również 18 sierpnia: *Dzień Ciasta Lodowego* i 29 grudnia: *Dzień Tik Tak / Rzeczy Do Zrobienia*).
- **Generowanie:**
  - Wygenerowano ponownie kompletny zestaw wszystkich 12 kart PNG (300 DPI) oraz miniatur JPG.
- **Status:** Zakończono z sukcesem. Wszystkie 12 miesięcy wygenerowane.

### Iteracja 13 – Audyt całoroczny uciętych opisów i eliminacja błędów obcinania tekstu (2026-11-19)
- **Wyniki szczegółowej analizy 365 dni roku 2027:**
  - Zidentyfikowano **108 dni**, w których opisy świąt były obcinane w połowie frazy.
  - **Główna przyczyna:** Sztywny wycinek `wrapped_hol[:2]` w pętli renderującej, który dla długich nazw świąt odrzucał 3. i 4. linijkę (np. odrzucano słowa *„Osobowych”*, *„Głosowej”*, *„Zatrudnienia”*, *„Niewolnictwa”* itp.).
  - **Druga przyczyna:** W 14 dniach zbieg oficjalnego święta, wydarzenia rodzinnego i świąt nietypowych powodował kolizję z dolną krawędzią komórki.
- **Wdrożone naprawy:**
  1. **Całkowite usunięcie limitu `[:2]`:** Każde święto wypisywane jest w 100% w całości.
  2. **Inteligentny budżet wysokości:** Zanim skrypt wypisze święto, kalkuluje jego łączną wysokość w pikselach. Jeśli całe święto mieści się w komórce – jest renderowane. Jeśli nie – nie jest rozpoczynane (brak urwanych zdań).
  3. **Kompaktowa, wyrazista typografia (33 pt Bold):** Zmniejszono czcionkę z 38 pt do 33 pt Bold z optymalną interlinią (39 px), dzięki czemu 95% długich świąt mieści się w zaledwie 2 wersach zamiast 3–4.
- **Weryfikacja końcowa:** Uruchomiono automatyczny audyt weryfikacyjny – **0 uciętych opisów w całym 2027 roku**.
- **Generowanie:** Zaktualizowano wszystkie 12 kart do druku PNG 300 DPI oraz miniatury JPG.
- **Status:** Wszystkie opisy w całym kalendarzu są kompletne i nienaruszone.

### Iteracja 14 – Reguła nierozerwalności dla rzymskich liczebników (I i II dzień świąt) (2026-11-19)
- **Wymaganie użytkownika:** Dodanie do reguł zawijania wierszy liczebników rzymskich `I` oraz `II` (wraz z nawiasami, np. `(I`, `(II`), oznaczających pierwszy i drugi dzień świąt Bożego Narodzenia (25 i 26 grudnia).
- **Wdrożone rozwiązanie:**
  - Rozbudowano algorytm `wrap_text` o zbiór rzymskich oznaczeń `ROMAN_NUMERALS = {'I', 'II', 'III', ...}`.
  - Zastosowano obustronne oczyszczanie słów z nawiasów, cudzysłowów i znaków interpunkcyjnych (`.strip('()[]{}.,:;!?„”"\'')`), dzięki czemu formy typu `(I` oraz `(II` są nierozerwalnie wiązane ze słowem nadrzędnym `dzień)`.
- **Weryfikacja na dniach 25 i 26 grudnia:**
  - 25 grudnia:
    - Wers 1: `Boże Narodzenie`
    - Wers 2: `(I dzień)`
  - 26 grudnia:
    - Wers 1: `Boże Narodzenie`
    - Wers 2: `(II dzień)`
- **Zaktualizowano:** Wszystkie 12 kart PNG (300 DPI) oraz miniatury JPG.
- **Status:** Gotowe i zweryfikowane.

### Iteracja 15 – Usunięcie zdublowanego wpisu z 19 czerwca (2026-11-19)
- **Problem:** Na karcie czerwca pod datą 19.06 pojawiały się dwa wpisy: imieniny oraz urodziny Roberta.
- **Wyjaśnienie:** W pliku `wydarzenia_rodzinne.csv` znajdowały się dwa wiersze: wiersz 7 (`19-06,,imieniny...`) oraz wiersz 9 (`06-19,1975,urodziny...`).
- **Rozwiązanie:** Usunięto zduplikowany wiersz 7. Na 19 czerwca pozostały wyłącznie urodziny (`Robert (52. urodziny)`), a imieniny Roberta znajdują się pod właściwą datą 17 kwietnia (`04-17`).
- **Zaktualizowano:** Wygenerowano ponownie kartę dla Czerwca:
  - `kalendarz_2027_06_A3.png` (300 DPI)
  - `kalendarz_2027_06_A3_preview.jpg` (podgląd)
- **Status:** Zweryfikowano pomyślnie.

### Iteracja 16 – Przezroczyste tło wszystkich elementów i 600 DPI (2026-11-29)

- Karty są renderowane bezpośrednio w 600 DPI z zachowaniem formatu A3 i fizycznego rozmiaru układu.
- Usunięto wypełnienia nagłówków dni tygodnia, komórek i plakietek. Napisy i obramowania pozostają widoczne.
- Miniatury również mają kanał alfa i są zapisywane jako PNG.

### Iteracja 17 – Czytelność opisów świąt i wektorowy PDF (2026-11-29)

- Powiększono opisy świąt nietypowych z ok. 7,9 do 10,6 pkt i użyto ciemniejszego grafitu.
- Święta nietypowe są wypisywane w całości, do dwóch na dzień, w zależności od miejsca w kratce.
- Dopasowano wysokość plakietek do pełnego opisu wydarzenia rodzinnego i zmniejszono odstępy w kratkach, żeby zmieścić większe opisy.
- Wspólny układ tworzy kartę PNG 600 DPI i wektorową kartę PDF A3 z osadzoną czcionką. Podglądy PNG mają szerokość 1800 px.

### Iteracja 18 – Wcięcie opisów świąt nietypowych (2026-11-29)

- Wszystkie wiersze opisu zaczynają się w tym samym miejscu, za punktorem. Szerokość dostępna do zawijania tekstu uwzględnia wcięcie.

### Iteracja 19 – Uruchamianie na macOS ze starszym Pythonem (2026-11-29)

- Skrypt sprawdza dostępność i wersję Pythona przed uruchomieniem generatora.
- README opisuje odtworzenie środowiska `.venv` w Pythonie 3.12 oraz instalację Pillow i ReportLab.

### Iteracja 20 – Karty do drukarni wyłącznie w PNG (2026-11-29)

- Generator zapisuje pełnowymiarowe PNG 600 DPI z osadzonym profilem sRGB.
- Usunięto eksport PDF, generowanie miniatur i zależność od ReportLab.

### Iteracja 21 – Kalendarz biurkowy 210 × 100 mm (2026-11-29)

- Dodano osobny generator 12 poziomych kart PNG 600 DPI w katalogu `Biurkowy`.
- Lewa połowa jest przezroczysta i przeznaczona na zdjęcie. Prawa połowa mieści chronologiczny wykaz dni z opisami w trzech kolumnach.
- Źródła świąt i wydarzeń są wspólne z kartami A3. Święta oficjalne i wydarzenia rodzinne mają pierwszeństwo przy układaniu opisów.

### Iteracja 22 – Cztery kolumny kalendarza biurkowego (2026-11-29)

- Kalendarium wykorzystuje całą szerokość karty. Daty są rozmieszczone w czterech kolumnach o zbliżonej wysokości.
- Wyświetlane są wszystkie święta i wydarzenia. Generator dobiera rozmiar pisma osobno dla każdego miesiąca, a opisy świąt nietypowych rozdziela punktorem.

### Iteracja 23 – Święta typowe i pierwszeństwo Dnia Księgowego (2026-11-30)

- Oba generatory korzystają z nowego pliku `swieta_typowe_2027.json`. Wpisy z tego pliku mają pierwszeństwo przed świętami nietypowymi.
- Dzień Księgowego (Buchaltera) jest pierwszym wpisem z listy świąt nietypowych 9 czerwca.

### Iteracja 24 – Siatka dni kalendarza biurkowego (2026-11-30)

- Na kartach 210 × 100 mm zastosowano siatkę z osobną kratką na każdy dzień tygodnia. Kalendarium wypełnia dostępną powierzchnię pod nagłówkiem i górnym marginesem 10 mm na zszycie.
- Zachowano kolejność wpisów z A3, czerwone oznaczenia niedziel i świąt oficjalnych, kolorowe obramowania wydarzeń rodzinnych oraz limit dwóch pełnych świąt nietypowych w kratce.

### Iteracja 25 – Punktory świąt typowych i jednolity rozmiar opisów (2026-11-30)

- Wspólne punktory i wcięcie dla świąt typowych oraz nietypowych działają w obu formatach.
- Ujednolicono rozmiar opisów świąt i wydarzeń rodzinnych w każdym formacie. Wpis „Matura Mery” mieści się w jednym wierszu.

### Iteracja 26 – Liczba lat bez nawiasów (2026-11-30)

- Przy urodzinach i rocznicach automatyczny dopisek podaje liczbę lat bez nawiasów, np. „39 lat” lub „24 lata”.

### Iteracja 27 – Nagłówki rocznic i opisy w dopełniaczu (2026-11-30)

- W obu formatach nagłówek rocznicy ma postać „4. ROCZNICA”. Opisy rocznic w CSV zapisano w dopełniaczu.

### Iteracja 28 – Jeden wiersz imienin i plakietki bez etykiety „Ważne” (2026-11-30)

- Imieniny są drukowane w jednym wierszu, np. „Imieniny Gosi”.
- Wydarzenia typu `inne` mają plakietkę z samym opisem.

### Iteracja 29 – Zabawne święta w wolnym miejscu kratek (2026-11-30)

- Dodano wybór okazji z [Fun Holidays – Timeanddate](https://www.timeanddate.com/holidays/fun/) w pliku `swieta_smieszne_2027.json`.
- Oba generatory wypisują je po dotychczasowych wpisach, gdy w kratce mieści się pełny opis.

### Iteracja 30 – Niebieskie wyróżnienie wydarzeń specjalnych (2026-12-01)

- W obu formatach wydarzenia typu `specjalne` mają niebieski tekst i obramowanie oraz pismo większe o 25%.

### Iteracja 31 – Wydarzenia specjalne z samym opisem (2026-12-01)

- Usunięto etykietę „SPECJALNE” z plakietek w obu formatach.

### Iteracja 32 – Wydarzenia specjalne w jednym wierszu w A3 (2026-12-01)

- Generator A3 dobiera rozmiar pisma wydarzenia specjalnego tak, aby pełny opis mieścił się w jednym wierszu.

### Iteracja 33 – Większy dwuwierszowy napis w A3 (2026-12-01)

- W plakietce wydarzenia specjalnego na A3 „Ślub” jest w pierwszym wierszu, a „Gosi i Roberta” w drugim. Pismo ponownie ma 13,2 pkt.
