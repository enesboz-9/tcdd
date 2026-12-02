# TCDD izleyici

## Kurulum
    pip install httpx pyyaml
    export SMTP_USER="sen@gmail.com"
    export SMTP_PASS="gmail-uygulama-sifresi"   # Google Hesabı > Güvenlik > Uygulama şifreleri
    export MAIL_TO="sen@gmail.com"
    python watcher.py

## Eksik parça: fetch_trains()
1. Chrome'da ebilet.tcddtasimacilik.gov.tr aç, F12 > Network > Fetch/XHR.
2. Güzergah ve tarihi seç, "Sefer Ara"ya bas.
3. Seferleri döndüren isteği bul > sağ tık > Copy > Copy as cURL.
4. Hem bu cURL'ü hem de isteğin Response JSON'unu bana gönder (giriş token'ı/cookie varsa sil).
