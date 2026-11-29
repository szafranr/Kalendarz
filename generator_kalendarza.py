import os
import json
import csv
import calendar
from PIL import Image, ImageDraw, ImageFont

# --- STAŁE I KONFIGURACJA A3 300 DPI ---
DPI = 300
PAGE_WIDTH = 3508
PAGE_HEIGHT = 4961

# Marginesy 10 mm (10 mm * 300 DPI / 25.4 mm = 118 px)
MARGIN_LEFT = 118
MARGIN_RIGHT = 118
MARGIN_BOTTOM = 118

# Podział strony: 
# Zwiększono przestrzeń na dni o 0.5 cm na wiersz (~354 px łącznie) kosztem górnej strefy na zdjęcie.
# Górna strefa na zdjęcie (0 - 2140 px) pozostaje w 100% czysta i przezroczysta (proporcja 3:2).
HEADER_Y1 = 2140
HEADER_Y2 = 2340

GRID_Y1 = 2355
GRID_Y2 = PAGE_HEIGHT - MARGIN_BOTTOM
GRID_WIDTH = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT

# Kolory (Paleta elegancka / drukarska)
COLOR_BORDER = (203, 213, 225, 255)       # Delikatna szara siatka (#CBD5E1)
COLOR_TEXT_MAIN = (15, 23, 42, 255)        # Głęboki grafit/czerń (#0F172A)
COLOR_TEXT_MUTED = (60, 70, 83, 255)       # Opisy świąt: przyciemnione o 40% (zamiast 100, 116, 139) -> wyrazisty ciemny grafit
COLOR_RED = (200, 30, 30, 255)             # Czerwień świąteczna / niedzielna
COLOR_SATURDAY = (71, 85, 105, 255)        # Sobota (#475569)
COLOR_WEEKDAY_HEADER = (248, 250, 252, 230)# Tło nagłówków dni tygodnia
COLOR_ACCENT = (194, 65, 12, 255)          # Akcent (rok 2027)

# Kolory plakietek i podświetleń dla wydarzeń rodzinnych
BADGE_COLORS = {
    'urodziny': {
        'bg': (254, 243, 199, 255),       # Ciepły bursztyn (#FEF3C7)
        'border': (245, 158, 11, 255),    # Złoty brzeg (#F59E0B)
        'text': (146, 64, 14, 255),       # Ciemny bursztyn
        'cell_bg': (254, 243, 199, 160),  # Podświetlenie komórki
        'label': 'URODZINY'
    },
    'rocznica': {
        'bg': (224, 242, 254, 255),       # Błękitne tło (#E0F2FE)
        'border': (2, 132, 199, 255),     # Wyrazisty błękit (#0284C7)
        'text': (3, 105, 161, 255),       # Ciemny błękit (#0369A1)
        'cell_bg': (224, 242, 254, 180),  # Wyraźne błękitne podświetlenie komórki
        'label': 'ROCZNICA'
    },
    'imieniny': {
        'bg': (238, 242, 255, 255),       # Delikatny fiolet/lawenda (#EEF2FF)
        'border': (99, 102, 241, 255),
        'text': (55, 48, 163, 255),
        'cell_bg': (238, 242, 255, 140),
        'label': 'IMIENINY'
    },
    'inne': {
        'bg': (220, 252, 231, 255),       # Miętowy zielony (#DCFCE7)
        'border': (34, 197, 94, 255),
        'text': (22, 101, 52, 255),
        'cell_bg': (220, 252, 231, 140),
        'label': 'WAŻNE'
    }
}

# Czcionki macOS
FONT_DIR = "/System/Library/Fonts/Supplemental"
font_title = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 160)
font_year = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 140)
font_weekday = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 50)
font_day_num = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 96)
font_holiday_official = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 44)
font_unconventional = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 33)
font_family = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 38)
font_badge_tag = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 25)

# Bardziej kompaktowe czcionki gdy w jednym dniu są >= 2 wydarzenia
font_family_compact = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 33)
font_badge_tag_compact = ImageFont.truetype(os.path.join(FONT_DIR, "Arial Bold.ttf"), 22)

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

def load_unconventional_holidays():
    if os.path.exists("swieta_nietypowe_2027.json"):
        with open("swieta_nietypowe_2027.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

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
                
                # Obliczanie wieku / rocznicy
                if rok_pocz_raw:
                    try:
                        start_year = int(rok_pocz_raw[:4])
                        roznica = target_year - start_year
                        if roznica > 0:
                            if "{wiek}" in opis:
                                opis = opis.replace("{wiek}", str(roznica))
                            elif "{lat}" in opis:
                                opis = opis.replace("{lat}", str(roznica))
                            elif "{rocznica}" in opis:
                                opis = opis.replace("{rocznica}", f"{roznica}.")
                            else:
                                if typ == "urodziny":
                                    if "urodzin" in opis.lower():
                                        opis = f"{opis} ({roznica} lat)"
                                    else:
                                        opis = f"{opis} ({roznica}. urodziny)"
                                elif typ == "rocznica":
                                    if "rocznic" in opis.lower():
                                        opis = f"{opis} ({roznica}. rocznica)"
                                    else:
                                        opis = f"{opis} ({roznica}. rocznica)"
                                else:
                                    opis = f"{opis} ({roznica}. jubileusz)"
                    except ValueError:
                        pass
                
                if date_key not in events:
                    events[date_key] = []
                
                events[date_key].append({
                    "typ": typ,
                    "raw_typ": raw_typ,
                    "opis": opis,
                    "wyroznienie": wyroznienie
                })
    return events

def wrap_text(text, font, max_width, draw):
    """
    Zawija tekst zgodnie z polskimi zasadami typografii i ortografii:
    - zapobiega pozostawianiu tzw. sierotek / wiszących spójników i przyimków
      (pojedyncze litery: a, i, o, u, w, z oraz krótkie: do, od, na, po, ze, we, za, dla, nad, pod)
    - zapobiega pozostawianiu rzymskich liczebników (I, II, III itp.) oznaczających np. I i II dzień świąt
      oraz wyrażeń w nawiasach typu (I, (II.
    """
    ORPHANS = {'a', 'i', 'o', 'u', 'w', 'z', 'do', 'od', 'na', 'po', 'ze', 'we', 'za', 'dla', 'nad', 'pod'}
    ROMAN_NUMERALS = {'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'}
    words = text.split()
    if not words:
        return []
    
    lines = []
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                clean_w = current_line[-1].strip('()[]{}.,:;!?„”"\'')
                while (len(current_line) > 1 and current_line[-1] != '•' and 
                       ((len(clean_w) == 1 and clean_w.isalpha()) or 
                        clean_w.lower() in ORPHANS or 
                        clean_w in ROMAN_NUMERALS)):
                    popped = current_line.pop()
                    word = popped + " " + word
                    clean_w = current_line[-1].strip('()[]{}.,:;!?„”"\'') if current_line else ''
                
                lines.append(" ".join(current_line))
                current_line = word.split()
            else:
                lines.append(word)
                current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def generate_month(year, month, output_png_path):
    # Całe tło przezroczyste: RGBA (0, 0, 0, 0)
    img = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    unconventional = load_unconventional_holidays()
    family_events = load_family_events(year)

    # --- 1. GÓRNA POŁOWA (0 do 2480 px): CAŁKOWICIE PUSTA I PRZEZROCZYSTA ---

    # --- 2. NAGŁÓWEK MIESIĄCA (Dolna połowa) ---
    month_name = POLISH_MONTHS[month]
    draw.text((MARGIN_LEFT + 20, HEADER_Y1 + 10), month_name, fill=COLOR_TEXT_MAIN, font=font_title)
    
    # Rok z ozdobną belką
    year_str = str(year)
    bbox_year = draw.textbbox((0, 0), year_str, font=font_year)
    w_year = bbox_year[2] - bbox_year[0]
    draw.text((PAGE_WIDTH - MARGIN_RIGHT - w_year - 20, HEADER_Y1 + 25), year_str, fill=COLOR_ACCENT, font=font_year)

    # Linia oddzielająca nagłówek od siatki
    draw.line([MARGIN_LEFT, HEADER_Y2, PAGE_WIDTH - MARGIN_RIGHT, HEADER_Y2], fill=COLOR_BORDER, width=4)

    # --- 3. NAGŁÓWKI DNI TYGODNIA ---
    col_width = GRID_WIDTH / 7.0
    weekday_h = 80
    weekday_y1 = HEADER_Y2 + 15
    weekday_y2 = weekday_y1 + weekday_h

    for col in range(7):
        col_x1 = int(MARGIN_LEFT + col * col_width)
        col_x2 = int(MARGIN_LEFT + (col + 1) * col_width)
        
        draw.rectangle([col_x1, weekday_y1, col_x2, weekday_y2], fill=COLOR_WEEKDAY_HEADER)
        draw.rectangle([col_x1, weekday_y1, col_x2, weekday_y2], outline=COLOR_BORDER, width=2)
        
        day_text = WEEKDAYS[col]
        txt_col = COLOR_RED if col == 6 else (COLOR_SATURDAY if col == 5 else COLOR_TEXT_MAIN)
        
        bbox_d = draw.textbbox((0, 0), day_text, font=font_weekday)
        dw, dh = bbox_d[2] - bbox_d[0], bbox_d[3] - bbox_d[1]
        draw.text((col_x1 + (col_width - dw) / 2, weekday_y1 + (weekday_h - dh) / 2 - 4), day_text, fill=txt_col, font=font_weekday)

    # --- 4. SIATKA KALENDARZA ---
    cal_matrix = calendar.monthcalendar(year, month)
    num_rows = len(cal_matrix)
    grid_start_y = weekday_y2 + 10
    row_height = (GRID_Y2 - grid_start_y) / float(num_rows)

    for row_idx, week in enumerate(cal_matrix):
        cell_y1 = int(grid_start_y + row_idx * row_height)
        cell_y2 = int(grid_start_y + (row_idx + 1) * row_height)

        for col_idx, day_num in enumerate(week):
            cell_x1 = int(MARGIN_LEFT + col_idx * col_width)
            cell_x2 = int(MARGIN_LEFT + (col_idx + 1) * col_width)

            # Rysowanie kratki dnia (ramki)
            draw.rectangle([cell_x1, cell_y1, cell_x2, cell_y2], outline=COLOR_BORDER, width=2)

            if day_num == 0:
                continue

            date_key = f"{year}-{month:02d}-{day_num:02d}"
            is_sunday = (col_idx == 6)
            is_saturday = (col_idx == 5)
            is_official_holiday = date_key in OFFICIAL_HOLIDAYS_2027
            official_name = OFFICIAL_HOLIDAYS_2027.get(date_key, "")

            day_family_events = family_events.get(date_key, [])
            num_family_events = len(day_family_events)

            # --- PODŚWIETLENIE TŁA KOMÓRKI ---
            # ZASADA: Jeśli są 2 lub więcej wydarzenia rodzinne w jednym dniu -> CAŁY DZIEŃ ZOSTAJE BEZ TŁA!
            if num_family_events >= 2:
                pass  # Całkowicie bez tła komórki (przezroczyste), każde wydarzenie ma własną plakietkę
            elif num_family_events == 1:
                ev_data = day_family_events[0]
                ev_type = ev_data.get('typ', '')
                is_rocznica = (ev_type == 'rocznica')
                is_highlighted = ev_data.get('wyroznienie', False) or is_rocznica

                if is_rocznica:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=BADGE_COLORS['rocznica']['cell_bg'])
                elif is_highlighted and ev_type in BADGE_COLORS:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=BADGE_COLORS[ev_type]['cell_bg'])
                elif is_official_holiday or is_sunday:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=(254, 242, 242, 170))
                elif is_saturday:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=(248, 250, 252, 120))
            else:
                if is_official_holiday or is_sunday:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=(254, 242, 242, 170))
                elif is_saturday:
                    draw.rectangle([cell_x1 + 1, cell_y1 + 1, cell_x2 - 1, cell_y2 - 1], fill=(248, 250, 252, 120))

            # Numer dnia
            num_color = COLOR_RED if (is_sunday or is_official_holiday) else (COLOR_SATURDAY if is_saturday else COLOR_TEXT_MAIN)
            draw.text((cell_x1 + 18, cell_y1 + 10), str(day_num), fill=num_color, font=font_day_num)

            # Pozycja Y dla kolejnych wpisów w komórce
            content_y = cell_y1 + 120
            max_content_w = int(col_width - 32)

            # A. Oficjalne święto państwowe/kościelne
            if official_name:
                lines = wrap_text(official_name, font_holiday_official, max_content_w, draw)
                for l in lines[:2]:
                    draw.text((cell_x1 + 18, content_y), l, fill=COLOR_RED, font=font_holiday_official)
                    content_y += 50
                content_y += 8

            # B. Wydarzenia rodzinne (obsługa 1, 2 lub więcej wydarzeń w jednym dniu)
            if num_family_events > 0:
                # Jeśli są >= 2 wydarzenia, używamy nieco bardziej dopasowanej czcionki, aby oba zmieściły się estetycznie
                cur_font_family = font_family_compact if num_family_events >= 2 else font_family
                cur_font_tag = font_badge_tag_compact if num_family_events >= 2 else font_badge_tag
                line_step = 38 if num_family_events >= 2 else 44

                for ev_data in day_family_events:
                    ev_type = ev_data['typ']
                    raw_type = ev_data.get('raw_typ', '')
                    is_rocznica = (ev_type == 'rocznica')
                    is_highlighted = ev_data.get('wyroznienie', False) or is_rocznica
                    
                    badge_style = BADGE_COLORS.get(ev_type, BADGE_COLORS['inne'])
                    # Etykieta plakietki
                    tag_label = badge_style['label']
                    if ev_type not in BADGE_COLORS and raw_type:
                        tag_label = raw_type.upper()
                    
                    desc_text = ev_data['opis']
                    
                    badge_y1 = content_y
                    wrapped_desc = wrap_text(desc_text, cur_font_family, max_content_w - 32, draw)
                    badge_h = 32 + len(wrapped_desc) * line_step + 10
                    
                    # Sprawdzenie czy zmieści się w granicach komórki
                    if badge_y1 + badge_h <= cell_y2 - 10:
                        b_width = 3 if is_highlighted else 2
                        draw.rounded_rectangle(
                            [cell_x1 + 10, badge_y1, cell_x2 - 10, badge_y1 + badge_h],
                            radius=8, fill=badge_style['bg'], outline=badge_style['border'], width=b_width
                        )
                        
                        # Etykieta typu (★ ROCZNICA, ★ URODZINY itp.)
                        draw.text((cell_x1 + 20, badge_y1 + 6), f"★ {tag_label}", fill=badge_style['text'], font=cur_font_tag)
                        
                        # Treść opisu
                        cur_text_y = badge_y1 + 36 if num_family_events >= 2 else badge_y1 + 42
                        for l in wrapped_desc[:2]:
                            draw.text((cell_x1 + 20, cur_text_y), l, fill=badge_style['text'], font=cur_font_family)
                            cur_text_y += line_step
                        
                        content_y = badge_y1 + badge_h + 8

            # C. Święta nietypowe (gwarancja braku uciętych opisów: wypisywanie w 100% w całości)
            day_holidays = unconventional.get(date_key, [])
            line_step_unconv = 39
            rendered_count = 0
            
            for hol in day_holidays:
                wrapped_hol = wrap_text(f"• {hol}", font_unconventional, max_content_w, draw)
                needed_h = len(wrapped_hol) * line_step_unconv
                
                # Sprawdzamy czy CAŁE święto (wszystkie jego linijki) mieści się w komórce bez ucinania
                if content_y + needed_h <= cell_y2 - 6:
                    for hl in wrapped_hol:
                        draw.text((cell_x1 + 18, content_y), hl, fill=COLOR_TEXT_MUTED, font=font_unconventional)
                        content_y += line_step_unconv
                    content_y += 5
                    rendered_count += 1
                    if rendered_count >= 2:
                        break

    # Zapis pliku PNG o wysokiej rozdzielczości (pełna przezroczystość zachowana)
    print(f"Zapisywanie karty: {output_png_path} ({PAGE_WIDTH}x{PAGE_HEIGHT} px, przezroczyste tło)...")
    img.save(output_png_path, "PNG", dpi=(DPI, DPI), optimize=True)
    
    # Generowanie miniatury JPG na białym podłożu (dla wygodnego podglądu)
    preview_path = output_png_path.replace(".png", "_preview.jpg")
    white_bg = Image.new("RGB", img.size, (255, 255, 255))
    white_bg.paste(img, mask=img.split()[3])
    white_bg.thumbnail((900, 1300), Image.Resampling.LANCZOS)
    white_bg.save(preview_path, "JPEG", quality=88)
    print(f"Zapisano miniaturę podglądu: {preview_path}")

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
