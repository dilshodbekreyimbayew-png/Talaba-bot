import os
import telebot
from mistralai.client import Mistral

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
MISTRAL_KEY = os.environ.get("MISTRAL_KEY")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Mistral(api_key=MISTRAL_KEY)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Istalgan savolingizni bering.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        chat_response = client.chat(
            model="mistral-small-latest",
            messages=[{"role": "user", "content": message.text}]
        )
        answer = chat_response.choices[0].message.content
        bot.reply_to(message, answer)
    except Exception as e:
        bot.reply_to(message, f"Xatolik yuz berdi: {e}")

print("Bot ishga tushdi...")
bot.infinity_polling()
