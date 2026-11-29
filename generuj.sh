#!/bin/bash
# Skrypt do generowania kart kalendarza na rok 2027
# Użycie:
#   ./generuj.sh 1       -> generuje Styczeń
#   ./generuj.sh 2       -> generuje Luty
#   ./generuj.sh all     -> generuje cały rok (1-12)

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

MONTH="${1:-1}"

if [ "$MONTH" = "all" ]; then
    echo "Generowanie wszystkich 12 miesięcy na rok 2027..."
    for m in $(seq 1 12); do
        "$DIR/.venv/bin/python3" "$DIR/generator_kalendarza.py" "$m"
    done
    echo "Zakończono generowanie wszystkich 12 kart!"
else
    "$DIR/.venv/bin/python3" "$DIR/generator_kalendarza.py" "$MONTH"
fi
