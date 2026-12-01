import os
import json
import csv
import calendar
from PIL import Image, ImageCms, ImageDraw, ImageFont

DPI = 600
MM_PER_INCH = 25.4
PAGE_WIDTH_MM = 297
PAGE_HEIGHT_MM = 420
PAGE_WIDTH = round(PAGE_WIDTH_MM * DPI / MM_PER_INCH)
PAGE_HEIGHT = round(PAGE_HEIGHT_MM * DPI / MM_PER_INCH)
SRGB_PROFILE = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def px(design_px):
    """Przelicza piksele pierwotnego układu 300 DPI na rozdzielczość druku."""
    return round(design_px * DPI / 300)


MARGIN_LEFT = MARGIN_RIGHT = MARGIN_BOTTOM = round(10 * DPI / MM_PER_INCH)

# Przezroczysta strefa na zdjęcie kończy się przed nagłówkiem miesiąca.
HEADER_Y1 = px(2140)
HEADER_Y2 = px(2340)
GRID_Y2 = PAGE_HEIGHT - MARGIN_BOTTOM
GRID_WIDTH = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT

# Kolory (Paleta elegancka / drukarska)
COLOR_BORDER = (203, 213, 225, 255)       # Delikatna szara siatka (#CBD5E1)
COLOR_TEXT_MAIN = (15, 23, 42, 255)        # Głęboki grafit/czerń (#0F172A)
COLOR_RED = (200, 30, 30, 255)             # Czerwień świąteczna / niedzielna
COLOR_SATURDAY = (71, 85, 105, 255)        # Sobota (#475569)
COLOR_ACCENT = (194, 65, 12, 255)          # Akcent (rok 2027)
SPECIAL_FONT_SCALE = 1.25

# Kolory obramowań i tekstu wydarzeń rodzinnych
BADGE_COLORS = {
    'urodziny': {
        'border': (245, 158, 11, 255),    # Złoty brzeg (#F59E0B)
        'text': (146, 64, 14, 255),       # Ciemny bursztyn
        'label': 'URODZINY'
    },
    'rocznica': {
        'border': (2, 132, 199, 255),     # Wyrazisty błękit (#0284C7)
        'text': (3, 105, 161, 255),       # Ciemny błękit (#0369A1)
        'label': 'ROCZNICA'
    },
    'imieniny': {
        'border': (99, 102, 241, 255),
        'text': (55, 48, 163, 255)
    },
    'specjalne': {
        'border': (59, 130, 246, 255),
        'text': (29, 78, 216, 255)
    },
    'inne': {
        'border': (34, 197, 94, 255),
        'text': (22, 101, 52, 255)
    }
}

# Czcionki macOS
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
font_title = ImageFont.truetype(FONT_PATH, px(160))
font_year = ImageFont.truetype(FONT_PATH, px(140))
font_weekday = ImageFont.truetype(FONT_PATH, px(50))
font_day_num = ImageFont.truetype(FONT_PATH, px(96))
font_holiday = ImageFont.truetype(FONT_PATH, px(44))
font_special = ImageFont.truetype(FONT_PATH, round(font_holiday.size * SPECIAL_FONT_SCALE))

POLISH_MONTHS = [
    "", "STYCZEŃ", "LUTY", "MARZEC", "KWIECIEŃ", "MAJ", "CZERWIEC",
    "LIPIEC", "SIERPIEŃ", "WRZESIEŃ", "PAŹDZIERNIK", "LISTOPAD", "GRUDZIEŃ"
]

WEEKDAYS = ["PONIEDZIAŁEK", "WTOREK", "ŚRODA", "CZWARTEK", "PIĄTEK", "SOBOTA", "NIEDZIELA"]

# Oficjalne dni wolne i tradycyjne w Polsce na 2027 rok
OFFICIAL_HOLIDAYS_2027 = {
    "2027-01-01": "Nowy Rok",
    "2027-01-06": "Święto Trzech Króli",
    "2027-03-28": "Wielkanoc",
    "2027-03-29": "Poniedziałek Wielkanocny",
    "2027-05-01": "Święto Pracy",
    "2027-05-03": "Święto Konstytucji 3 Maja",
    "2027-05-16": "Zielone Świątki",
    "2027-05-27": "Boże Ciało",
    "2027-08-15": "Wniebowzięcie NMP / Wojska Polskiego",
    "2027-11-01": "Wszystkich Świętych",
    "2027-11-11": "Święto Niepodległości",
    "2027-12-24": "Wigilia Bożego Narodzenia",
    "2027-12-25": "Boże Narodzenie (I dzień)",
    "2027-12-26": "Boże Narodzenie (II dzień)",
}

def load_holidays(filename):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_unconventional_holidays():
    return load_holidays("swieta_nietypowe_2027.json")


def load_typical_holidays():
    return load_holidays("swieta_typowe_2027.json")


def load_fun_holidays():
    return load_holidays("swieta_smieszne_2027.json")


def parse_date_key(d, target_year=2027):
    """Inteligentne parsowanie daty z CSV (MM-DD, DD-MM, YYYY-MM-DD)."""
    d = d.strip()
    if not d:
        return None
    d = d.replace('/', '-').replace('.', '-')
    parts = [p.strip() for p in d.split('-') if p.strip()]
    if len(parts) == 2:
        try:
            p1, p2 = int(parts[0]), int(parts[1])
            if p1 > 12 and 1 <= p2 <= 12:  # format DD-MM
                month, day = p2, p1
            elif 1 <= p1 <= 12 and 1 <= p2 <= 31:  # format MM-DD
                month, day = p1, p2
            else:
                return None
            return f"{target_year}-{month:02d}-{day:02d}"
        except ValueError:
            return None
    elif len(parts) == 3:
        try:
            if len(parts[0]) == 4:
                return f"{target_year}-{int(parts[1]):02d}-{int(parts[2]):02d}"
            elif len(parts[2]) == 4:
                return f"{target_year}-{int(parts[1]):02d}-{int(parts[0]):02d}"
        except ValueError:
            return None
    return None

def load_family_events(target_year=2027):
    """Wczytuje wydarzenia rodzinne, przechowując listę wszystkich wydarzeń dla danego dnia."""
    events = {}  # date_key -> list of events
    if os.path.exists("wydarzenia_rodzinne.csv"):
        with open("wydarzenia_rodzinne.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                raw_d = row.get("data", "")
                date_key = parse_date_key(raw_d, target_year)
                if not date_key:
                    continue
                
                raw_typ = row.get("typ", "inne").strip()
                typ = raw_typ.lower()
                opis = row.get("osoba_opis", "").strip()
                rok_pocz_raw = row.get("rok_poczatkowy", "").strip()
                wyroznienie = row.get("wyróżnienie", "nie").strip().lower() == "tak"
                lata_rocznicy = None
                
                # Obliczanie wieku / rocznicy
                if rok_pocz_raw:
                    try:
                        start_year = int(rok_pocz_raw[:4])
                        roznica = target_year - start_year
                        if roznica > 0:
                            if typ == "rocznica":
                                lata_rocznicy = roznica
                            if "{wiek}" in opis:
                                opis = opis.replace("{wiek}", str(roznica))
                            elif "{lat}" in opis:
                                opis = opis.replace("{lat}", str(roznica))
                            elif "{rocznica}" in opis:
                                opis = opis.replace("{rocznica}", f"{roznica}.")
                            elif typ == "urodziny":
                                if roznica == 1:
                                    jednostka = "rok"
                                elif roznica % 10 in (2, 3, 4) and roznica % 100 not in (12, 13, 14):
                                    jednostka = "lata"
                                else:
                                    jednostka = "lat"
                                opis = f"{opis} {roznica} {jednostka}".strip()
                            elif typ != "rocznica":
                                opis = f"{opis} ({roznica}. jubileusz)"
                    except ValueError:
                        pass

                if typ == "imieniny":
                    parts = opis.split(maxsplit=1)
                    if parts and parts[0].casefold() == "imieniny":
                        opis = parts[1] if len(parts) == 2 else ""
                    opis = f"Imieniny {opis}".strip()

                if date_key not in events:
                    events[date_key] = []
                
                events[date_key].append({
                    "typ": typ,
                    "raw_typ": raw_typ,
                    "opis": opis,
                    "lata_rocznicy": lata_rocznicy,
                    "wyroznienie": wyroznienie
                })
    return events

def text_width(text, font):
    left, _, right, _ = font.getbbox(text)
    return right - min(0, left)


def draw_fitted_line(draw, xy, text, *, font, fill, width, anchor=None):
    if text_width(text, font) <= width:
        draw.text(xy, text, font=font, fill=fill, anchor=anchor)
        return

    # Zachowaj wysokość pisma, gdy pełny wpis imienin jest za szeroki.
    left, top, right, bottom = font.getbbox(text, anchor=anchor)
    mask = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(mask).text((-left, -top), text, font=font, fill=255, anchor=anchor)
    fitted = mask.resize((width, mask.height), Image.Resampling.LANCZOS)
    x, y = xy
    draw.bitmap((x, y + top), fitted, fill=fill)


def family_badge_label(event, *, omit_redundant=False):
    kind = event["typ"]
    if kind in ("imieniny", "inne", "specjalne"):
        return ""
    if kind == "rocznica":
        years = event.get("lata_rocznicy")
        label = BADGE_COLORS[kind]["label"]
        return f"{years}. {label}" if years else label
    description = event["opis"].casefold()
    if kind == "urodziny":
        if omit_redundant and "urodzin" in description:
            return ""
        return f"♦ {BADGE_COLORS[kind]['label']}"
    raw_type = event.get("raw_typ", "")
    custom_label = raw_type.casefold()
    if custom_label in ("", "ważne"):
        return ""
    if description == custom_label or description.startswith(custom_label + " "):
        return ""
    return f"♦ {raw_type.upper()}"


def wrap_text(text, font, max_width):
    """
    Zawija tekst zgodnie z polskimi zasadami typografii i ortografii:
    - zapobiega pozostawianiu tzw. sierotek / wiszących spójników i przyimków
      (pojedyncze litery: a, i, o, u, w, z oraz krótkie: do, od, na, po, ze, we, za, dla, nad, pod)
    - zapobiega pozostawianiu rzymskich liczebników (I, II, III itp.) oznaczających np. I i II dzień świąt
      oraz wyrażeń w nawiasach typu (I, (II.
    """
    words = text.split()
    if len(words) >= 2 and words[-2].isdecimal() and words[-1] in ("rok", "lata", "lat"):
        words[-2:] = [" ".join(words[-2:])]
    return wrap_words(words, font, max_width)


def wrap_words(words, font, max_width):
    """Zawija fragmenty, zachowując spacje wewnątrz każdego fragmentu."""
    ORPHANS = {'a', 'i', 'o', 'u', 'w', 'z', 'do', 'od', 'na', 'po', 'ze', 'we', 'za', 'dla', 'nad', 'pod'}
    ROMAN_NUMERALS = {'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'}
    if not words:
        return []
    
    lines = []
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        if text_width(test_line, font) <= max_width:
            current_line.append(word)
        else:
            if current_line:
                next_line = [word]
                clean_w = current_line[-1].strip('()[]{}.,:;!?„”"\'')
                while (len(current_line) > 1 and current_line[-1] != '•' and 
                       ((len(clean_w) == 1 and clean_w.isalpha()) or 
                        clean_w.lower() in ORPHANS or 
                        clean_w in ROMAN_NUMERALS) and
                       text_width(" ".join([current_line[-1], *next_line]), font) <= max_width):
                    next_line.insert(0, current_line.pop())
                    clean_w = current_line[-1].strip('()[]{}.,:;!?„”"\'') if current_line else ''
                
                lines.append(" ".join(current_line))
                current_line = next_line
            else:
                lines.append(word)
                current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines


def draw_bulleted_holiday(draw, x, y, lines, indent, line_step):
    draw.text((x, y), "•", fill=COLOR_TEXT_MAIN, font=font_holiday)
    for line in lines:
        draw.text((x + indent, y), line, fill=COLOR_TEXT_MAIN, font=font_holiday)
        y += line_step
    return y


def draw_month(draw, year, month, unconventional, family_events, *, typical_holidays=None, fun_holidays=None):
    typical_holidays = typical_holidays or {}
    fun_holidays = fun_holidays or {}
    # --- NAGŁÓWEK MIESIĄCA ---
    month_name = POLISH_MONTHS[month]
    draw.text((MARGIN_LEFT + px(20), HEADER_Y1 + px(10)), month_name, fill=COLOR_TEXT_MAIN, font=font_title)
    
    # Rok
    year_str = str(year)
    w_year = text_width(year_str, font_year)
    draw.text((PAGE_WIDTH - MARGIN_RIGHT - w_year - px(20), HEADER_Y1 + px(25)), year_str, fill=COLOR_ACCENT, font=font_year)

    # Linia oddzielająca nagłówek od siatki
    draw.line([MARGIN_LEFT, HEADER_Y2, PAGE_WIDTH - MARGIN_RIGHT, HEADER_Y2], fill=COLOR_BORDER, width=px(4))

    # --- NAGŁÓWKI DNI TYGODNIA ---
    col_width = GRID_WIDTH / 7.0
    weekday_h = px(80)
    weekday_y1 = HEADER_Y2 + px(15)
    weekday_y2 = weekday_y1 + weekday_h

    for col in range(7):
        col_x1 = int(MARGIN_LEFT + col * col_width)
        col_x2 = int(MARGIN_LEFT + (col + 1) * col_width)
        
        draw.rectangle([col_x1, weekday_y1, col_x2, weekday_y2], outline=COLOR_BORDER, width=px(2))
        
        day_text = WEEKDAYS[col]
        txt_col = COLOR_RED if col == 6 else (COLOR_SATURDAY if col == 5 else COLOR_TEXT_MAIN)
        
        _, top, _, bottom = font_weekday.getbbox(day_text)
        dw, dh = text_width(day_text, font_weekday), bottom - top
        draw.text((col_x1 + (col_width - dw) / 2, weekday_y1 + (weekday_h - dh) / 2 - px(4)), day_text, fill=txt_col, font=font_weekday)

    # --- SIATKA KALENDARZA ---
    cal_matrix = calendar.monthcalendar(year, month)
    num_rows = len(cal_matrix)
    grid_start_y = weekday_y2 + px(10)
    row_height = (GRID_Y2 - grid_start_y) / float(num_rows)
    holiday_line_step = px(52)
    holiday_indent = text_width("• ", font_holiday)

    for row_idx, week in enumerate(cal_matrix):
        cell_y1 = int(grid_start_y + row_idx * row_height)
        cell_y2 = int(grid_start_y + (row_idx + 1) * row_height)

        for col_idx, day_num in enumerate(week):
            cell_x1 = int(MARGIN_LEFT + col_idx * col_width)
            cell_x2 = int(MARGIN_LEFT + (col_idx + 1) * col_width)

            # Rysowanie kratki dnia (ramki)
            draw.rectangle([cell_x1, cell_y1, cell_x2, cell_y2], outline=COLOR_BORDER, width=px(2))

            if day_num == 0:
                continue

            date_key = f"{year}-{month:02d}-{day_num:02d}"
            is_sunday = (col_idx == 6)
            is_saturday = (col_idx == 5)
            is_official_holiday = date_key in OFFICIAL_HOLIDAYS_2027
            official_name = OFFICIAL_HOLIDAYS_2027.get(date_key, "")

            day_family_events = family_events.get(date_key, [])

            # Numer dnia
            num_color = COLOR_RED if (is_sunday or is_official_holiday) else (COLOR_SATURDAY if is_saturday else COLOR_TEXT_MAIN)
            draw.text((cell_x1 + px(18), cell_y1 + px(10)), str(day_num), fill=num_color, font=font_day_num)

            # Pozycja Y dla kolejnych wpisów w komórce
            content_y = cell_y1 + px(109)
            max_content_w = int(col_width - px(32))
            bullet_x = cell_x1 + px(18)
            holiday_text_width = max_content_w - holiday_indent

            # A. Święta oficjalne i typowe okazje
            if official_name:
                lines = wrap_text(official_name, font_holiday, max_content_w)
                for line in lines:
                    draw.text((bullet_x, content_y), line, fill=COLOR_RED, font=font_holiday)
                    content_y += holiday_line_step
                content_y += px(8)

            for name in typical_holidays.get(date_key, []):
                lines = wrap_text(name, font_holiday, holiday_text_width)
                if lines:
                    content_y = draw_bulleted_holiday(
                        draw, bullet_x, content_y, lines, holiday_indent, holiday_line_step
                    ) + px(5)

            # B. Wydarzenia rodzinne
            for event in day_family_events:
                kind = event["typ"]
                style = BADGE_COLORS.get(kind, BADGE_COLORS["inne"])
                label = family_badge_label(event)
                description = event["opis"]
                fit_lines = kind in ("imieniny", "specjalne")
                badge_text_width = int(col_width - px(40))
                badge_font = font_special if kind == "specjalne" else font_holiday
                if kind == "specjalne":
                    description_lines = description.split(maxsplit=1)
                    while badge_font.size > 1 and any(
                        text_width(line, badge_font) > badge_text_width for line in description_lines
                    ):
                        badge_font = font_special.font_variant(size=badge_font.size - 1)
                elif kind == "imieniny" and description:
                    description_lines = [description]
                else:
                    description_lines = wrap_text(description, badge_font, badge_text_width)
                badge_line_step = round(holiday_line_step * (badge_font.size / font_holiday.size))
                lines = wrap_text(label, badge_font, badge_text_width) if label else []
                lines.extend(description_lines)
                if not lines:
                    continue
                top = badge_font.getbbox(lines[0])[1]
                text_y = content_y + px(6) - top
                text_bottom = max(
                    index * badge_line_step + badge_font.getbbox(line)[3]
                    for index, line in enumerate(lines)
                )
                badge_bottom = text_y + text_bottom + px(6)
                if badge_bottom > cell_y2 - px(10):
                    continue
                highlighted = event["wyroznienie"] or kind == "rocznica"
                draw.rounded_rectangle(
                    [cell_x1 + px(10), content_y, cell_x2 - px(10), badge_bottom],
                    radius=px(8), outline=style["border"], width=px(3 if highlighted else 2),
                )
                for line in lines:
                    position = (cell_x1 + px(20), text_y)
                    if fit_lines:
                        draw_fitted_line(
                            draw, position, line, font=badge_font, fill=style["text"], width=badge_text_width
                        )
                    else:
                        draw.text(position, line, fill=style["text"], font=badge_font)
                    text_y += badge_line_step
                content_y = badge_bottom + px(6)

            # C. Do dwóch świąt nietypowych, a potem zabawne wpisy, jeśli się mieszczą.
            extras = fun_holidays.get(date_key, [])
            for names, limit in ((unconventional.get(date_key, []), 2), (extras, len(extras))):
                rendered_count = 0
                for holiday in names:
                    lines = wrap_text(holiday, font_holiday, holiday_text_width)
                    if not lines:
                        continue
                    needed_h = len(lines) * holiday_line_step
                    if content_y + needed_h > cell_y2 - px(6):
                        continue
                    if any(text_width(line, font_holiday) > holiday_text_width for line in lines):
                        continue
                    content_y = draw_bulleted_holiday(
                        draw, bullet_x, content_y, lines, holiday_indent, holiday_line_step
                    ) + px(5)
                    rendered_count += 1
                    if rendered_count == limit:
                        break


def generate_month(year, month, output_png_path):
    unconventional = load_unconventional_holidays()
    typical = load_typical_holidays()
    fun = load_fun_holidays()
    family_events = load_family_events(year)
    img = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw_month(
        ImageDraw.Draw(img), year, month, unconventional, family_events,
        typical_holidays=typical, fun_holidays=fun,
    )
    print(f"Zapisywanie karty: {output_png_path} ({PAGE_WIDTH}x{PAGE_HEIGHT} px, przezroczyste tło)...")
    img.save(output_png_path, "PNG", dpi=(DPI, DPI), icc_profile=SRGB_PROFILE, optimize=True)


if __name__ == "__main__":
    import sys
    month_arg = sys.argv[1] if len(sys.argv) > 1 else "1"
    if month_arg.lower() == "all":
        for m in range(1, 13):
            out_file = f"kalendarz_2027_{m:02d}_A3.png"
            generate_month(2027, m, out_file)
    else:
        m = int(month_arg)
        out_file = f"kalendarz_2027_{m:02d}_A3.png"
        generate_month(2027, m, out_file)
