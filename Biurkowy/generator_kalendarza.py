import calendar
import sys
from dataclasses import dataclass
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
    WEEKDAYS,
    load_family_events,
    load_typical_holidays,
    load_unconventional_holidays,
    text_width,
    wrap_text,
)


def mm(value):
    return round(value * DPI / MM_PER_INCH)


def font(points):
    return ImageFont.truetype(FONT_PATH, round(points * DPI / 72))


PAGE_WIDTH, PAGE_HEIGHT = mm(210), mm(100)
BINDING_MARGIN = mm(10)
GRID_LEFT, GRID_RIGHT = mm(3), PAGE_WIDTH - mm(3)
GRID_TOP, GRID_BOTTOM = mm(21), PAGE_HEIGHT - mm(3)
WEEKDAY_TOP = mm(17)
CELL_PADDING = mm(0.8)
ENTRY_GAP = mm(0.35)

TITLE_FONT = font(14)
YEAR_FONT = font(11)
DAY_FONT = font(10)
WEEKDAY_FONT = font(6.5)
BADGE_FONT = font(4.8)
NARROW_FONT_PATH = Path(FONT_PATH).with_name("Arial Narrow Bold.ttf")
ENTRY_FONT_PATH = str(NARROW_FONT_PATH) if NARROW_FONT_PATH.is_file() else FONT_PATH
ENTRY_FONTS = [ImageFont.truetype(ENTRY_FONT_PATH, size) for size in range(60, 34, -1)]


@dataclass
class TextBlock:
    lines: list[str]
    font: ImageFont.FreeTypeFont
    width: int
    height: int
    baseline: int
    line_step: int

    def draw(self, draw, x, y, color):
        for index, line in enumerate(self.lines):
            draw.text(
                (x, y + self.baseline + index * self.line_step),
                line, anchor="ls", font=self.font, fill=color,
            )


def text_block(text, typeface, width):
    lines = wrap_text(text, typeface, width)
    if not lines:
        return TextBlock([], typeface, 0, 0, 0, 0)
    line_step = round(typeface.size * 1.1)
    bounds = [typeface.getbbox(line, anchor="ls") for line in lines]
    top = min(box[1] + index * line_step for index, box in enumerate(bounds))
    bottom = max(box[3] + index * line_step for index, box in enumerate(bounds))
    return TextBlock(
        lines, typeface, max(text_width(line, typeface) for line in lines),
        bottom - top, -top, line_step,
    )


@dataclass
class Entry:
    block: TextBlock
    color: tuple
    tag: TextBlock | None = None
    border: tuple | None = None
    border_width: int = 0

    @property
    def width(self):
        if self.tag is None:
            return self.block.width
        return max(self.tag.width, self.block.width) + 2 * CELL_PADDING

    @property
    def height(self):
        if self.tag is None:
            return self.block.height
        return self.tag.height + self.block.height + 3 * ENTRY_GAP

    def draw(self, draw, x, y, width):
        if self.tag is not None:
            draw.rounded_rectangle(
                (x, y, x + width, y + self.height), radius=mm(0.45),
                outline=self.border, width=self.border_width,
            )
            x += CELL_PADDING
            y += ENTRY_GAP
            self.tag.draw(draw, x, y, self.color)
            y += self.tag.height + ENTRY_GAP
        self.block.draw(draw, x, y, self.color)


def priority_entries(official, typical, family, entry_font, width):
    entries = []
    if official:
        entries.append(Entry(text_block(official, entry_font, width), COLOR_RED))
    entries.extend(Entry(text_block(name, entry_font, width), COLOR_TEXT_MAIN) for name in typical)
    for event in family:
        kind = event["typ"]
        style = BADGE_COLORS.get(kind, BADGE_COLORS["inne"])
        label = style["label"]
        if kind not in BADGE_COLORS and event["raw_typ"]:
            label = event["raw_typ"].upper()
        badge_width = width - 2 * CELL_PADDING
        entries.append(Entry(
            text_block(event["opis"], entry_font, badge_width), style["text"],
            tag=text_block(f"♦ {label}", BADGE_FONT, badge_width), border=style["border"],
            border_width=mm(0.23 if event["wyroznienie"] or kind == "rocznica" else 0.15),
        ))
    return entries


def draw_day(draw, bounds, date, number, color, official, typical, family, unconventional):
    x1, y1, x2, y2 = bounds
    x = x1 + CELL_PADDING
    date_top = y1 + CELL_PADDING
    draw.text((x, date_top), str(number), anchor="lt", font=DAY_FONT, fill=color)

    y = date_top + mm(3.2)
    bottom = y2 - CELL_PADDING
    width = x2 - CELL_PADDING - x
    for entry_font in ENTRY_FONTS:
        entries = priority_entries(official, typical, family, entry_font, width)
        height = sum(entry.height + ENTRY_GAP for entry in entries) - ENTRY_GAP
        if y + height <= bottom and all(entry.width <= width for entry in entries):
            break
    else:
        raise ValueError(f"Opisy świąt i wydarzeń rodzinnych z {date} nie mieszczą się w kratce.")

    for entry in entries:
        entry.draw(draw, x, y, width)
        y += entry.height + ENTRY_GAP

    indent = text_width("• ", entry_font)
    count = 0
    for name in unconventional:
        block = text_block(name, entry_font, width - indent)
        if not block.lines or block.width > width - indent or y + block.height > bottom:
            continue
        draw.text((x, y + block.baseline), "•", anchor="ls", font=entry_font, fill=COLOR_TEXT_MAIN)
        block.draw(draw, x + indent, y, COLOR_TEXT_MAIN)
        y += block.height + ENTRY_GAP
        count += 1
        if count == 2:
            break


def draw_month(draw, year, month, unconventional, family_events, *, typical_holidays=None):
    typical_holidays = typical_holidays or {}
    draw.text((GRID_LEFT, BINDING_MARGIN), POLISH_MONTHS[month], anchor="lt", font=TITLE_FONT, fill=COLOR_TEXT_MAIN)
    draw.text((GRID_RIGHT, BINDING_MARGIN), str(year), anchor="rt", font=YEAR_FONT, fill=COLOR_ACCENT)

    weeks = calendar.Calendar(calendar.MONDAY).monthdayscalendar(year, month)
    columns = [GRID_LEFT + round((GRID_RIGHT - GRID_LEFT) * index / 7) for index in range(8)]
    rows = [GRID_TOP + round((GRID_BOTTOM - GRID_TOP) * index / len(weeks)) for index in range(len(weeks) + 1)]
    for edge in columns:
        draw.line((edge, WEEKDAY_TOP, edge, GRID_BOTTOM), fill=COLOR_BORDER, width=3)
    for edge in (WEEKDAY_TOP, *rows):
        draw.line((GRID_LEFT, edge, GRID_RIGHT, edge), fill=COLOR_BORDER, width=3)

    weekday_colors = [COLOR_TEXT_MAIN] * 5 + [COLOR_SATURDAY, COLOR_RED]
    for column, (name, color) in enumerate(zip(WEEKDAYS, weekday_colors)):
        center = (columns[column] + columns[column + 1]) / 2
        draw.text((center, (WEEKDAY_TOP + GRID_TOP) / 2), name, anchor="mm", font=WEEKDAY_FONT, fill=color)

    for row, week in enumerate(weeks):
        for column, number in enumerate(week):
            if number == 0:
                continue
            date = f"{year}-{month:02d}-{number:02d}"
            official = OFFICIAL_HOLIDAYS_2027.get(date)
            bounds = (columns[column], rows[row], columns[column + 1], rows[row + 1])
            draw_day(
                draw, bounds, date, number, COLOR_RED if official else weekday_colors[column],
                official, typical_holidays.get(date, []), family_events.get(date, []),
                unconventional.get(date, []),
            )


def generate_month(year, month, unconventional, family_events, *, typical_holidays=None):
    image = Image.new("RGBA", (PAGE_WIDTH, PAGE_HEIGHT), (0, 0, 0, 0))
    draw_month(ImageDraw.Draw(image), year, month, unconventional, family_events, typical_holidays=typical_holidays)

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
    typical = load_typical_holidays()
    family = load_family_events()
    for month in months:
        generate_month(2027, month, holidays, family, typical_holidays=typical)
