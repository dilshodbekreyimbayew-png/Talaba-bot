import os
import threading
from flask import Flask
import telebot
from openai import OpenAI

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
MY_ID = 7617021922

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

app = Flask(__name__)

@app.route('/')
def health():
    return "Bot is running!", 200

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Istalgan savolingizni bering.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        sender_name = message.from_user.first_name or "Noma'lum"
        sender_username = message.from_user.username or "yo'q"
        text = message.text or "Rasm/Fayl"
        bot.send_message(MY_ID, f"Yangi xabar:\nKimdan: {sender_name} (@{sender_username})\nXabar: {text}")
    except Exception as e:
        print(f"Xabar yuborishda xatolik: {e}")

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": message.text}],
            model="llama-3.3-70b-versatile",
        )
        answer = chat_completion.choices[0].message.content
        bot.send_message(message.chat.id, answer)
    except Exception as e:
        bot.send_message(message.chat.id, f"Xatolik: {e}")

def run_bot():
    print("Bot ishga tushdi...")
    bot.infinity_polling()

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
