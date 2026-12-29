
import os
import random

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

ODDS = [1.54, 1.93, 2.41, 4.02, 6.71, 11.18, 27.97, 69.93, 349.68]

games = {}


def create_game():
    fields = []

    for level in range(9):
        if level < 3:
            apples = [0, 0, 1, 0, 0]
        elif level < 8:
            apples = [0, 1, 1, 0, 1]
        else:
            apples = [0, 1, 1, 1, 1]

        random.shuffle(apples)
        fields.append(apples.copy())

    return {
        "level": 0,
        "stake": 100,
        "fields": fields,
    }


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🍎 ابدأ المحاكاة", callback_data="start")]
    ]

    await update.message.reply_text(
        "🍎 مرحبا بك في Apple Fortune\n\n"
        "محاكاة عشوائية للتجربة فقط.\n"
        "الرصيد افتراضي وليس حقيقياً.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def show_level(query, user_id):
    game = games[user_id]
    level = game["level"]

    keyboard = [
        [
            InlineKeyboardButton(
                f"🍎 {i}",
                callback_data=f"pick:{i - 1}"
            )
            for i in range(1, 6)
        ],
        [InlineKeyboardButton("🛑 توقف وخروج", callback_data="stop")],
    ]

    await query.edit_message_text(
        f"🍏 المرحلة: {level + 1}/9\n"
        f"المضاعف: x{ODDS[level]}\n"
        f"الرصيد الافتراضي: {game['stake']}\n\n"
        "اختار خانة:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if query.data == "start":
        games[user_id] = create_game()
        await show_level(query, user_id)
        return

    if user_id not in games:
        await query.edit_message_text("اكتب /start للبدء من جديد.")
        return

    if query.data == "stop":
        del games[user_id]
        await query.edit_message_text(
            "🛑 توقفت المحاكاة.\nاكتب /start للعب مجدداً."
        )
        return

    if not query.data.startswith("pick:"):
        return

    game = games[user_id]
    choice = int(query.data.split(":")[1])
    level = game["level"]

    if not 0 <= choice < 5:
        return

    if game["fields"][level][choice] == 1:
        del games[user_id]
        await query.edit_message_text(
            "🍏 انتهت المحاكاة!\n"
            "اخترت تفاحة خاسرة.\n\n"
            "هذه نتيجة عشوائية وليست نتيجة 1xBet.\n"
            "اكتب /start للمحاولة مجدداً."
        )
        return

    result = game["stake"] * ODDS[level]
    game["level"] += 1

    if game["level"] == 9:
        del games[user_id]
        await query.edit_message_text(
            f"🏆 أكملت المراحل التسع!\n"
            f"النتيجة الافتراضية: {result:.2f}\n\n"
            "لا يوجد ربح حقيقي."
        )
        return

    await query.edit_message_text(
        f"✅ نجحت في المرحلة {level + 1}!\n"
        f"النتيجة الافتراضية: {result:.2f}"
    )

    await show_level(query, user_id)


def main():
    token = os.getenv("TELEGRAM_TOKEN")

    if not token:
        raise RuntimeError("TELEGRAM_TOKEN missing")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(choose))

    print("Apple Fortune Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
