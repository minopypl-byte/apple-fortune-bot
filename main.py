
import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("3 تفاحات 🍎", callback_data="3")],
        [InlineKeyboardButton("5 تفاحات 🍎", callback_data="5")],
        [InlineKeyboardButton("7 تفاحات 🍎", callback_data="7")],
    ]
    await update.message.reply_text(
        "مرحبا بك في Apple Fortune 🍎\nاختار المستوى:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    cells = random.sample(range(1, 26), 3)
    await q.edit_message_text(
        f"🍎 اقتراحات عشوائية للمستوى {q.data}\n\n"
        f"المربعات: {cells}\n\n"
        "⚠️ هذه ليست توقعات حقيقية ولا تكشف أماكن التفاحات."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("استعمل /start لاختيار المستوى.")

def main():
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_TOKEN missing")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(choose))
    app.run_polling()

if __name__ == "__main__":
    main()
