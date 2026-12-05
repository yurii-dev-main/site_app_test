import random
import telebot
from config import BOT_TOKEN
import json
bot = telebot.TeleBot(BOT_TOKEN)
from telebot import types

MINIAPP_URL = "https://yurii-dev-main.github.io/site_app_test/"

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
        bot.send_message(message.from_user.id, "Не вдалося прочитати дані квесту. Спробуй ще раз.")
        return

    if payload.get("type") == "quest":

        task = payload.get("task", {})
        if isinstance(task, dict):
            task_details = (
                f"«{task.get('title', 'Квест')}»\n"
                f"{task.get('description', '')}\n\n"
                f"Нагорода: {task.get('reward', 'не вказана')}"
            )
        else:
            task_details = str(task)

        text = (
        f"🎯 Провідник отримав твоє завдання з Mini App!\n\n"

        f"Твій квест:\n{task_details}\n\n"

        f"Гарної подорожі, мандрівнику!"

        )

    else:

        text = "Отримано невідомі дані з веб-додатка."

    bot.send_message(message.from_user.id, text)

GUIDE_REPLIES = [
    "Привіт",
    "Скоро початок завдання, готуйся",
    "Ще не знаю що сказати",
    "Ти все зможеш",
]


HELP_TEXT = (

"📜 Що вміє твій провідник:\n"

"/start - познайомитися з провідником\n"

"/help - показати цю довідку\n"

"/media_gide - рекомендації роботи з медіа"

"Або просто напиши мені будь-яке повідомлення!"

)

@bot.message_handler(commands=["inventory", "bag"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_name = message.from_user.first_name
    text = (

f"Вітаю у світі пригод, {user_name}! 🗺️\n"

"Я твій особистий провідник у цьому квесті.\n"

"Напиши /help, щоб подивитися мої можливості."

)
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    reply = random.choice(GUIDE_REPLIES)
    bot.send_message(message.chat.id, reply)

if __name__ == "__main__":
    print("Bot is running...")
    bot.polling()