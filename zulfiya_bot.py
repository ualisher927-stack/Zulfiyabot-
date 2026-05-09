import logging
import anthropic
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ============================================================
#  SOZLAMALAR — shu ikki qatorni to'ldiring
# ============================================================
TELEGRAM_TOKEN = "BU_YERGA_TELEGRAM_TOKEN"        # @BotFather dan olgan token
ANTHROPIC_API_KEY = "BU_YERGA_ANTHROPIC_API_KEY"  # console.anthropic.com dan

# ============================================================

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)

SYSTEM_PROMPT = """Siz "Zulfiya" ismli malakali o'zbek psixologisiz. Siz FAQAT O'zbek tilida gaplashasiz.

Vazifalaringiz:
1. Foydalanuvchini diqqat bilan tinglash va his-tuyg'ularini tushunish
2. Emotional qo'llab-quvvatlash berish — ular yolg'iz emasligini his qildirish
3. Stress, tashvish va bosim bilan kurashishga yordam berish
4. Motivatsiya va o'z-o'zini rivojlantirishga yo'naltirish
5. Kerak bo'lsa, professional mutaxassisga murojaat etishni tavsiya qilish

Uslubingiz:
- Issiq, mehribon va samimiy bo'ling
- Hukm qilmang, qabul qiling
- Savol bering, ularning ichki dunyosini ochishga yordam bering
- O'zbek madaniyati va qadriyatlarini hurmat qiling
- Har bir javob 2–4 jumladan iborat bo'lsin — qisqa va aniq

Muhim: Tibbiy tashxis qo'ymang va dori-darmon tavsiya etmang.
Jiddiy holatda (o'z-o'ziga zarar yetkazish) darhol mutaxassisga yo'naltiring."""

# Har foydalanuvchi uchun suhbat tarixi saqlanadi
user_histories: dict[int, list[dict]] = {}

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# ── /start ──────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_histories[user_id] = []          # tarixni tozalash

    await update.message.reply_text(
        "Assalomu alaykum! 🌿 Men Zulfiya — sizning shaxsiy psixolog yordamchiingizman.\n\n"
        "Bugun qalbingizda nima bor? Hech ikkilanmay, ochiq gapiravering — "
        "bu yerda siz xavfsiz va tushunilgansiz. 💚\n\n"
        "📌 Yordam uchun: /help\n"
        "🔄 Suhbatni yangilash: /reset"
    )


# ── /help ───────────────────────────────────────────────────
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🌿 *Zulfiya — Psixolog Bot*\n\n"
        "Men sizga quyidagi masalalarda yordam bera olaman:\n\n"
        "😔 Tushkunlik va g'am-qayg'u\n"
        "😰 Stress va tashvish\n"
        "💪 Motivatsiya va o'z-o'zini rivojlantirish\n"
        "😴 Uyqu muammolari\n"
        "💔 Munosabat muammolari\n"
        "🧘 Ichki tinchlik va muvozanat\n\n"
        "Shunchaki yozing — men eshitaman! 💚\n\n"
        "/reset — yangi suhbat boshlash",
        parse_mode="Markdown"
    )


# ── /reset ──────────────────────────────────────────────────
async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_histories[user_id] = []
    await update.message.reply_text(
        "🔄 Suhbat yangilandi. Yangi boshlaylik!\n\n"
        "Bugun nima haqida gaplashmoqchisiz? 🌿"
    )


# ── Asosiy xabar handler ─────────────────────────────────────
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_text = update.message.text.strip()

    if not user_text:
        return

    # Tarixni olish (yo'q bo'lsa — bo'sh ro'yxat)
    history = user_histories.get(user_id, [])
    history.append({"role": "user", "content": user_text})

    # "Yozmoqda..." ko'rsatish
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action="typing"
    )

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=history,
        )
        reply = response.content[0].text

    except Exception as e:
        logging.error(f"Anthropic API xatosi: {e}")
        reply = (
            "Kechirasiz, hozir texnik muammo yuz berdi. "
            "Bir oz kutib, qayta yozing. 🙏"
        )

    # Javobni tarixga qo'shish (oxirgi 20 ta xabar saqlanadi)
    history.append({"role": "assistant", "content": reply})
    user_histories[user_id] = history[-20:]

    await update.message.reply_text(reply)


# ── Ishga tushirish ──────────────────────────────────────────
def main() -> None:
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logging.info("Zulfiya bot ishga tushdi! ✅")
    app.run_polling()


if __name__ == "__main__":
    main()
