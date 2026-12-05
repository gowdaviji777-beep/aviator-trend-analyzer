import os, sqlite3, logging
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

DB = os.getenv("AVIATOR_DB", "aviator.db")
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
logging.basicConfig(level=logging.INFO)

def init():
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            multiplier REAL NOT NULL,
            created_at TEXT NOT NULL
        )""")
init()

def add(value):
    with sqlite3.connect(DB) as c:
        c.execute("INSERT INTO rounds(multiplier, created_at) VALUES (?, ?)",
                  (value, datetime.now(timezone.utc).isoformat()))

def get_values(limit=None):
    with sqlite3.connect(DB) as c:
        q = "SELECT multiplier FROM rounds ORDER BY id DESC"
        if limit: q += f" LIMIT {int(limit)}"
        return [r[0] for r in c.execute(q).fetchall()]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Aviator Trend Analyzer V2\n"
        "Send a multiplier such as 1.45 to record it.\n"
        "/stats - historical statistics\n/last - last 20 rounds\n"
        "Analysis is descriptive only; it cannot predict future rounds."
    )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    vals = get_values()
    if not vals:
        await update.message.reply_text("No rounds recorded yet.")
        return
    vals_sorted = sorted(vals)
    median = vals_sorted[len(vals_sorted)//2]
    mean = sum(vals)/len(vals)
    low = sum(v < 2 for v in vals)
    mid = sum(2 <= v <= 5 for v in vals)
    high = sum(v > 5 for v in vals)
    await update.message.reply_text(
        f"Rounds: {len(vals)}\nMean: {mean:.2f}x\nMedian: {median:.2f}x\n"
        f"LOW (<2x): {low} ({low/len(vals)*100:.1f}%)\n"
        f"MEDIUM (2x–5x): {mid} ({mid/len(vals)*100:.1f}%)\n"
        f"HIGH (>5x): {high} ({high/len(vals)*100:.1f}%)"
    )

async def last(update: Update, context: ContextTypes.DEFAULT_TYPE):
    vals = get_values(20)
    if not vals:
        await update.message.reply_text("No rounds recorded yet.")
    else:
        await update.message.reply_text("Latest first:\n" + "\n".join(f"{v:.2f}x" for v in vals))

async def record_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = (update.message.text or "").strip().lower().replace("x", "")
    try:
        value = float(raw)
        if value < 1:
            raise ValueError()
        add(value)
        await update.message.reply_text(f"Recorded {value:.2f}x. Use /stats for the summary.")
    except ValueError:
        await update.message.reply_text("Send a valid multiplier, e.g. 1.45")

def main():
    if not TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN before starting the bot.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("last", last))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, record_text))
    app.run_polling()

if __name__ == "__main__":
    main()
