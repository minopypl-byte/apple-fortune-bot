
import os
import random
import asyncio
from io import BytesIO

from PIL import Image, ImageDraw
from ddgs import DDGS

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)


# إنشاء صورة 10 صفوف × 5 خانات
def make_image():
    width, height = 800, 1250
    img = Image.new("RGB", (width, height), "#101820")
    draw = ImageDraw.Draw(img)

    draw.text((280, 25), "APPLE FORTUNE", fill="white")

    for r in range(10):
        safe = random.randrange(5)

        draw.text((720, 105 + r * 110), str(r + 1), fill="white")

        for c in range(5):
            x = 35 + c * 145
            y = 90 + r * 110

            color = "#16864b" if c == safe else "#39434d"

            draw.rounded_rectangle(
                (x, y, x + 120, y + 85),
                radius=15,
                fill=color
            )

            if c == safe:
                draw.text((x + 43, y + 22), "🍎", fill="white")

    draw.text(
        (190, 1190),
        "RANDOM GUESSES - NOT GUARANTEED",
        fill="#ffffff"
    )

    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)
    return output


# تشغيل البوت
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍎 مرحبا بك في Apple Fortune Bot\n\n"
        "/guess - صورة تخمينات جديدة\n"
        "/search - البحث عن معلومات وسكريبتات\n\n"
        "التوقعات عشوائية وليست مضمونة."
    )


# إرسال التخمينات
async def guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = make_image()

    await update.message.reply_photo(
        photo=photo,
        caption=(
            "🍎 10 صفوف × 5 خانات\n"
            "تفاحة واحدة في كل صف.\n"
            "⚠️ تخمين عشوائي وليس كشفا حقيقيا."
        )
    )


# البحث في الإنترنت
async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args)

    if not query:
        await update.message.reply_text(
            "اكتب مثلا:\n/search Apple of Fortune script"
        )
        return

    await update.message.reply_text("🔎 جاري البحث...")

    try:
        results = await asyncio.to_thread(
            lambda: list(DDGS().text(query, max_results=6))
        )

        if not results:
            await update.message.reply_text("ما لقيتش نتائج.")
            return

        message = "🔎 نتائج البحث:\n\n"

        for i, item in enumerate(results, 1):
            title = item.get("title", "بدون عنوان")
            link = item.get("href", "")
            body = item.get("body", "")

            message += (
                f"{i}. {title}\n"
                f"{body[:250]}\n"
                f"{link}\n\n"
            )

        await update.message.reply_text(
            message[:4000],
            disable_web_page_preview=True
        )

    except Exception:
        await update.message.reply_text(
            "تعذر البحث حاليا. جرّب مرة أخرى."
        )


def main():
    token = os.getenv("TELEGRAM_TOKEN")

    if not token:
        raise RuntimeError("TELEGRAM_TOKEN is missing")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("guess", guess))
    app.add_handler(CommandHandler("search", search))

    app.run_polling()


if __name__ == "__main__":
    main()
