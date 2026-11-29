#!/bin/bash
# Skrypt do generowania kart kalendarza na rok 2027
# Użycie:
#   ./generuj.sh 1       -> generuje Styczeń
#   ./generuj.sh 2       -> generuje Luty
#   ./generuj.sh all     -> generuje cały rok (1-12)
#   ./generuj.sh biurkowy all -> generuje cały rok w formacie biurkowym

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR" || exit 1

PYTHON_BIN="${KALENDARZ_PYTHON:-$DIR/.venv/bin/python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    printf 'Nie znaleziono Pythona: %s\nUtwórz środowisko zgodnie z README.md.\n' "$PYTHON_BIN" >&2
    exit 1
fi

"$PYTHON_BIN" -c '
import sys

if sys.version_info < (3, 10):
    sys.exit(
        f"Generator wymaga Pythona 3.10 lub nowszego, a uruchomiono {sys.version.split()[0]}.\n"
        "Odtwórz .venv w Pythonie 3.12 zgodnie z README.md lub wskaż inne środowisko w KALENDARZ_PYTHON."
    )
' || exit 1

if [ "${1:-}" = "biurkowy" ]; then
    shift
    exec "$PYTHON_BIN" -B -m Biurkowy.generator_kalendarza "${1:-1}"
fi

exec "$PYTHON_BIN" "$DIR/generator_kalendarza.py" "${1:-1}"
