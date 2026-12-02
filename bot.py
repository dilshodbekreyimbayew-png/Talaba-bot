import os
import telebot
from flask import Flask, request
from groq import Groq
import base64
import io
from PIL import Image

# --- SOZLAMALAR ---
TELEGRAM_TOKEN = "9217281526:AAECUvgG3w-c8JNvA9qSRuDt_sNzdhgdwuk"
GROQ_API_KEY = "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"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_API_KEY)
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

def get_ai_response(prompt, image=None):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    
    if image:
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        messages[-1]["content"] = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}}
        ]
    
    try:
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct", # Eng yangi model
            messages=messages,
            temperature=0.7,
            max_tokens=1024
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"AI xatosi: {e}"

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sun'iy intellekt botiman. Savol bering yoki rasm tashlang!")

@bot.message_handler(content_types=['text'])
def handle_text(message):
    bot.send_chat_action(message.chat.id, 'typing')
    answer = get_ai_response(message.text)
    bot.reply_to(message, answer)

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    bot.send_chat_action(message.chat.id, 'typing')
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        image = Image.open(io.BytesIO(downloaded_file))
        
        prompt = "Bu rasmda nima bor? Batafsil tushuntirib ber."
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
