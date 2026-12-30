
import os
import json
import random
import asyncio
import logging
from io import BytesIO
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from ddgs import DDGS

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

# =========================
# SETTINGS
# =========================

DATA_FILE = Path("results.json")
MAX_SEARCH_RESULTS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =========================
# DATABASE
# =========================

def load_results():
    try:
        if not DATA_FILE.exists():
            return []

        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        valid = []

        for round_data in data:
            if (
                isinstance(round_data, list)
                and len(round_data) == 10
                and all(
                    isinstance(x, int)
                    and not isinstance(x, bool)
                    and 1 <= x <= 5
                    for x in round_data
                )
            ):
                valid.append(round_data)

        return valid

    except (OSError, json.JSONDecodeError) as error:
        logger.error("Database loading error: %s", error)
        return []


def save_result(columns):
    if (
        not isinstance(columns, list)
        or len(columns) != 10
        or any(
            not isinstance(x, int)
            or isinstance(x, bool)
            or x < 1
            or x > 5
            for x in columns
        )
    ):
        raise ValueError("Invalid round data")

    data = load_results()
    data.append(columns)

    temp_file = DATA_FILE.with_name(DATA_FILE.name + ".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    os.replace(temp_file, DATA_FILE)

    return len(data)


# =========================
# AI STATISTICS
# =========================

def get_ai_guess():
    data = load_results()

    guesses = []
    confidence = []

    for row in range(10):

        values = [
            round_data[row]
            for round_data in data
        ]

        if values:
            counts = Counter(values)
            best, count = counts.most_common(1)[0]

            guesses.append(best - 1)
            confidence.append(count / len(values))

        else:
            guesses.append(random.randrange(5))
            confidence.append(0.0)

    return guesses, confidence, len(data)


# =========================
# IMAGE GENERATOR
# =========================

def make_image(guesses, title="APPLE FORTUNE AI"):

    cell_w = 125
    cell_h = 78
    gap = 12

    width = 5 * cell_w + 6 * gap
    height = 10 * cell_h + 11 * gap + 90

    img = Image.new(
        "RGB",
        (width, height),
        "#101820"
    )

    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(
            "DejaVuSans.ttf",
            22
        )
        small_font = ImageFont.truetype(
            "DejaVuSans.ttf",
            17
        )
    except OSError:
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    draw.text(
        (20, 25),
        title,
        fill="#00e5a0",
        font=font
    )

    for row in range(10):

        y = 75 + row * (cell_h + gap)

        draw.text(
            (width - 35, y + 28),
            str(row + 1),
            fill="white",
            font=small_font
        )

        for col in range(5):

            x = 20 + col * (cell_w + gap)

            safe = col == guesses[row]

            color = (
                "#16864b"
                if safe
                else "#39434d"
            )

            draw.rounded_rectangle(
                (
                    x,
                    y,
                    x + cell_w,
                    y + cell_h
                ),
                radius=13,
                fill=color
            )

            label = "SAFE" if safe else str(col + 1)

            draw.text(
                (x + 48, y + 28),
                label,
                fill="white",
                font=small_font
            )

    draw.text(
        (20, height - 32),
        "STATISTICAL GUESS - NOT GUARANTEED",
        fill="white",
        font=small_font
    )

    output = BytesIO()

    img.save(output, format="PNG")
    output.seek(0)

    return output


# =========================
# COMMANDS
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = (
        "🍎 مرحبا بك في Apple Fortune AI Bot\n\n"
        "/guess - تخمين عشوائي\n"
        "/ai - تحليل النتائج المسجلة\n"
        "/result 1 2 3 4 5 1 2 3 4 5 - تسجيل نتيجة\n"
        "/stats - الإحصائيات\n"
        "/search كلمات البحث - البحث في الإنترنت\n\n"
        "⚠️ التحليل إحصائي ولا يكشف التفاحات المخفية."
    )

    await update.message.reply_text(text)


async def guess(update: Update, context: ContextTypes.DEFAULT_TYPE):

    guesses = [
        random.randrange(5)
        for _ in range(10)
    ]

    photo = make_image(
        guesses,
        "RANDOM GUESSES"
    )

    await update.message.reply_photo(
        photo=photo,
        caption=(
            "🍎 تخمينات عشوائية فقط.\n"
            "لا توجد ضمانات بأن الخانات آمنة."
        )
    )


async def ai(update: Update, context: ContextTypes.DEFAULT_TYPE):

    guesses, confidence, rounds = get_ai_guess()

    photo = make_image(
        guesses,
        "APPLE FORTUNE AI"
    )

    average = (
        sum(confidence) / 10
        if confidence
        else 0
    )

    await update.message.reply_photo(
        photo=photo,
        caption=(
            "🤖 تحليل إحصائي للنتائج\n\n"
            f"📊 الجولات المسجلة: {rounds}\n"
            f"📈 متوسط تكرار الاختيارات: {average:.1%}\n\n"
            "هذه النسبة تصف تكرار البيانات السابقة فقط، "
            "وليست احتمال الفوز في الجولة القادمة."
        )
    )


async def result(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) != 10:

        await update.message.reply_text(
            "❌ أدخل 10 أرقام بالضبط.\n\n"
            "مثال:\n"
            "/result 1 2 3 4 5 1 2 3 4 5"
        )
        return

    try:

        columns = [
            int(value)
            for value in context.args
        ]

        if any(
            value < 1 or value > 5
            for value in columns
        ):
            raise ValueError

        total = save_result(columns)

        await update.message.reply_text(
            "✅ تم تسجيل الجولة بنجاح!\n"
            f"📊 مجموع الجولات: {total}"
        )

    except ValueError:

        await update.message.reply_text(
            "❌ كل رقم يجب أن يكون بين 1 و5."
        )

    except OSError as error:

        logger.error("Saving error: %s", error)

        await update.message.reply_text(
            "❌ تعذر حفظ النتيجة. حاول مرة أخرى."
        )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):

    data = load_results()

    if not data:

        await update.message.reply_text(
            "📊 لا توجد نتائج مسجلة حتى الآن.\n"
            "استعمل /result لتسجيل جولة."
        )
        return

    total = len(data)

    text = (
        "📊 إحصائيات Apple Fortune\n\n"
        f"عدد الجولات: {total}\n\n"
    )

    for row in range(10):

        values = [
            round_data[row]
            for round_data in data
        ]

        counts = Counter(values)

        best, count = counts.most_common(1)[0]

        text += (
            f"الصف {row + 1}: "
            f"الخانة {best} تكررت {count} مرة "
            f"({count / total:.1%})\n"
        )

    await update.message.reply_text(text)


# =========================
# WEB SEARCH
# =========================

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = " ".join(context.args).strip()

    if not query:

        await update.message.reply_text(
            "اكتب كلمات البحث.\n\n"
            "مثال:\n"
            "/search Apple of Fortune game"
        )
        return

    await update.message.reply_text(
        "🔎 جاري البحث..."
    )

    try:

        def perform_search():
            with DDGS() as ddgs:
                return list(
                    ddgs.text(
                        query,
                        max_results=MAX_SEARCH_RESULTS
                    )
                )

        results = await asyncio.to_thread(
            perform_search
        )

        if not results:

            await update.message.reply_text(
                "لم يتم العثور على نتائج."
            )
            return

        for item in results:

            title = item.get(
                "title",
                "بدون عنوان"
            )

            link = item.get(
                "href",
                ""
            )

            body = item.get(
                "body",
                ""
            )

            message = (
                f"🔎 {title}\n\n"
                f"{body[:500]}\n\n"
                f"{link}"
            )

            await update.message.reply_text(
                message[:3900],
                disable_web_page_preview=True
            )

    except Exception as error:

        logger.error(
            "Search error: %s",
            error
        )

        await update.message.reply_text(
            "❌ تعذر البحث حالياً. حاول لاحقاً."
        )


# =========================
# ERROR HANDLER
# =========================

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Telegram error: %s",
        context.error
    )


# =========================
# MAIN
# =========================

def main():

    token = os.getenv("TELEGRAM_TOKEN")

    if not token:
        raise RuntimeError(
            "TELEGRAM_TOKEN is missing"
        )

    app = (
        Application.builder()
        .token(token)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("guess", guess)
    )

    app.add_handler(
        CommandHandler("ai", ai)
    )

    app.add_handler(
        CommandHandler("result", result)
    )

    app.add_handler(
        CommandHandler("stats", stats)
    )

    app.add_handler(
        CommandHandler("search", search)
    )

    app.add_error_handler(error_handler)

    logger.info("Apple Fortune AI Bot started")

    app.run_polling()


if __name__ == "__main__":
    main()
