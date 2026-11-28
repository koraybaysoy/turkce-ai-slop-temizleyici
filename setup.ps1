# Tek adimda Windows kurulumu (PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "[1/3] Sanal ortam (.venv) olusturuluyor..."
python -m venv .venv

Write-Host "[2/3] Bagimliliklar ve paket kuruluyor..."
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .

Write-Host "[3/3] Test paketi calistiriliyor..."
.\.venv\Scripts\pytest.exe -v

Write-Host "`nKurulum tamamlandi. Denemek icin:"
Write-Host "  .\.venv\Scripts\python.exe -m turkce_slop.cli analyze --context blog --text `"Gunumuzun hizla degisen dijital dunyasinda benzersiz bir deneyim sunar.`""
Write-Host "  .\.venv\Scripts\python.exe -m turkce_slop.cli studio --demo"
