# Send notication in case of config drift or errors via Telegram bot.

import re
import html
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
API = f"https://api.telegram.org/bot{TOKEN}"
LIMIT = 3000

# Hide the secrets in the config diff before sending it to Telegram.

MASKS = [
    # Cisco
    (r"(?i)(secret|password)\s+(\d\s+)?\S+", r"\1 \2***"),
    (r"(?i)(snmp-server community)\s+\S+", r"\1 ***"),
    (r"(?i)(key|key-string)\s+(\d\s+)?\S+", r"\1 \2***"),
    # FortiGate
    (r'(?i)(set (?:password|psksecret|passwd|secret|private-key))\s+.*', r"\1 ***"),
    (r'(?i)(set (?:name|community-name))\s+"?\S+"?(?=.*snmp)', r"\1 ***"),
    # F5
    (r"(?i)(encrypted-password|secret|passphrase|community)\s+\S+", r"\1 ***"),
]

def mask(text):
    for pat, rep in MASKS:
        text = re.sub(pat, rep, text)
    return text

# Send the config diff to Telegram. If it's too long, send it as a file.

def send_diff(host, diff):
    masked = mask(diff)

    if len(masked) <= LIMIT:
        text = f"<b>{html.escape(host)}</b> config changed\n<pre>{html.escape(masked)}</pre>"
        r = requests.post( 
            f"{API}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"},
            timeout=15,
            )
        r.raise_for_status()
    else:
        r = requests.post(
            f"{API}/sendDocument",
            data={"chat_id": CHAT_ID, "caption": f"{host} config changed"},
            files={"document": (f"{host}.diff", masked.encode())},
            timeout=30,
            )
        r.raise_for_status()

# Send an alert to Telegram in case of unreachable devices.
        
def send_alert(text):
    r = requests.post(
        f"{API}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"},
        timeout=15,
    )
    r.raise_for_status()
