import urllib.request
import re
import json
import time
from html import unescape

MONTHS = [
    (1, "styczen", 31),
    (2, "luty", 28),
    (3, "marzec", 31),
    (4, "kwiecien", 30),
    (5, "maj", 31),
    (6, "czerwiec", 30),
    (7, "lipiec", 31),
    (8, "sierpien", 31),
    (9, "wrzesien", 30),
    (10, "pazdziernik", 31),
    (11, "listopad", 30),
    (12, "grudzien", 31)
]

all_holidays = {}
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

print("Rozpoczynam pobieranie świąt nietypowych na 2027 rok z kalbi.pl...")

for m_num, m_slug, expected_days in MONTHS:
    url = f"https://www.kalbi.pl/kalendarz-swiat-nietypowych-{m_slug}-2027"
    print(f"Pobieranie: miesiąc {m_num:02d} ({m_slug})... ", end="", flush=True)
    try:
        req = urllib.request.Request(url, headers=headers)
        html = urllib.request.urlopen(req, timeout=15).read().decode('utf-8')
        
        day_positions = [(int(m.group(1)), m.start()) for m in re.finditer(r'<span class=[\"\']day[\"\']>(\d+)</span>', html)]
        
        month_data = {}
        for i in range(len(day_positions)):
            day_num, start_pos = day_positions[i]
            end_pos = day_positions[i+1][1] if i + 1 < len(day_positions) else html.find('<footer>', start_pos)
            if end_pos == -1:
                end_pos = start_pos + 15000
            day_chunk = html[start_pos:end_pos]
            holidays = [re.sub(r'\s+', ' ', unescape(h)).strip() for h in re.findall(r'<h3>\s*<a[^>]*>(.*?)</a>\s*</h3>', day_chunk, re.DOTALL)]
            
            date_key = f"2027-{m_num:02d}-{day_num:02d}"
            month_data[date_key] = holidays
            all_holidays[date_key] = holidays
            
        print(f"OK! Pobrano {len(month_data)} dni (oczekiwano {expected_days}).")
    except Exception as e:
        print(f"BŁĄD: {e}")
    time.sleep(0.5)

output_file = "swieta_nietypowe_2027.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_holidays, f, ensure_ascii=False, indent=2)

print(f"\nZakończono! Zapisano łącznie {len(all_holidays)} dni do pliku {output_file}.")
