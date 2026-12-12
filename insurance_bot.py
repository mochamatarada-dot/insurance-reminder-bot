import os
import json
import base64
import time
from datetime import datetime, timezone, timedelta
import requests

# ตั้งค่าตัวแปรจาก GitHub Secrets (หรือค่าเริ่มต้น)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9098429824:AAHyDxc0Mdnit0tOSEdLItq0sq8qo5bNBTU")
CHAT_ID = os.environ.get("CHAT_ID", "8918051220")
GH_PAT = os.environ.get("GH_PAT", "")
REPO_NAME = os.environ.get("GITHUB_REPOSITORY", "mochamatarada-dot/insurance-reminder-bot")
FILE_PATH = "policies.json"

TZ_TH = timezone(timedelta(hours=7))


def get_thai_now():
    return datetime.now(TZ_TH)


def load_policies():
    """โหลดข้อมูลจาก GitHub API (หากไม่มี GH_PAT จะอ่านจากไฟล์ในเครื่อง)"""
    if GH_PAT:
        url = f"https://api.github.com/repos/{REPO_NAME}/contents/{FILE_PATH}?t={int(time.time())}"
        headers = {
            "Authorization": f"token {GH_PAT}",
            "Accept": "application/vnd.github.v3+json"
        }
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        data = res.json()
        content = base64.b64decode(data["content"]).decode("utf-8")
        return json.loads(content), data["sha"]
    else:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f), None


def save_policies(policies, sha):
    """บันทึกข้อมูล policies.json กลับขึ้น GitHub"""
    updated_json = json.dumps(policies, ensure_ascii=False, indent=2)
    if GH_PAT and sha:
        url = f"https://api.github.com/repos/{REPO_NAME}/contents/{FILE_PATH}"
        headers = {
            "Authorization": f"token {GH_PAT}",
            "Accept": "application/vnd.github.v3+json"
        }
        payload = {
            "message": "Update payment status via Telegram Bot",
            "content": base64.b64encode(updated_json.encode("utf-8")).decode("utf-8"),
            "sha": sha
        }
        res = requests.put(url, headers=headers, json=payload, timeout=15)
        res.raise_for_status()
    else:
        with open(FILE_PATH, "w", encoding="utf-8") as f:
            f.write(updated_json)


def process_telegram_callbacks(policies, sha):
    """ตรวจสอบการกดปุ่ม '✅ จ่ายแล้ว' จากแชต Telegram"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    try:
        res = requests.get(url, timeout=15)
        if res.status_code != 200:
            return policies, sha, False
        data = res.json()
    except Exception as e:
        print(f"Warning: getUpdates error: {e}")
        return policies, sha, False

    updates = data.get("result", [])
    if not updates:
        return policies, sha, False

    changed = False
    max_update_id = 0
    today_str = get_thai_now().strftime("%Y-%m-%d")

    for upd in updates:
        max_update_id = max(max_update_id, upd["update_id"])
        cb = upd.get("callback_query")
        if not cb:
            continue

        cb_data = cb.get("data", "")
        cb_id = cb.get("id")
        msg = cb.get("message", {})
        msg_chat_id = msg.get("chat", {}).get("id")
        msg_id = msg.get("message_id")

        if cb_data.startswith("paid_"):
            policy_id = cb_data.replace("paid_", "", 1)
            target_policy = None

            for p in policies:
                if p["id"] == policy_id:
                    target_policy = p
                    if p.get("status") != "paid":
                        p["status"] = "paid"
                        p["paid_date"] = today_str
                        changed = True
                    break

            # ตอบกลับปุ่มกดใน Telegram
            try:
                requests.post(
                    f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery",
                    json={"callback_query_id": cb_id, "text": f"✅ บันทึกการชำระเงิน {policy_id} เรียบร้อย!"},
                    timeout=10
                )
                if target_policy and msg_chat_id and msg_id:
                    amt_str = f"{target_policy['amount']:,.2f}"
                    new_text = (
                        f"✅ <b>ชำระเงินเรียบร้อยแล้ว</b>\n"
                        f"👤 ผู้เอาประกัน: <b>{target_policy['owner']}</b>\n"
                        f"🏢 บริษัท: <b>{target_policy['company']}</b> ({target_policy['id']})\n"
                        f"💰 ยอดเบี้ย: <b>{amt_str} บาท</b>\n"
                        f"📅 บันทึกวันที่: {today_str}"
                    )
                    requests.post(
                        f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageText",
                        json={
                            "chat_id": msg_chat_id,
                            "message_id": msg_id,
                            "text": new_text,
                            "parse_mode": "HTML"
                        },
                        timeout=10
                    )
            except Exception as e:
                print(f"Warning: callback reply error: {e}")

    # เคลียร์คิว getUpdates เพื่อไม่ให้อ่านซ้ำรอบหน้า
    if max_update_id > 0:
        try:
            requests.get(url, params={"offset": max_update_id + 1}, timeout=10)
        except Exception:
            pass

    if changed:
        save_policies(policies, sha)
        policies, sha = load_policies()

    return policies, sha, changed


def should_notify(days_left, current_hour):
    """
    เงื่อนไขการแจ้งเตือน (รวมระยะผ่อนผัน 30 วัน):
    - ล่วงหน้า 7 วัน (days_left == 7): เตือนรอบเช้า
    - วันครบกำหนด (days_left == 0): เตือน 3 เวลา (เช้า / เที่ยง / เย็น)
    - ช่วงผ่อนผัน (เลยกำหนด 1 ถึง 30 วัน -> days_left ตั้งแต่ -1 ถึง -30):
      * ทุก 7 วัน (-7, -14, -21): เตือนรอบเช้า
      * ช่วงโค้งสุดท้าย (-28, -29, -30): เตือน 3 เวลา (เช้า / เที่ยง / เย็น)
    """
    is_morning = current_hour < 11  # รอบเช้า (เช่น 08:30 น.)

    if days_left == 7:
        return is_morning
    if days_left == 0:
        return True
    if days_left in (-7, -14, -21):
        return is_morning
    if days_left in (-28, -29, -30):
        return True
    return False


def send_telegram_reminder(policy, due_date, days_left):
    amt_str = f"{policy['amount']:,.2f}"
    due_str = due_date.strftime("%d/%m/%Y")

    if days_left > 0:
        header = f"🔔 <b>แจ้งเตือนล่วงหน้า {days_left} วัน</b>"
        status_line = f"⏳ ครบกำหนดชำระในอีก <b>{days_left} วัน</b>"
    elif days_left == 0:
        header = "🚨 <b>ครบกำหนดชำระเบี้ยประกันวันนี้!</b>"
        status_line = "📌 กรุณาชำระภายในวันนี้"
    else:
        overdue = abs(days_left)
        remain_grace = 30 - overdue
        if overdue >= 28:
            header = f"🆘 <b>ด่วนมาก! ใกล้หมดระยะผ่อนผัน (เลยกำหนด {overdue} วัน)</b>"
        else:
            header = f"⚠️ <b>แจ้งเตือนระยะผ่อนผัน (เลยกำหนด {overdue} วัน)</b>"
        status_line = f"⏳ เหลือระยะเวลาผ่อนผันอีก <b>{remain_grace} วัน</b> (ครบ 30 วัน)"

    text = (
        f"{header}\n\n"
        f"👤 ผู้เอาประกัน: <b>{policy['owner']}</b>\n"
        f"🏢 บริษัท: <b>{policy['company']}</b> ({policy['id']})\n"
        f"💰 ยอดเบี้ยประกัน: <b>{amt_str} บาท</b>\n"
        f"📅 วันครบกำหนด: <b>{due_str}</b>\n"
        f"📝 หมายเหตุ: {policy.get('note', '-')}\n"
        f"{status_line}"
    )

    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "✅ จ่ายแล้ว", "callback_data": f"paid_{policy['id']}"}]
            ]
        }
    }

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for attempt in range(3):
        try:
            res = requests.post(url, json=payload, timeout=15)
            if res.status_code == 200:
                print(f"Sent reminder for {policy['id']} (days_left={days_left})")
                return True
            else:
                print(f"Telegram API error ({res.status_code}): {res.text}")
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for {policy['id']}: {e}")
            time.sleep(2)
    return False


def main():
    now = get_thai_now()
    today = now.date()
    current_hour = now.hour
    print(f"Running insurance_bot at {now.strftime('%Y-%m-%d %H:%M:%S')} (TH)")

    policies, sha = load_policies()

    # 1. เช็กปุ่มกด 'จ่ายแล้ว' ที่ค้างอยู่ในแชตก่อน
    policies, sha, _ = process_telegram_callbacks(policies, sha)

    # 2. ตรวจสอบรายการที่ยังไม่จ่ายและเข้าเงื่อนไขแจ้งเตือน
    notified_count = 0
    for p in policies:
        if p.get("status") == "paid":
            continue

        try:
            mm, dd = map(int, p["due_mm_dd"].split("-"))
            due_date = datetime(today.year, mm, dd).date()
        except Exception as e:
            print(f"Invalid date format in {p.get('id')}: {e}")
            continue

        # กรณีข้ามปี (เช่น ปัจจุบันเดือน ม.ค. แต่กรมธรรม์เป็นเดือน ธ.ค. ของปีที่แล้ว)
        if today.month == 1 and mm == 12:
            due_date = datetime(today.year - 1, mm, dd).date()

        days_left = (due_date - today).days

        if should_notify(days_left, current_hour):
            if send_telegram_reminder(p, due_date, days_left):
                notified_count += 1
                time.sleep(1)

    print(f"Done. Total reminders sent: {notified_count}")


if __name__ == "__main__":
    main()
