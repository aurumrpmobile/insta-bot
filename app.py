from flask import Flask, request
import requests
import openai
import os

app = Flask(__name__)

# Загружаем ключи из Render
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

openai.api_key = OPENAI_API_KEY


# Отправка сообщения обратно в Instagram
def send_message(user_id, text):
    url = f"https://graph.facebook.com/v20.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": user_id},
        "message": {"text": text}
    }
    requests.post(url, json=payload)


# Отправляем текст в ChatGPT
def ask_chatgpt(prompt):
    response = openai.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


# Проверка вебхука Meta
@app.route('/', methods=['GET'])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge
    return "Verification failed", 403


# Основной обработчик
@app.route('/', methods=['POST'])
def webhook():
    data = request.get_json()

    try:
        messaging = data["entry"][0]["messaging"][0]
        sender = messaging["sender"]["id"]

        if "message" in messaging and "text" in messaging["message"]:
            user_text = messaging["message"]["text"]

            # AI ответ
            answer = ask_chatgpt(user_text)

            # Отправка ответа
            send_message(sender, answer)

    except Exception as e:
        print("ERROR:", e)

    return "OK", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
