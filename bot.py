import os
import telebot
from mistralai.client import Mistral

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
MISTRAL_KEY = os.environ.get("MISTRAL_KEY")

# BU YERGA O'ZINGIZNING ID RAQAMINGIZNI YOZING (faqat raqam)
MY_ID = "@Rembo2003"
bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Mistral(api_key=MISTRAL_KEY)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Istalgan savolingizni bering.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # 1. Kelgan xabarni sizga (adminga) yuborish
    try:
        sender_name = message.from_user.first_name or "Noma'lum"
        sender_username = message.from_user.username or "yo'q"
        text = message.text or "Rasm/Fayl"
        forward_msg = f"Yangi xabar:\nKimdan: {sender_name} (@{sender_username})\nXabar: {text}"
        bot.send_message(MY_ID, forward_msg)
    except Exception as e:
        print(f"Sizga xabar yuborishda xatolik: {e}")

    # 2. AI orqali javob berish (chat.complete orqali)
    try:
        chat_response = client.chat.complete(
            model="mistral-small-latest",
            messages=[{"role": "user", "content": message.text}]
        )
        answer = chat_response.choices[0].message.content
        bot.reply_to(message, answer)
    except Exception as e:
        bot.reply_to(message, f"Xatolik yuz berdi: {e}")

print("Bot ishga tushdi...")
bot.infinity_polling()
