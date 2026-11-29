#!/bin/bash
# Skrypt do generowania kart kalendarza na rok 2027
# Użycie:
#   ./generuj.sh 1       -> generuje Styczeń
#   ./generuj.sh 2       -> generuje Luty
#   ./generuj.sh all     -> generuje cały rok (1-12)

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR" || exit 1

exec "${KALENDARZ_PYTHON:-$DIR/.venv/bin/python3}" "$DIR/generator_kalendarza.py" "${1:-1}"
