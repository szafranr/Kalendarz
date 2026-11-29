#!/bin/bash

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1
exec "$DIR/generuj.sh" biurkowy "${1:-1}"
