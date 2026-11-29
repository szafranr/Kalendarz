import calendar
import sys
from dataclasses import dataclass, field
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
    load_unconventional_holidays,
    text_width,
    wrap_text,
)


def mm(value):
    return round(value * DPI / MM_PER_INCH)


def font(points):
    return ImageFont.truetype(FONT_PATH, round(points * DPI / 72))


PAGE_WIDTH, PAGE_HEIGHT = mm(210), mm(100)
PANEL_LEFT = PAGE_WIDTH // 2 + mm(2.5)
PANEL_RIGHT = PAGE_WIDTH - mm(3)
GRID_TOP, GRID_BOTTOM = mm(11.5), PAGE_HEIGHT - mm(3)
COLUMN_GAP = mm(1.5)
COLUMN_WIDTH = (PANEL_RIGHT - PANEL_LEFT - 2 * COLUMN_GAP) // 3
DATE_WIDTH = mm(6)
DAY_MIN_HEIGHT = mm(5.4)
LINE_HEIGHT = mm(3.8)
ENTRY_PADDING = mm(1.2)
MARKER_WIDTH = mm(1.65)
TEXT_WIDTH = COLUMN_WIDTH - DATE_WIDTH - MARKER_WIDTH - mm(0.7)

TITLE_FONT = font(20)
YEAR_FONT = font(15)
DAY_FONT = font(10.5)
WEEKDAY_FONT = font(6)
ENTRY_FONT = font(9)
MARKER_FONT = font(7)
MARKER_OFFSET = ENTRY_FONT.getmetrics()[0] - MARKER_FONT.getmetrics()[0]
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
    unusual: list[Entry] = field(default_factory=list)

    def height(self, extra_lines=0):
        lines = sum(len(entry.lines) for entry in self.entries) + extra_lines
        return max(DAY_MIN_HEIGHT, lines * LINE_HEIGHT + ENTRY_PADDING)


def build_days(year, month, unconventional, family_events):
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
            day.entries.append(Entry(wrap_text(official, ENTRY_FONT, TEXT_WIDTH), COLOR_RED))
        for event in family_events.get(date, []):
            style = BADGE_COLORS.get(event["typ"], BADGE_COLORS["inne"])
            label = event["opis"] or event["raw_typ"] or style["label"]
            day.entries.append(Entry(wrap_text(label, ENTRY_FONT, TEXT_WIDTH), style["text"], "♦"))
        for holiday in unconventional.get(date, []):
            lines = wrap_text(holiday, ENTRY_FONT, TEXT_WIDTH)
            if lines and all(text_width(line, ENTRY_FONT) <= TEXT_WIDTH for line in lines):
                day.unusual.append(Entry(lines, COLOR_TEXT_MAIN, "•"))
        days.append(day)
    return days


def fill_column(days):
    available = GRID_BOTTOM - GRID_TOP - sum(day.height() for day in days)
    if available < 0:
        raise ValueError("Za mało miejsca w kolumnie na święta oficjalne i wydarzenia rodzinne.")

    # Najpierw po jednym święcie na dzień. Krótszy wpis pozwala opisać więcej dni.
    for _ in range(2):
        candidates = []
        for day in days:
            if day.unusual:
                entry = min(day.unusual, key=lambda item: len(item.lines))
                extra = day.height(len(entry.lines)) - day.height()
                candidates.append((extra, day, entry))
        for extra, day, entry in sorted(candidates, key=lambda item: item[0]):
            if extra <= available:
                day.entries.append(entry)
                day.unusual.remove(entry)
                available -= extra


def draw_column(draw, x, days):
    fill_column(days)
    y = GRID_TOP
    for day in days:
        end_y = y + day.height()
        center_x = x + DATE_WIDTH // 2
        draw.text((center_x, y + mm(0.4)), str(day.number), anchor="mt", font=DAY_FONT, fill=day.color)
        draw.text((center_x, y + mm(3.2)), WEEKDAYS[day.weekday], anchor="mt", font=WEEKDAY_FONT, fill=day.color)
        marker_x = x + DATE_WIDTH
        text_x = marker_x + MARKER_WIDTH
        text_y = y + ENTRY_PADDING // 2
        for entry in day.entries:
            if entry.marker:
                draw.text((marker_x, text_y + MARKER_OFFSET), entry.marker, font=MARKER_FONT, fill=entry.color)
            for line in entry.lines:
                draw.text((text_x, text_y), line, font=ENTRY_FONT, fill=entry.color)
                text_y += LINE_HEIGHT
        draw.line((x, end_y - 1, x + COLUMN_WIDTH - 1, end_y - 1), fill=COLOR_BORDER, width=3)
        y = end_y


def generate_month(year, month, unconventional, family_events):
    image = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.text((PANEL_LEFT, mm(3)), POLISH_MONTHS[month], anchor="lt", font=TITLE_FONT, fill=COLOR_TEXT_MAIN)
    draw.text((PANEL_RIGHT, mm(4)), str(year), anchor="rt", font=YEAR_FONT, fill=COLOR_ACCENT)
    draw.line((PANEL_LEFT, mm(10.2), PANEL_RIGHT, mm(10.2)), width=3, fill=COLOR_BORDER)
    days = build_days(year, month, unconventional, family_events)
    first_cut, second_cut = (len(days) + 2) // 3, (2 * len(days) + 1) // 3
    for column, column_days in enumerate((days[:first_cut], days[first_cut:second_cut], days[second_cut:])):
        draw_column(draw, PANEL_LEFT + column * (COLUMN_WIDTH + COLUMN_GAP), column_days)

    path = Path(__file__).resolve().parent / f"kalendarz_biurkowy_{year}_{month:02d}_210x100.png"
    image.save(path, "PNG", dpi=(DPI, DPI), icc_profile=SRGB_PROFILE, optimize=True)
    print(f"Zapisano {path.name} ({PAGE_WIDTH} × {PAGE_HEIGHT} px, {DPI} DPI)")


if __name__ == "__main__":
    month_arg = sys.argv[1] if len(sys.argv) > 1 else "1"
    if month_arg.lower() == "all":
        months = range(1, 13)
    elif month_arg.isascii() and month_arg.isdecimal() and 1 <= int(month_arg) <= 12:
        months = [int(month_arg)]
    else:
        sys.exit("Podaj numer miesiąca od 1 do 12 lub all.")

    holidays = load_unconventional_holidays()
    family = load_family_events()
    for month in months:
        generate_month(2027, month, holidays, family)
