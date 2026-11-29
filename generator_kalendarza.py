import os
import json
import csv
import calendar
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

DPI = 600
MM_PER_INCH = 25.4
PAGE_WIDTH_MM = 297
PAGE_HEIGHT_MM = 420
PAGE_WIDTH = round(PAGE_WIDTH_MM * DPI / MM_PER_INCH)
PAGE_HEIGHT = round(PAGE_HEIGHT_MM * DPI / MM_PER_INCH)
POINTS_PER_PIXEL = 72 / DPI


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
        'text': (55, 48, 163, 255),
        'label': 'IMIENINY'
    },
    'inne': {
        'border': (34, 197, 94, 255),
        'text': (22, 101, 52, 255),
        'label': 'WAŻNE'
    }
}

# Czcionki macOS
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
PDF_FONT = "CalendarArialBold"
pdfmetrics.registerFont(TTFont(PDF_FONT, FONT_PATH))
font_title = ImageFont.truetype(FONT_PATH, px(160))
font_year = ImageFont.truetype(FONT_PATH, px(140))
font_weekday = ImageFont.truetype(FONT_PATH, px(50))
font_day_num = ImageFont.truetype(FONT_PATH, px(96))
font_holiday = ImageFont.truetype(FONT_PATH, px(44))
font_family = ImageFont.truetype(FONT_PATH, px(38))
font_badge_tag = ImageFont.truetype(FONT_PATH, px(25))

# Bardziej kompaktowe czcionki gdy w jednym dniu są >= 2 wydarzenia
font_family_compact = ImageFont.truetype(FONT_PATH, px(33))
font_badge_tag_compact = ImageFont.truetype(FONT_PATH, px(22))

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

def text_width(text, font):
    left, _, right, _ = font.getbbox(text)
    pdf_width = pdfmetrics.stringWidth(text, PDF_FONT, font.size)
    return max(right, pdf_width) - min(0, left)


def wrap_text(text, font, max_width):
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
        if text_width(test_line, font) <= max_width:
            current_line.append(word)
        else:
            if current_line:
                clean_w = current_line[-1].strip('()[]{}.,:;!?„”"\'')
                while (len(current_line) > 1 and current_line[-1] != '•' and 
                       ((len(clean_w) == 1 and clean_w.isalpha()) or 
                        clean_w.lower() in ORPHANS or 
                        clean_w in ROMAN_NUMERALS) and
                       text_width(f"{current_line[-1]} {word}", font) <= max_width):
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


class PdfDrawing:
    """Rysuje tekst i obramowania PDF we współrzędnych układu PNG."""

    def __init__(self, path):
        page_height_pt = PAGE_HEIGHT_MM * 72 / MM_PER_INCH
        self.canvas = Canvas(
            path,
            pagesize=(PAGE_WIDTH_MM * 72 / MM_PER_INCH, page_height_pt),
            initialFontName=PDF_FONT,
            pageCompression=1,
        )
        self.canvas.scale(POINTS_PER_PIXEL, POINTS_PER_PIXEL)
        self.page_height = page_height_pt / POINTS_PER_PIXEL

    def text(self, xy, text, *, fill, font):
        x, y = xy
        ascent, _ = font.getmetrics()
        self.canvas.setFillColorRGB(*(channel / 255 for channel in fill[:3]))
        self.canvas.setFont(PDF_FONT, font.size)
        self.canvas.drawString(x, self.page_height - y - ascent, text)

    def line(self, xy, *, fill, width):
        x1, y1, x2, y2 = xy
        self.canvas.setStrokeColorRGB(*(channel / 255 for channel in fill[:3]))
        self.canvas.setLineWidth(width)
        self.canvas.line(x1, self.page_height - y1, x2, self.page_height - y2)

    def rectangle(self, xy, *, outline, width):
        self.rounded_rectangle(xy, radius=0, outline=outline, width=width)

    def rounded_rectangle(self, xy, *, radius, outline, width):
        x1, y1, x2, y2 = xy
        inset = (width - 1) / 2
        self.canvas.setStrokeColorRGB(*(channel / 255 for channel in outline[:3]))
        self.canvas.setLineWidth(width)
        self.canvas.roundRect(
            x1 + inset, self.page_height - y2 + inset,
            x2 - x1 - 2 * inset, y2 - y1 - 2 * inset,
            max(0, radius - inset), stroke=1, fill=0,
        )


def draw_month(draw, year, month, unconventional, family_events):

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
    holiday_bullet = "•"
    holiday_indent = round(text_width(f"{holiday_bullet} ", font_holiday))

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
            num_family_events = len(day_family_events)

            # Numer dnia
            num_color = COLOR_RED if (is_sunday or is_official_holiday) else (COLOR_SATURDAY if is_saturday else COLOR_TEXT_MAIN)
            draw.text((cell_x1 + px(18), cell_y1 + px(10)), str(day_num), fill=num_color, font=font_day_num)

            # Pozycja Y dla kolejnych wpisów w komórce
            content_y = cell_y1 + px(109)
            max_content_w = int(col_width - px(32))

            # A. Oficjalne święto państwowe/kościelne
            if official_name:
                lines = wrap_text(official_name, font_holiday, max_content_w)
                for line in lines:
                    draw.text((cell_x1 + px(18), content_y), line, fill=COLOR_RED, font=font_holiday)
                    content_y += holiday_line_step
                content_y += px(8)

            # B. Wydarzenia rodzinne (obsługa 1, 2 lub więcej wydarzeń w jednym dniu)
            if num_family_events > 0:
                # Jeśli są >= 2 wydarzenia, używamy nieco bardziej dopasowanej czcionki, aby oba zmieściły się estetycznie
                cur_font_family = font_family_compact if num_family_events >= 2 else font_family
                cur_font_tag = font_badge_tag_compact if num_family_events >= 2 else font_badge_tag
                line_step = px(38 if num_family_events >= 2 else 41)
                desc_offset = px(30 if num_family_events >= 2 else 33)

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
                    wrapped_desc = wrap_text(desc_text, cur_font_family, max_content_w - px(32))
                    text_bottom = max(
                        (desc_offset + i * line_step + cur_font_family.getbbox(line)[3]
                         for i, line in enumerate(wrapped_desc)),
                        default=desc_offset,
                    )
                    badge_h = text_bottom + px(4)
                    
                    # Sprawdzenie czy zmieści się w granicach komórki
                    if badge_y1 + badge_h <= cell_y2 - px(10):
                        b_width = px(3 if is_highlighted else 2)
                        draw.rounded_rectangle(
                            [cell_x1 + px(10), badge_y1, cell_x2 - px(10), badge_y1 + badge_h],
                            radius=px(8), outline=badge_style['border'], width=b_width
                        )
                        
                        draw.text((cell_x1 + px(20), badge_y1 + px(6)), f"♦ {tag_label}", fill=badge_style['text'], font=cur_font_tag)
                        
                        # Treść opisu
                        cur_text_y = badge_y1 + desc_offset
                        for l in wrapped_desc:
                            draw.text((cell_x1 + px(20), cur_text_y), l, fill=badge_style['text'], font=cur_font_family)
                            cur_text_y += line_step
                        
                        content_y = badge_y1 + badge_h + px(6)

            # C. Do dwóch świąt nietypowych, o ile mieszczą się ich pełne opisy.
            rendered_count = 0
            bullet_x = cell_x1 + px(18)
            holiday_text_x = bullet_x + holiday_indent
            holiday_text_width = max_content_w - holiday_indent

            for holiday in unconventional.get(date_key, []):
                lines = wrap_text(holiday, font_holiday, holiday_text_width)
                if not lines:
                    continue
                needed_h = len(lines) * holiday_line_step
                if content_y + needed_h > cell_y2 - px(6):
                    continue
                if any(text_width(line, font_holiday) > holiday_text_width for line in lines):
                    continue
                draw.text((bullet_x, content_y), holiday_bullet, fill=COLOR_TEXT_MAIN, font=font_holiday)
                for line in lines:
                    draw.text((holiday_text_x, content_y), line, fill=COLOR_TEXT_MAIN, font=font_holiday)
                    content_y += holiday_line_step
                content_y += px(5)
                rendered_count += 1
                if rendered_count == 2:
                    break


def generate_month(year, month, output_png_path):
    unconventional = load_unconventional_holidays()
    family_events = load_family_events(year)
    stem, _ = os.path.splitext(output_png_path)

    img = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw_month(ImageDraw.Draw(img), year, month, unconventional, family_events)
    print(f"Zapisywanie karty: {output_png_path} ({PAGE_WIDTH}x{PAGE_HEIGHT} px, przezroczyste tło)...")
    img.save(output_png_path, "PNG", dpi=(DPI, DPI), optimize=True)
    
    preview_path = f"{stem}_preview.png"
    img.thumbnail((1800, 2600), Image.Resampling.LANCZOS)
    img.save(preview_path, "PNG", dpi=(DPI, DPI))
    print(f"Zapisano miniaturę podglądu: {preview_path}")

    pdf_dir = os.path.join(os.path.dirname(stem), "output", "pdf")
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = os.path.join(pdf_dir, f"{os.path.basename(stem)}.pdf")
    pdf = PdfDrawing(pdf_path)
    pdf.canvas.setTitle(f"{POLISH_MONTHS[month]} {year}")
    draw_month(pdf, year, month, unconventional, family_events)
    pdf.canvas.save()
    print(f"Zapisano wektorową kartę PDF: {pdf_path}")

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
