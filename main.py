import os
import json
import random
import asyncio
from io import BytesIO
from collections import Counter

from PIL import Image, ImageDraw
from ddgs import DDGS
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

DATA_FILE = "results.json"


def load_results():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_result(columns):
    data = load_results()
    data.append(columns)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def get_ai_guess():
    data = load_results()
    # Each saved round contains the observed safe column (1..5) for each row.
    # This is frequency analysis, not a model that can reveal hidden outcomes.
    guesses = []
    confidence = []
    for row in range(10):
        values = [round_data[row] for round_data in data]
        if values:
            counts = Counter(values)
            best, count = counts.most_common(1)[0]
            guesses.append(best - 1)
            confidence.append(count / len(values))
        else:
            guesses.append(random.randrange(5))
            confidence.append(0.0)
    return guesses, confidence, len(data)


def make_image(guesses, title="APPLE FORTUNE AI"):
    cell_w, cell_h, gap = 125, 78, 12
    width, height = 5 * cell_w + 6 * gap, 10 * cell_h + 11 * gap + 90
    img = Image.new("RGB", (width, height), "#101820")
    draw = ImageDraw.Draw(img)
    draw.text((width // 2 - 85, 24), title, fill="white")

    for r in range(10):
        y = 70 + r * (cell_h + gap)
        draw.text((width - 35, y + 28), str(r + 1), fill="#ffffff")
        for c in range(5):
            x = 20 + c * (cell_w + gap)
            safe = c == guesses[r]
            color = "#16864b" if safe else "#39434d"
            draw.rounded_rectangle(
                (x, y, x + cell_w, y + cell_h),
                radius=13, fill=color
            )
            draw.text((x + 55, y + 30), "SAFE" if safe else str(c + 1),
                      fill="white")
    draw.text((20, height - 32), "STATISTICAL GUESS - NOT GUARANTEED",
              fill="#ffffff")
    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)
    return output


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍎 مرحبا بك في Apple Fortune AI Bot\n\n"
        "/guess - تخمين عشوائي\n"
        "/ai - تحليل النتائج المسجلة\n"
        "/result 1 2 3 4 5 1 2 3 4 5 - تسجيل نتيجة جولة (10 أرقام)\n"
        "/stats - إحصائيات البيانات\n"
        "/search كلمات البحث - البحث في الويب\n\n"
        "تنبيه: لا يوجد كشف مضمون للتفاحات المخفية."
    )


async def guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    guesses = [random.randrange(5) for _ in range(10)]
    await update.message.reply_photo(
        photo=make_image(guesses, "RANDOM GUESSES"),
        caption="🍎 تخمينات عشوائية فقط، وليست تفاحات آمنة مضمونة."
    )


async def ai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    guesses, confidence, rounds = get_ai_guess()
    await update.message.reply_photo(
        photo=make_image(guesses, "APPLE FORTUNE AI"),
        caption=(
            f"🤖 تحليل تكرار النتائج المسجلة\n"
            f"الجولات المسجلة: {rounds}\n"
            f"متوسط تكرار الاختيار: {sum(confidence)/10:.1%}\n"
            "هذه النسب تصف البيانات السابقة فقط ولا تتنبأ بنتيجة الجولة القادمة."
        )
    )


async def result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 10:
        await update.message.reply_text(
            "استعمل: /result 1 2 3 4 5 1 2 3 4 5\n"
            "أدخل رقم الخانة الآمنة الفعلي من 1 إلى 5 لكل صف، بالترتيب."
        )
        return
    try:
        columns = [int(x) for x in context.args]
        if any(x < 1 or x > 5 for x in columns):
            raise ValueError
    except ValueError:
        await update.message.reply_text("كل رقم لازم يكون بين 1 و5.")
        return

    save_result(columns)
    await update.message.reply_text(
        f"✅ تسجلت الجولة. المجموع الآن: {len(load_results())} جولة."
    )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_results()
    if not data:
        await update.message.reply_text(
            "مازال ما كاين حتى نتيجة مسجلة. استعمل /result بعد جولة."
        )
        return
    await update.message.reply_text(
        f"📊 عدد الجولات المسجلة: {len(data)}\n"
        "البيانات تُستخدم لحساب تكرار الخانات في كل صف."
    )


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args).strip()
    if not query:
        await update.message.reply_text(
            "اكتب مثلا:\n/search Apple of Fortune game"
        )
        return
    await update.message.reply_text("🔎 جاري البحث...")
    try:
        results = await asyncio.to_thread(
            lambda: list(DDGS().text(query, max_results=5))
        )
        if not results:
            await update.message.reply_text("ما لقيتش نتائج.")
            return
        for item in results:
            title = item.get("title", "بدون عنوان")
            link = item.get("href", "")
            body = item.get("body", "")
            msg = f"🔎 {title}\n{body[:500]}\n{link}"
            await update.message.reply_text(msg[:3900], disable_web_page_preview=True)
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
    app.add_handler(CommandHandler("ai", ai))
    app.add_handler(CommandHandler("result", result))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("search", search))
    app.run_polling()


if __name__ == "__main__":
    main()
