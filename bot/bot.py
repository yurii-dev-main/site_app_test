import random
import json
import telebot
import os
from dotenv import load_dotenv
from telebot import types

load_dotenv()

USERS_DATA_FILE = os.getenv("USERS_DATA_FILE")
if not USERS_DATA_FILE:
    raise RuntimeError(
        "❌ Не знайдено USERS_DATA_FILE! Перевір, що файл .env існує в папці проєкту "
        "і містить рядок виду: USERS_DATA_FILE=users_data.json"
    )

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError(
        "❌ Не знайдено BOT_TOKEN! Перевір, що файл .env існує в папці проєкту "
        "і містить рядок виду: BOT_TOKEN=твій_токен"
    )
    
MINIAPP_URL = os.getenv("MINIAPP_URL")
if not MINIAPP_URL:
    raise RuntimeError(
        "❌ Не знайдено MINIAPP_URL! Перевір, що файл .env існує в папці проєкту "
        "і містить рядок виду: MINIAPP_URL=https://твій_сайт.com"
    )

def mask_token(token: str) -> str:
    if len(token) <= 8:
        return "***"
    return f"{token[:4]}...{token[-4:]}"

def load_users_data():
    try:
        with open(USERS_DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_users_data(users_data):
    with open(USERS_DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(users_data, file, ensure_ascii=False, indent=2)


users_data = load_users_data()
bot = telebot.TeleBot(BOT_TOKEN)


QUEST_TASKS = [
    {
        "title": "Загублений артефакт",
        "description": "Знайди стародавній артефакт, захований у лісі.",
        "reward": "Отримай 50 золотих",
    },
    {
        "title": "Допомога мандрівнику",
        "description": "Знайди мандрівника біля дороги та допоможи йому дістатися міста.",
        "reward": "Отримай 30 золотих і зілля здоров'я",
    },
    {
        "title": "Таємниця старої вежі",
        "description": "Досліди стару вежу та розгадай загадку на її верхньому поверсі.",
        "reward": "Отримай 40 золотих",
    },
    {
        "title": "Лісові припаси",
        "description": "Збери п'ять цілющих трав на галявині.",
        "reward": "Отримай 20 золотих і зілля здоров'я",
    },
]


def get_or_create_user(users_data, message):
    user_id = str(message.from_user.id)
    if user_id not in users_data:
        users_data[user_id] = {
            "first_name": message.from_user.first_name,
            "state": "idle",
            "completed_quests": 0,
            "current_quest": None,
            "inventory": [],
        }
    return users_data[user_id]


@bot.message_handler(commands=["app"])
def handle_app(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    web_app = types.WebAppInfo(url=MINIAPP_URL)
    button = types.KeyboardButton(text="Відкрити екран асистента 🗺️", web_app=web_app)
    markup.add(button)
    bot.send_message(
        message.chat.id,
        "Тисни кнопку нижче, щоб відкрити свій персональний екран провідника:",
        reply_markup=markup
    )

@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(message):
    try:
        payload = json.loads(message.web_app_data.data)
    except json.JSONDecodeError:
        bot.send_message(message.chat.id, "Не вдалося прочитати дані з Mini App. Спробуй ще раз.")
        return

    if not isinstance(payload, dict):
        bot.send_message(message.chat.id, "Отримано некоректні дані з Mini App.")
        return

    record = get_or_create_user(users_data, message)
    if payload.get("type") == "quest":
        task = payload.get("task", "")
        if isinstance(task, dict):
            current_quest = task.copy()
            task_name = str(current_quest.get("title") or "Квест")
        else:
            task_name = str(task or "Квест")
            current_quest = {}
        current_quest["title"] = task_name
        record["current_quest"] = current_quest
        record["state"] = "waiting_for_report"
        text = (
            f"📱 Завдання з Mini App прийнято!\n«{task_name}»\n\n"
            "Надішли повідомлення зі звітом, коли виконаєш квест."
        )
    elif payload.get("type") == "inventory":
        items = payload.get("items", [])
        if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
            bot.send_message(message.chat.id, "Отримано некоректний список предметів із Mini App.")
            return
        for item in items:
            if item not in record["inventory"]:
                record["inventory"].append(item)
        items_list = "\n".join(f"- {item}" for item in record["inventory"])
        if not items_list:
            items_list = "поки порожньо"
        text = f"🎒 Твій наплічник оновлено даними з екрана:\n{items_list}"
    else:
        text = "Отримано невідомі дані з веб-додатка."

    save_users_data(users_data)
    bot.send_message(message.chat.id, text)

GUIDE_REPLIES = [
    "Привіт",
    "Скоро початок завдання, готуйся",
    "Ще не знаю що сказати",
    "Ти все зможеш",
]


HELP_TEXT = (
    "📜 Команди провідника:\n"
    "/start - почати пригоди\n"
    "/app - відкрити екран Mini App\n"
    "/quest - отримати квест і надіслати звіт для його зарахування\n"
    "/progress - переглянути прогрес і наплічник\n"
    "/inventory або /bag - переглянути предмети в наплічнику\n"
    "/help - показати цю довідку"
)

@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["inventory", "bag"])
def handle_inventory(message):
    record = get_or_create_user(users_data, message)
    inventory = record.get("inventory", [])
    if inventory:
        items_text = "\n".join(f"- {item}" for item in inventory)
        text = f"🎒 Наплічник {record['first_name']}:\n{items_text}"
    else:
        text = "🎒 Наплічник поки порожній."
    save_users_data(users_data)
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["start"])
def handle_start(message):
    record = get_or_create_user(users_data, message)
    text = (
        f"Вітаю у світі пригод, {record['first_name']}! 🗺️\n"
        "Я твій особистий провідник у цьому квесті.\n"
        "Напиши /help, щоб подивитися мої можливості."
    )
    save_users_data(users_data)
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    record = get_or_create_user(users_data, message)
    quest = random.choice(QUEST_TASKS)
    record["current_quest"] = quest
    record["state"] = "waiting_for_report"
    save_users_data(users_data)
    text = (
        f"🎯 Твоє завдання: {quest['title']}\n"
        f"{quest['description']}\n\n"
        f"Нагорода: {quest['reward']}\n\n"
        "Надішли повідомлення зі звітом, коли виконаєш квест."
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    record = get_or_create_user(users_data, message)
    if record["inventory"]:
        items_str = "\n".join(f"- {item}" for item in record["inventory"])
    else:
        items_str = "поки порожньо"

    text = (
        f"📊 Прогрес мандрівника {record['first_name']}:\n"
        f"🏆 Виконано квестів: {record['completed_quests']}\n"
        f"🎒 Наплічник:\n{items_str}"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    record = get_or_create_user(users_data, message)
    if record["state"] == "waiting_for_report" and record["current_quest"]:
        quest_title = record["current_quest"]["title"]
        record["completed_quests"] += 1
        record["current_quest"] = None
        record["state"] = "idle"
        save_users_data(users_data)
        bot.send_message(
            message.chat.id,
            f"✅ Звіт прийнято! Квест «{quest_title}» зараховано.",
        )
    else:
        reply = random.choice(GUIDE_REPLIES)
        bot.send_message(message.chat.id, reply)

if __name__ == "__main__":
    print(f"Бот запускається, токен: {mask_token(BOT_TOKEN)}")
    bot.polling()