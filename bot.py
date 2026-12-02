import os
import telebot
from flask import Flask, request
from PIL import Image
import io
import requests
import base64

# --- SOZLAMALAR ---
TELEGRAM_TOKEN = "9217281526:AAECUvgG3w-c8JNvA9qSRuDt_sNzdhgdwuk"
GEMINI_API_KEY = "AQ.Ab8RN6KGPP0hF9u2D3eAwZ2h7AMZUSG6ST8LvE9CsjmfIcAqrw"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
app = Flask(__name__)

SYSTEM_PROMPT = "Sen o'zbek tilida gapiradigan, juda aqlli va bilimdon yordamchisan. Har qanday savolga aniq, to'liq va tushunarli javob ber. Rasmlarni ham tahlil qila olasan."

@app.route('/')
def health():
    return "Bot is running!", 200

@app.route(f'/{TELEGRAM_TOKEN}', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        return '', 403

# --- TO'G'RIDAN-TO'G'RI REST API ORQALI JAVOB OLISH ---
def get_ai_response(prompt, image=None):
    # Kalitni URL manzil orqali yuborish (AQ. kalitlar bilan aniq ishlaydi)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    headers = {'Content-Type': 'application/json'}
    
    parts = [{"text": prompt}]
    
    if image:
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        parts.append({
            "inline_data": {
                "mime_type": "image/jpeg",
                "data": img_str
            }
        })
        
    payload = {
        "contents": [{"parts": parts}]
    }
    
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code == 200:
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    else:
        raise Exception(f"Google API xatosi: {response.text}")

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Savol bering yoki rasm tashlang!")

@bot.message_handler(content_types=['text'])
def handle_text(message):
    bot.send_chat_action(message.chat.id, 'typing')
    try:
        prompt = f"{SYSTEM_PROMPT}\n\nSavol: {message.text}"
        answer = get_ai_response(prompt)
        bot.reply_to(message, answer)
    except Exception as e:
        bot.reply_to(message, f"Xatolik: {e}")

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    bot.send_chat_action(message.chat.id, 'typing')
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        image = Image.open(io.BytesIO(downloaded_file))
        
        prompt = f"{SYSTEM_PROMPT}\n\nBu rasmda nima bor? Batafsil tushuntirib ber."
        answer = get_ai_response(prompt, image)
        bot.reply_to(message, answer)
    except Exception as e:
        bot.reply_to(message, f"Rasm xatoligi: {e}")

# --- WEBHOOK O'RNATISH ---
def setup_webhook():
    render_url = os.environ.get("RENDER_EXTERNAL_URL")
    if render_url:
        webhook_url = f"{render_url}/{TELEGRAM_TOKEN}"
        bot.remove_webhook()
        bot.set_webhook(url=webhook_url)
        print(f"Webhook: {webhook_url}")

with app.app_context():
    setup_webhook()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
