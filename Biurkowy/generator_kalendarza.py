import calendar
import sys
from dataclasses import dataclass, field
from itertools import accumulate, combinations, pairwise
from math import ceil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from generator_kalendarza import (
    BADGE_COLORS,
    COLOR_ACCENT,
    COLOR_BORDER,
    COLOR_RED,
    COLOR_SATURDAY,
    COLOR_TEXT_MAIN,
    DPI,
    FONT_PATH,
    MM_PER_INCH,
    OFFICIAL_HOLIDAYS_2027,
    POLISH_MONTHS,
    SRGB_PROFILE,
    load_family_events,
    load_typical_holidays,
    load_unconventional_holidays,
    text_width,
    wrap_text,
    wrap_words,
)


def mm(value):
    return round(value * DPI / MM_PER_INCH)


def font(points):
    return ImageFont.truetype(FONT_PATH, round(points * DPI / 72))


PAGE_WIDTH, PAGE_HEIGHT = mm(210), mm(100)
PANEL_LEFT = mm(3)
PANEL_RIGHT = PAGE_WIDTH - mm(3)
GRID_TOP, GRID_BOTTOM = mm(9), PAGE_HEIGHT - mm(3)
COLUMN_COUNT = 4
COLUMN_GAP = mm(1.5)
COLUMN_WIDTH = (PANEL_RIGHT - PANEL_LEFT - (COLUMN_COUNT - 1) * COLUMN_GAP) // COLUMN_COUNT
DATE_WIDTH = mm(5)
DAY_MIN_HEIGHT = mm(4.4)
ENTRY_PADDING = mm(0.6)
MARKER_WIDTH = mm(1.3)
TEXT_WIDTH = COLUMN_WIDTH - DATE_WIDTH - MARKER_WIDTH - mm(0.55)

TITLE_FONT = font(16)
YEAR_FONT = font(13)
DAY_FONT = font(8.5)
WEEKDAY_FONT = font(5)
NARROW_FONT_PATH = Path(FONT_PATH).with_name("Arial Narrow Bold.ttf")
ENTRY_FONT_PATH = str(NARROW_FONT_PATH) if NARROW_FONT_PATH.is_file() else FONT_PATH
WEEKDAYS = ("PON", "WTO", "ŚRO", "CZW", "PIĄ", "SOB", "NIE")


@dataclass
class Entry:
    lines: list[str]
    color: tuple
    marker: str = ""


@dataclass
class Day:
    number: int
    weekday: int
    color: tuple
    entries: list[Entry] = field(default_factory=list)

    def height(self, line_height):
        lines = sum(len(entry.lines) for entry in self.entries)
        return max(DAY_MIN_HEIGHT, lines * line_height + ENTRY_PADDING)


def build_days(year, month, unconventional, family_events, entry_font, typical_holidays):
    first_weekday, days_in_month = calendar.monthrange(year, month)
    days = []
    for number in range(1, days_in_month + 1):
        date = f"{year}-{month:02d}-{number:02d}"
        weekday = (first_weekday + number - 1) % 7
        official = OFFICIAL_HOLIDAYS_2027.get(date)
        color = COLOR_TEXT_MAIN
        if official or weekday == 6:
            color = COLOR_RED
        elif weekday == 5:
            color = COLOR_SATURDAY
        day = Day(number, weekday, color)
        if official:
            day.entries.append(Entry(wrap_text(official, entry_font, TEXT_WIDTH), COLOR_RED))
        for name in typical_holidays.get(date, []):
            day.entries.append(Entry(wrap_text(name, entry_font, TEXT_WIDTH), COLOR_TEXT_MAIN))
        for event in family_events.get(date, []):
            style = BADGE_COLORS.get(event["typ"], BADGE_COLORS["inne"])
            label = event["opis"] or event["raw_typ"] or style["label"]
            day.entries.append(Entry(wrap_text(label, entry_font, TEXT_WIDTH), style["text"], "♦"))
        holiday_words = []
        for holiday in unconventional.get(date, []):
            words = holiday.split()
            if words:
                if holiday_words:
                    words[0] = f"• {words[0]}"
                holiday_words.extend(words)
        if holiday_words:
            lines = wrap_words(holiday_words, entry_font, TEXT_WIDTH)
            day.entries.append(Entry(lines, COLOR_TEXT_MAIN, "•"))
        days.append(day)
    return days


def layout_month(year, month, unconventional, family_events, *, typical_holidays=None):
    typical_holidays = typical_holidays or {}
    # Najpierw największy rozmiar, potem kolejne rozmiary co piksel druku.
    for size in range(75, 39, -1):
        entry_font = ImageFont.truetype(ENTRY_FONT_PATH, size)
        line_height = ceil(size * 1.18)
        days = build_days(year, month, unconventional, family_events, entry_font, typical_holidays)
        if any(
            text_width(line, entry_font) > TEXT_WIDTH
            for day in days for entry in day.entries for line in entry.lines
        ):
            continue
        totals = list(accumulate((day.height(line_height) for day in days), initial=0))
        best_score = None
        best_cuts = None
        for cuts in combinations(range(1, len(days)), COLUMN_COUNT - 1):
            boundaries = (0, *cuts, len(days))
            heights = [totals[end] - totals[start] for start, end in pairwise(boundaries)]
            score = (max(heights), sum(height ** 2 for height in heights))
            if score[0] <= GRID_BOTTOM - GRID_TOP and (best_score is None or score < best_score):
                best_score = score
                best_cuts = boundaries
        if best_cuts is not None:
            return [days[start:end] for start, end in pairwise(best_cuts)], entry_font, line_height
    raise ValueError(f"Opisy na miesiąc {month:02d}/{year} nie mieszczą się w czterech kolumnach.")


def draw_column(draw, x, days, entry_font, line_height):
    marker_font = ImageFont.truetype(ENTRY_FONT_PATH, min(50, entry_font.size))
    marker_offset = entry_font.getmetrics()[0] - marker_font.getmetrics()[0]
    y = GRID_TOP
    for day in days:
        end_y = y + day.height(line_height)
        center_x = x + DATE_WIDTH // 2
        draw.text((center_x, y + mm(0.35)), str(day.number), anchor="mt", font=DAY_FONT, fill=day.color)
        draw.text((center_x, y + mm(2.7)), WEEKDAYS[day.weekday], anchor="mt", font=WEEKDAY_FONT, fill=day.color)
        marker_x = x + DATE_WIDTH
        text_x = marker_x + MARKER_WIDTH
        text_y = y + ENTRY_PADDING // 2
        for entry in day.entries:
            if entry.marker:
                draw.text((marker_x, text_y + marker_offset), entry.marker, font=marker_font, fill=entry.color)
            for line in entry.lines:
                draw.text((text_x, text_y), line, font=entry_font, fill=entry.color)
                text_y += line_height
        draw.line((x, end_y - 1, x + COLUMN_WIDTH - 1, end_y - 1), fill=COLOR_BORDER, width=3)
        y = end_y


def generate_month(year, month, unconventional, family_events, *, typical_holidays=None):
    columns, entry_font, line_height = layout_month(
        year, month, unconventional, family_events, typical_holidays=typical_holidays
    )
    image = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.text((PANEL_LEFT, mm(2.5)), POLISH_MONTHS[month], anchor="lt", font=TITLE_FONT, fill=COLOR_TEXT_MAIN)
    draw.text((PANEL_RIGHT, mm(3)), str(year), anchor="rt", font=YEAR_FONT, fill=COLOR_ACCENT)
    draw.line((PANEL_LEFT, mm(7.8), PANEL_RIGHT, mm(7.8)), width=3, fill=COLOR_BORDER)
    for column, days in enumerate(columns):
        draw_column(draw, PANEL_LEFT + column * (COLUMN_WIDTH + COLUMN_GAP), days, entry_font, line_height)

    path = Path(__file__).resolve().parent / f"kalendarz_biurkowy_{year}_{month:02d}_210x100.png"
    image.save(path, "PNG", dpi=(DPI, DPI), icc_profile=SRGB_PROFILE, optimize=True)
    print(f"Zapisano {path.name} ({PAGE_WIDTH} × {PAGE_HEIGHT} px, {DPI} DPI, opisy {entry_font.size * 72 / DPI:.2f} pkt)")


if __name__ == "__main__":
    month_arg = sys.argv[1] if len(sys.argv) > 1 else "1"
    if month_arg.lower() == "all":
        months = range(1, 13)
    elif month_arg.isascii() and month_arg.isdecimal() and 1 <= int(month_arg) <= 12:
        months = [int(month_arg)]
    else:
        sys.exit("Podaj numer miesiąca od 1 do 12 lub all.")

    holidays = load_unconventional_holidays()
    typical = load_typical_holidays()
    family = load_family_events()
    for month in months:
        generate_month(2027, month, holidays, family, typical_holidays=typical)
