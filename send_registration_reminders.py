import sqlite3
from datetime import date, timedelta
import json
import requests

DB_PATH = "data/hospital_opd.db"

def get_sms_settings():
    with sqlite3.connect(DB_PATH) as con:
        cur = con.cursor()
        cur.execute("SELECT key, value FROM settings WHERE key LIKE 'sms_%'")
        result = dict(cur.fetchall())
        return result

def get_reminder_days():
    with sqlite3.connect(DB_PATH) as con:
        cur = con.cursor()
        cur.execute("SELECT value FROM settings WHERE key='reminder_days'")
        row = cur.fetchone()
        try:
            return int(row[0])
        except Exception:
            return 10

def get_patients_registered_days_ago(days_ago=10):
    target_date = (date.today() - timedelta(days=days_ago)).isoformat()
    with sqlite3.connect(DB_PATH) as con:
        cur = con.cursor()
        cur.execute("""
            SELECT first_name, last_name, phone, date_registered 
            FROM patients 
            WHERE date_registered = ?
        """, (target_date,))
        return cur.fetchall()

def send_sms_twilio(phone, name, settings, days):
    try:
        from twilio.rest import Client
        client = Client(settings['sms_key'], settings['sms_secret'])
        msg = f"Dear {name}, it has been {days} days since your registration."
        client.messages.create(
            body=msg,
            from_=settings['sms_sender'],
            to=phone
        )
        print(f"Twilio: SMS sent to {phone}")
    except Exception as e:
        print(f"Twilio: Failed to send SMS to {phone}: {e}")

def send_sms_fast2sms(phone, name, settings, days):
    try:
        msg = f"Dear {name}, it has been {days} days since your registration."
        url = "https://www.fast2sms.com/dev/bulkV2"
        payload = {
            "route": "v3",
            "sender_id": settings['sms_sender'],
            "message": msg,
            "language": "english",
            "flash": 0,
            "numbers": phone
        }
        headers = {
            'authorization': settings['sms_key'],
            'Content-Type': "application/json"
        }
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        print(f"Fast2SMS: SMS sent to {phone}, response: {response.text}")
    except Exception as e:
        print(f"Fast2SMS: Failed to send SMS to {phone}: {e}")

def send_sms_generic_http(phone, name, settings, days):
    try:
        extra = json.loads(settings.get('sms_extra', '{}'))
        url = extra.get('url')
        method = extra.get('method', 'POST').upper()
        headers = extra.get('headers', {})
        msg = f"Dear {name}, it has been {days} days since your registration."
        payload = extra.get('payload', {})
        for k, v in payload.items():
            if isinstance(v, str):
                payload[k] = v.replace("{phone}", phone).replace("{message}", msg)
        if method == "POST":
            resp = requests.post(url, json=payload, headers=headers)
        else:
            resp = requests.get(url, params=payload, headers=headers)
        print(f"Generic HTTP: SMS sent to {phone}, response: {resp.text}")
    except Exception as e:
        print(f"Generic HTTP: Failed to send SMS to {phone}: {e}")

def send_reminder_message(phone, name, settings, days):
    provider = settings.get('sms_provider', '').lower()
    if provider == "twilio":
        send_sms_twilio(phone, name, settings, days)
    elif provider == "fast2sms":
        send_sms_fast2sms(phone, name, settings, days)
    elif provider == "custom" and settings.get('sms_extra'):
        send_sms_generic_http(phone, name, settings, days)
    else:
        print(f"No supported SMS provider configured for {phone}.")

def main():
    settings = get_sms_settings()
    days = get_reminder_days()
    patients = get_patients_registered_days_ago(days)
    if not patients:
        print(f"No patients found who registered {days} days ago.")
        return
    for first_name, last_name, phone, reg_date in patients:
        name = f"{first_name} {last_name}".strip()
        send_reminder_message(phone, name, settings, days)

if __name__ == "__main__":
    main()