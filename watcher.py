"""TCDD boş koltuk izleyici: yer açılınca e-posta atar.

Çalıştırma:  python watcher.py
Gerekli env: SMTP_USER, SMTP_PASS (Gmail için "uygulama şifresi"), MAIL_TO
"""
import json
import os
import random
import smtplib
import ssl
import time
from email.message import EmailMessage
from pathlib import Path

import httpx
import yaml

BASE = Path(__file__).parent
STATE_FILE = BASE / "state.json"
BUY_URL = "https://ebilet.tcddtasimacilik.gov.tr/"


# --------------------------------------------------------------------------
# 1) TCDD'ye bağlanan TEK yer. DevTools'tan alınan gerçek istekle doldurulacak.
# --------------------------------------------------------------------------
def fetch_trains(client: httpx.Client, trip: dict) -> list[dict]:
    """Bir gün/güzergah için seferleri döndürür.

    Dönüş biçimi (her sefer için):
        {"id": "YHT-81001", "depart": "07:30", "seats": 3, "label": "Ankara 07:30 YHT"}
    """
    raise NotImplementedError(
        "TCDD istek/yanıt biçimi henüz eklenmedi (README'deki 'DevTools' adımına bak)."
    )


# --------------------------------------------------------------------------
# 2) Mantık (API'den bağımsız)
# --------------------------------------------------------------------------
def in_window(depart: str, start: str, end: str) -> bool:
    return start <= depart <= end  # "HH:MM" string karşılaştırması yeterli


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2))


def send_mail(subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = os.environ["MAIL_TO"]
    msg.set_content(body)
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    with smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context()) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)


def check_trip(client: httpx.Client, trip: dict, state: dict) -> None:
    trains = fetch_trains(client, trip)
    for t in trains:
        if not in_window(t["depart"], trip["time_from"], trip["time_to"]):
            continue
        key = f'{trip["from"]}>{trip["to"]}|{trip["date"]}|{t["id"]}'
        available = t["seats"] >= trip.get("min_seats", 1)
        was_available = state.get(key, False)
        if available and not was_available:  # sadece boştan doluya geçişte mail
            send_mail(
                f'TCDD: yer açıldı! {trip["from"]}→{trip["to"]} {trip["date"]} {t["depart"]}',
                f'{t["label"]}\nBoş koltuk: {t["seats"]}\n\nHemen al: {BUY_URL}\n',
            )
            print(f"[MAIL] {key} seats={t['seats']}")
        state[key] = available


def main() -> None:
    cfg = yaml.safe_load((BASE / "config.yaml").read_text())
    poll = cfg.get("poll_seconds", 30)
    state = load_state()
    backoff = 0
    with httpx.Client(timeout=15, headers={"User-Agent": "Mozilla/5.0"}) as client:
        while True:
            try:
                for trip in cfg["trips"]:
                    check_trip(client, trip, state)
                save_state(state)
                backoff = 0
            except httpx.HTTPStatusError as e:
                if e.response.status_code in (403, 429):  # engellenme belirtisi: yavaşla
                    backoff = min(max(backoff * 2, 120), 1800)
                    print(f"[WARN] {e.response.status_code}, {backoff}s bekleniyor")
                else:
                    print(f"[ERR] {e}")
            except NotImplementedError:
                raise
            except Exception as e:  # ağ hatası vb. döngüyü öldürmesin
                print(f"[ERR] {e}")
            time.sleep(poll + backoff + random.uniform(0, 5))


if __name__ == "__main__":
    main()
