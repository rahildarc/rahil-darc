import os
import sqlite3
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ==========================================
# CONFIGURATION
# ==========================================
BOT_USERNAME = "@RahilDarcCRM_bot"
# Uses environment variable if set, otherwise falls back to your provided token
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8676321499:AAELAqbVBQMMy2CYSMNn-isBXiK7QozGWZY")

# Ensure DB path resolves reliably relative to this script's folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "rahildarc.db")

# Configure logging for clear terminal feedback
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ==========================================
# HELPER FUNCTIONS
# ==========================================
def escape_md(text: str) -> str:
    """Escapes basic Markdown characters in user-submitted database fields to prevent Telegram parse errors."""
    if text is None:
        return "N/A"
    text = str(text)
    for char in ("_", "*", "`", "["):
        text = text.replace(char, f"\\{char}")
    return text


def init_db():
    """Ensures the clients table exists so commands don't crash on a fresh database."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                primary_focus TEXT,
                budget TEXT,
                status TEXT DEFAULT 'New Lead'
            )
        """)
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")


# ==========================================
# BOT COMMAND HANDLERS
# ==========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays the welcome message and available commands."""
    await update.message.reply_text(
        f"💀 *RAHIL DARC COMMAND BOT ONLINE* ({escape_md(BOT_USERNAME)})\n\n"
        "Available Commands:\n"
        "`/leads` — View latest 10 client inquiries\n"
        "`/status <id> <status>` — Update client status (e.g. `/status 1 In-Progress`)\n"
        "`/stats` — View agency pipeline count",
        parse_mode="Markdown"
    )


async def leads(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fetches and displays the latest 10 client inquiries from SQLite."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, primary_focus, budget, status FROM clients ORDER BY id DESC LIMIT 10"
        )
        rows = cursor.fetchall()
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"Error fetching leads: {e}")
        await update.message.reply_text("⚠️ Database error while retrieving leads.")
        return

    if not rows:
        await update.message.reply_text("No client inquiries yet.")
        return

    msg = "📋 *LATEST CLIENT PIPELINE:*\n\n"
    for r in rows:
        client_id = r[0]
        name = escape_md(r[1])
        focus = escape_md(r[2])
        budget = escape_md(r[3])
        status = escape_md(r[4])
        msg += f"🔹 *#{client_id} {name}*\n   Focus: {focus} | {budget}\n   Status: `{status}`\n\n"

    await update.message.reply_text(msg, parse_mode="Markdown")


async def set_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Updates the status of a specific client ID."""
    if not context.args or len(context.args) < 2:
        await update.message.reply_text(
            "Usage: `/status <id> <NewStatus>`\nExample: `/status 1 Contacted`",
            parse_mode="Markdown"
        )
        return

    # Validate that client ID is an integer
    try:
        client_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid ID. Please provide a numeric client ID (e.g. `/status 1 In-Progress`).", parse_mode="Markdown")
        return

    new_status = " ".join(context.args[1:]).strip()

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE clients SET status = ? WHERE id = ?", (new_status, client_id))
        updated = cursor.rowcount
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"Error updating status: {e}")
        await update.message.reply_text("⚠️ Database error while updating client status.")
        return

    if updated:
        await update.message.reply_text(
            f"✅ Client *#{client_id}* updated to *{escape_md(new_status)}*",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(f"❌ Client #{client_id} not found.")


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays total inquiries and pending 'New Lead' count."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM clients")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM clients WHERE status = 'New Lead'")
        new_leads = cursor.fetchone()[0]
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"Error fetching stats: {e}")
        await update.message.reply_text("⚠️ Database error while calculating stats.")
        return

    await update.message.reply_text(
        f"📊 *RAHIL DARC TELEMETRY*\n\n"
        f"Total Inquiries: *{total}*\n"
        f"Pending Leads: *{new_leads}*",
        parse_mode="Markdown"
    )


# ==========================================
# MAIN ENTRY POINT
# ==========================================
if __name__ == "__main__":
    init_db()
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("leads", leads))
    app.add_handler(CommandHandler("status", set_status))
    app.add_handler(CommandHandler("stats", stats))

    print(f"Rahil Darc Telegram Bot ({BOT_USERNAME}) is listening...")
    app.run_polling()