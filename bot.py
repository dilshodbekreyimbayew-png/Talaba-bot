import os
import telebot
from flask import Flask, request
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

# Telegram xabarlarni shu manzilga yuboradi
@app.route(f'/{TELEGRAM_TOKEN}', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        return '', 403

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
            model="openai/gpt-oss-120b",
        )
        answer = chat_completion.choices[0].message.content
        bot.send_message(message.chat.id, answer)
    except Exception as e:
        bot.send_message(message.chat.id, f"Xatolik: {e}")

# Webhook'ni o'rnatish (Render'ning manzili bilan)
@app.before_first_request
def setup_webhook():
    render_url = os.environ.get("RENDER_EXTERNAL_URL", "https://talaba-bot-5huh.onrender.com")
    webhook_url = f"{render_url}/{TELEGRAM_TOKEN}"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
