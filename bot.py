import telebot
from config import *
from logic import *

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(
        message.chat.id,
        "Привет! 🌍\n"
        "Я бот, который показывает города на карте.\n"
        "Напиши /help для списка команд."
    )


@bot.message_handler(commands=['help'])
def handle_help(message):
    bot.send_message(
        message.chat.id,
        "📌 *Доступные команды:*\n\n"
        "/show_city <город> — показать город на карте\n"
        "/remember_city <город> — сохранить город\n"
        "/show_my_cities — показать все сохранённые города\n"
        "/help — список команд\n",
        parse_mode="Markdown"
    )


# ---------------------- Показ одного города --------------------------
@bot.message_handler(commands=['show_city'])
def handle_show_city(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❗ Пример: /show_city Paris")
        return

    city_name = parts[1]

    city = manager.get_city(city_name)
    if not city:
        bot.send_message(message.chat.id, "❌ Такого города нет в базе!")
        return

    # city = ("Paris", 48.85, 2.35)
    filename = create_graph([city])

    bot.send_document(message.chat.id, open(filename, "rb"))


# ---------------------- Сохранение города ----------------------------
@bot.message_handler(commands=['remember_city'])
def handle_remember_city(message):
    user_id = message.chat.id
    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        bot.send_message(message.chat.id, "❗ Пример: /remember_city Paris")
        return

    city_name = parts[1]

    if manager.add_city(user_id, city_name):
        bot.send_message(message.chat.id, f'✨ Город *{city_name}* сохранён!', parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, '❌ Такого города нет! Пиши на английском.')


# ---------------------- Отрисовка сохранённых ------------------------
@bot.message_handler(commands=['show_my_cities'])
def handle_show_visited_cities(message):
    user_id = message.chat.id
    cities = manager.select_cities(user_id)

    if not cities:
        bot.send_message(message.chat.id, "😔 У тебя нет сохранённых городов.")
        return

    # cities = [("Paris", lat, lon), ("Almaty", lat, lon)...]
    filename = create_graph(cities)

    bot.send_message(message.chat.id, "🗺 Вот карта твоих сохранённых городов:")
    bot.send_document(message.chat.id, open(filename, "rb"))


# ---------------------- RUN ------------------------
if __name__ == "__main__":
    manager = DB_Map(DATABASE)   # подключение к БД
    bot.polling()
