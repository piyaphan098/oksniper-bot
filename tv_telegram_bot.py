"""
=============================================================
  TradingView → Telegram Alert Bot
  Bot  : OK_KUB_BOT (@Oksniper_bot)
  Owner: Piyaphan Sukpong
=============================================================
  รันครั้งแรก:
    pip install flask requests
    python tv_telegram_bot.py

  ทดสอบ:
    http://localhost:5000/test
=============================================================
"""

from flask import Flask, request, jsonify
import requests
import json
from datetime import datetime, timezone

app = Flask(__name__)

# ═══════════════════════════════════════════
#  CONFIG (ยืนยันแล้ว ✅)
# ═══════════════════════════════════════════
TELEGRAM_BOT_TOKEN = "8430609004:AAFqwLZSUojR9yrUqW5RS1BKUzARkSraSok"
TELEGRAM_CHAT_ID   = "8355534976"
WEBHOOK_SECRET     = "oksniper2024"
PORT               = 5000

# ═══════════════════════════════════════════
#  ส่งข้อความ Telegram
# ═══════════════════════════════════════════
def send_telegram(message: str) -> bool:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id":    TELEGRAM_CHAT_ID,
        "text":       message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        res.raise_for_status()
        print(f"[OK] Telegram sent ✅")
        return True
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

# ═══════════════════════════════════════════
#  Format ข้อความสวยงาม
# ═══════════════════════════════════════════
def format_signal(data: dict) -> str:
    action   = str(data.get("action", data.get("message", "ALERT"))).upper()
    symbol   = data.get("symbol",   data.get("ticker", "XAUUSD"))
    price    = data.get("price",    data.get("close",  "—"))
    interval = data.get("interval", "M1")
    high     = data.get("high",     "—")
    low      = data.get("low",      "—")
    note     = data.get("note",     "")
    time_now = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")

    if "BUY" in action:
        emoji  = "🟢"
        header = "📈 <b>BUY SIGNAL</b>"
    elif "SELL" in action:
        emoji  = "🔴"
        header = "📉 <b>SELL SIGNAL</b>"
    else:
        emoji  = "⚡"
        header = f"<b>{action}</b>"

    lines = [
        f"{emoji} <b>MACD BOS 50 Sniper</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        header,
        "",
        f"💎 <b>Symbol    :</b> {symbol}",
        f"⏱ <b>Timeframe :</b> {interval}",
        f"💰 <b>Price     :</b> {price}",
        f"📊 <b>High/Low  :</b> {high} / {low}",
        f"🕐 <b>Time      :</b> {time_now}",
    ]
    if note:
        lines += ["", f"📝 {note}"]
    lines += [
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "🤖 <i>@Oksniper_bot</i>"
    ]
    return "\n".join(lines)

# ═══════════════════════════════════════════
#  WEBHOOK — TradingView POST มาที่นี่
# ═══════════════════════════════════════════
@app.route("/webhook", methods=["POST"])
def webhook():
    # ตรวจ secret key
    if request.args.get("secret", "") != WEBHOOK_SECRET:
        return jsonify({"status": "unauthorized"}), 401

    # รับ body
    try:
        data = request.get_json() if request.is_json else {}
        if not data:
            raw = request.data.decode("utf-8").strip()
            try:
                data = json.loads(raw)
            except Exception:
                data = {"action": raw}
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 400

    print(f"[IN] {json.dumps(data, ensure_ascii=False)}")
    ok = send_telegram(format_signal(data))
    return jsonify({"status": "ok" if ok else "failed"}), 200 if ok else 500

# ═══════════════════════════════════════════
#  Health Check
# ═══════════════════════════════════════════
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "running", "bot": "@Oksniper_bot"})

# ═══════════════════════════════════════════
#  Test — เปิด browser http://localhost:5000/test
# ═══════════════════════════════════════════
@app.route("/test", methods=["GET"])
def test():
    ok = send_telegram(format_signal({
        "action":   "BUY",
        "symbol":   "XAUUSD",
        "price":    "2345.50",
        "interval": "M1",
        "high":     "2346.20",
        "low":      "2344.80",
        "note":     "✅ Bot เชื่อมต่อสำเร็จ! พร้อมรับ signal จาก TradingView"
    }))
    return jsonify({"status": "sent ✅" if ok else "failed ❌"})

# ═══════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 55)
    print("  🤖 OK_KUB_BOT (@Oksniper_bot) — READY")
    print(f"  📡 Webhook : http://YOUR_SERVER:{PORT}/webhook?secret={WEBHOOK_SECRET}")
    print(f"  🧪 Test    : http://localhost:{PORT}/test")
    print("=" * 55)
    app.run(host="0.0.0.0", port=PORT, debug=False)
