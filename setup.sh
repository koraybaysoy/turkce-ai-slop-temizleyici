#!/usr/bin/env bash
set -euo pipefail

echo "[1/3] Sanal ortam (.venv) olusturuluyor..."
python3 -m venv .venv

echo "[2/3] Bagimliliklar ve paket kuruluyor..."
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip install --no-deps -e .

echo "[3/3] Test paketi calistiriliyor..."
./.venv/bin/pytest -v

echo ""
echo "Kurulum tamamlandi. Denemek icin:"
echo '  ./.venv/bin/python -m turkce_slop.cli analyze --context blog --text "Günümüzün hızla değişen dijital dünyasında benzersiz bir deneyim sunar."'
echo "  ./.venv/bin/python -m turkce_slop.cli studio --demo"
