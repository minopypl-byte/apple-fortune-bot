
import os
import random
from io import BytesIO
from PIL import Image, ImageDraw
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

def make_image():
    img = Image.new("RGB", (800, 300), "#17202b")
    draw = ImageDraw.Draw(img)

    chosen = random.sample(range(5), 4)

    draw.text((260, 25), "APPLE FORTUNE", fill="white")

    for i in range(5):
        x = 25 + i * 155
        color = "#16864b" if i in chosen else "#555e68"

        draw.rounded_rectangle(
            (x, 90, x + 130, 220),
            radius=20,
            fill=color
        )

        if i in chosen:
            draw.ellipse((x+40, 120, x+90, 175), fill="#ff3030")
            draw.ellipse((x+53, 108, x+78, 135), fill="#ff3030")
            draw.ellipse((x+65, 100, x+85, 115), fill="#55cc55")
            draw.text((x+55, 180), "✓", fill="white")

    draw.text((230, 250), "4 RANDOM GUESSES - NOT GUARANTEED",
              fill="white")

    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)
    return output

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🍎 مرحبا! اكتب /guess باش نبعثلك صورة التخمينات."
    )

async def guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = make_image()
    await update.message.reply_photo(
        photo=photo,
        caption="🍏 4 تخمينات عشوائية. ماشي تفاحات مضمونة."
    )

def main():
    token = os.getenv("TELEGRAM_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("guess", guess))
    app.run_polling()

if __name__ == "__main__":
    main()
