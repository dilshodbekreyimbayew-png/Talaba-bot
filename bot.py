import os
import time
import telebot
from mistralai.client import MistralClient

# Tokeningizni va API kalitingizni shu yerga yozing
TELEGRAM_TOKEN = "BU_YERGA_TELEGRAM_TOKENNI_QOYING"
MISTRAL_KEY = "BU_YERGA_MISTRAL_API_KEYNI_QOYING"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = MistralClient(api_key=MISTRAL_KEY)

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
