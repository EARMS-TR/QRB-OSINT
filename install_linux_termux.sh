#!/usr/bin/env bash
set -e
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 bulunamadi. Once dagitiminizin paket yoneticisiyle Python 3 kurun."
  exit 1
fi
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo "Kurulum tamamlandi. Baslatmak icin: source .venv/bin/activate && python qrb_osint.py"
