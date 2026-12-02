import os
import telebot
from flask import Flask, request
import google.generativeai as genai
from PIL import Image
import io

# --- SOZLAMALAR ---
# BU YERGA O'Z KALITLARINGIZNI YOZING (qo'shtirnoq ichiga)
TELEGRAM_TOKEN = "9217281526:AAECUvgG3w-c8JNvA9qSRuDt_sNzdhgdwuk"
GEMINI_API_KEY = "AQ.Ab8RN6KGPP0hF9u2D3eAwZ2h7AMZUSG6ST8LvE9CsjmfIcAqrw"
MY_ID = 7617021922

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Gemini'ni sozlash
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

app = Flask(__name__)

SYSTEM_PROMPT = "Sen o'zbek tilida gapiradigan, juda aqlli va bilimdon yordamchisan. Har qanday savolga aniq, to'liq va tushunarli javob ber. Rasmlarni ham tahlil qila olasan. Hech qachon 'yordam bera olmayman' deb javob berma."

@app.route('/')
def health():
    return "Bot is running!", 200

# --- WEBHOOK (Telegram xabarlarni shu manzilga yuboradi) ---
@app.route(f'/{TELEGRAM_TOKEN}', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        return '', 403

# --- MATNLI XABARLARNI QABUL QILISH ---
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Savol bering yoki rasm tashlang, men tushuntirib beraman!")

@bot.message_handler(content_types=['text'])
def handle_text(message):
    bot.send_chat_action(message.chat.id, 'typing')
    try:
        prompt = f"{SYSTEM_PROMPT}\n\nFoydalanuvchi savoli: {message.text}"
        response = model.generate_content(prompt)
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, f"Xatolik yuz berdi: {e}")

# --- RASMLI XABARLARNI QABUL QILISH ---
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    bot.send_chat_action(message.chat.id, 'typing')
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        image = Image.open(io.BytesIO(downloaded_file))
        
        prompt = f"{SYSTEM_PROMPT}\n\nBu rasmda nima bor? Batafsil tushuntirib ber."
        response = model.generate_content([prompt, image])
        
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, f"Rasmni o'qishda xatolik: {e}")

# --- WEBHOOKNI O'RNATISH ---
def setup_webhook():
    render_url = os.environ.get("RENDER_EXTERNAL_URL")
    if render_url:
        webhook_url = f"{render_url}/{TELEGRAM_TOKEN}"
        bot.remove_webhook()
        bot.set_webhook(url=webhook_url)
        print(f"Webhook o'rnatildi: {webhook_url}")

with app.app_context():
    setup_webhook()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
