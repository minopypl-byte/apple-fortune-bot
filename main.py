
import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

ODDS = [1.54, 1.93, 2.41, 4.02, 6.71, 11.18, 27.97, 69.93, 349.68]

games = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🍎 ابدأ المحاكاة", callback_data="start")]]
    await update.message.reply_text(
        "🍎 Apple Fortune\nمحاكاة عشوائية للتجربة فقط.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_level(q, user_id):
    game = games[user_id]
    level = game["level"]
    keyboard = [[InlineKeyboardButton(str(i), callback_data=f"pick:{i-1}")
                 for i in range(1, 6)]]
    keyboard.append([InlineKeyboardButton("🛑 توقف", callback_data="stop")])
    await q.edit_message_text(
        f"🍎 المرحلة {level+1}/9\n"
        f"المضاعف: x{ODDS[level]}\n"
        "اختار خانة من 1 إلى 5:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id

    if q.data == "start":
        games[uid] = {"level": 0, "stake": 100,
                      "fields": [[random.randint(0, 1) for _ in range(5)]
                                 for _ in range(9)]}
        await show_level(q, uid)
        return

    if uid not in games:
        await q.edit_message_text("اكتب /start للبدء من جديد.")
        return

    game = games[uid]

    if q.data == "stop":
        await q.edit_message_text("🛑 توقفت المحاكاة.")
        del games[uid]
        return

    if q.data.startswith("pick:"):
        choice = int(q.data.split(":")[1])
        if game["fields"][game["level"]][choice] == 1:
            await q.edit_message_text("🍏 خسرت في هذه المحاكاة! اكتب /start للإعادة.")
            del games[uid]
            return

        level = game["level"]
        result = game["stake"] * ODDS[level]
        game["level"] += 1

        if game["level"] == 9:
            await q.edit_message_text(f"🏆 انتهت المحاكاة!\nنتيجة افتراضية: {result:.2f}")
            del games[uid]
            return

        await q.edit_message_text(f"✅ نجحت في المرحلة {level+1}!\nنتيجة افتراضية: {result:.2f}")
        await show_level(q, uid)

async def main():
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_TOKEN missing")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(choose))
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
