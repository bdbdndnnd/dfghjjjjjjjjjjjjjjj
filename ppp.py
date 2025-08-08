import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, CallbackContext
)

API_TOKEN = os.getenv("API_TOKEN")
GROUP_CHAT_ID = os.getenv("GROUP_CHAT_ID")
PORT = int(os.getenv("PORT", "8000"))

# HTTP сервер для Render, чтобы не было ошибок с портом
class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_http_server():
    server = HTTPServer(("0.0.0.0", PORT), SimpleHTTPRequestHandler)
    print(f"HTTP server running on port {PORT}")
    server.serve_forever()

# Обработчики бота
def start(update: Update, context: CallbackContext):
    keyboard = [[InlineKeyboardButton("✅ Согласна", callback_data="agree")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text(
        "Привет! Если вы ищете работу без вложений — нажмите «✅ Согласна».",
        reply_markup=reply_markup
    )

def button_click(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()
    if query.data == "agree":
        text = (
            "💼 Описание работы:\n\n"
            "1️⃣ Вы находите заказчика, который нуждается в отзывах.\n"
            "2️⃣ Вы публикуете заказы в нашем канале, который мы вам предоставляем.\n"
            "3️⃣ Клиенты пишут вам, и вы объясняете им, как правильно написать отзыв.\n"
            "4️⃣ Вы самостоятельно назначаете цену за отзыв.\n\n"
            "💰 Например:\n"
            "• Заказчик платит 100 ₽ за отзыв.\n"
            "• Вы платите исполнителю 50 ₽.\n"
            "• Остальное — ваша прибыль.\n"
            "• При этом 15% с каждого выполненного отзыва вы отдаёте нам как комиссию.\n\n"
            "🔔 Комиссия начисляется только с реально выполненных и подтверждённых отзывов.\n\n"
            "📌 Если вы не можете найти заказчиков, мы пришлём бесплатный пример, где можно брать отзывы бесплатно.\n\n"
            "📌 *Все ссылки:*\n\n"
            "👥 Чат работников: [ссылка](https://t.me/+Z3K-xYr6Cxo4YjJi)\n"
            "📢 Канал заказов: [Stellary2](https://t.me/Stellary2)\n"
            "📲 Связь с менеджером: [@mashi_kss](https://t.me/mashi_kss)"
        )
        query.message.reply_text(text, parse_mode="Markdown")

def forward_to_group(update: Update, context: CallbackContext):
    if update.message and update.message.text:
        user = update.message.from_user
        username = user.username if user.username else user.id
        try:
            context.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=f"Новая заявка от @{username}:\n{update.message.text}"
            )
        except Exception as e:
            print(f"Ошибка при пересылке заявки: {e}")

def main():
    # Запускаем HTTP сервер в отдельном потоке
    Thread(target=run_http_server, daemon=True).start()

    # Запускаем бота на polling
    updater = Updater(API_TOKEN)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(button_click))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, forward_to_group))

    print("Bot started polling")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
