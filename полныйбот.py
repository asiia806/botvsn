import telebot
import sqlite3
from telebot import types
import requests
import hashlib
import os
from telebot.types import  InlineKeyboardMarkup, InlineKeyboardButton
import random
from currency_converter import CurrencyConverter
token = ""
bot = telebot.TeleBot(token)

conn = sqlite3.connect('planner_hse.db', check_same_thread=False)
cursor = conn.cursor()
try:
    query = 'CREATE TABLE "planner" ("ID" INTEGER UNIQUE, "user_id" INTEGER, "plan" TEXT, PRIMARY KEY ("ID"))'
    cursor.execute(query)
    conn.commit()
except:
    pass
finally:
    cursor.close()
    conn.close()

def show_main_menu(message):
    welcome_text = "Главное меню! Выберите функцию:"
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton('/todo')
    btn2 = types.KeyboardButton('/weather')
    btn3 = types.KeyboardButton('/help')
    btn4 = types.KeyboardButton('/file')
    btn5 = types.KeyboardButton('/game')
    btn6 = types.KeyboardButton('/convertator')
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6)
    bot.send_message(message.chat.id, welcome_text, reply_markup=keyboard)
@bot.message_handler(commands=['start'])
def start_command(message):
    welcome_text = "Привет! Это многофункциональный бот, выбери функцию которая тебе нужна!"

    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton('/todo')
    btn2 = types.KeyboardButton('/weather')
    btn3 = types.KeyboardButton('/help')
    btn4=types.KeyboardButton('/file')
    btn5 = types.KeyboardButton('/game')
    btn6 = types.KeyboardButton('/convertator')
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6)

    bot.send_message(message.chat.id, welcome_text, reply_markup=keyboard)
@bot.message_handler(commands=['help'])
def help_com(message):
    help_text=(f"Это функция помощи! Обращайтесь к ней, когда хотите узнать подробнее про команды!\n"
               f"/todo - функция, которая помогает составить список дел и редактировать его \n"
                f"/weather - функция, которая позволяет узнать погоду в любом городе! только напиши его название! \n"
                f"/file - функция, которая помогает узнать основную информацию о файле \n"
                f"/game - функция для игры в Орел и Решка, которая также ведет статистику\n"
               f"/convertator -функция, которая конвертирует валюты по нынешнему курсу!")
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    bot.send_message(message.chat.id, help_text, reply_markup=keyboard)
@bot.message_handler(commands=['todo'])
def todo_com(message, text="Выберите действие"):
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    itembtn1 = types.KeyboardButton('Добавить дело в список')
    itembtn2 = types.KeyboardButton('Показать список дел')
    itembtn3 = types.KeyboardButton('Удалить дело из списка')
    itembtn4 = types.KeyboardButton("Удалить все дела из списка")
    itembtn5 = types.KeyboardButton('Другое')
    itembtn6 = types.KeyboardButton('Пока все!')
    itembtn7 = types.KeyboardButton('Вернуться в главное меню')
    keyboard.add(itembtn1, itembtn2)
    keyboard.add(itembtn3, itembtn4, itembtn5, itembtn6, itembtn7 )

    msg = bot.send_message(message.from_user.id,
                           text=text,
                           reply_markup=keyboard )

    bot.register_next_step_handler(msg, callback_worker)


def add_plan(msg):
    with sqlite3.connect('planner_hse.db') as con:
        cursor = con.cursor()
        cursor.execute('INSERT INTO planner (user_id, plan) VALUES (?, ?)',
                       (msg.from_user.id, msg.text))
        con.commit()
    bot.send_message(msg.chat.id, 'Запомню :-)')
    todo_com(msg, "Чем еще могу помочь?")

def get_plans_string(tasks):
    tasks_str = []
    for val in list(enumerate(tasks)): # val=(0, (дело1))
        tasks_str.append(str(val[0] + 1) + ') ' + val[1][0] + '\n')
    return ''.join(tasks_str)

def show_plans(msg):
    with sqlite3.connect('planner_hse.db') as con:
        cursor = con.cursor()
        cursor.execute('SELECT plan FROM planner WHERE user_id=={}'.format(msg.from_user.id))
        tasks = cursor.fetchall()
        if tasks:
            tasks_text = get_plans_string(tasks)
            bot.send_message(msg.chat.id, tasks_text)
        else:
            bot.send_message(msg.chat.id, 'Здесь пусто. Можно отдыхать :-)')
        todo_com(msg, "Чем еще могу помочь?")

def delete_one_plan(msg):
    markup = types.ReplyKeyboardMarkup(row_width=2)
    with sqlite3.connect('planner_hse.db') as con:
        cursor = con.cursor()
        cursor.execute(f'SELECT plan FROM planner WHERE user_id=={msg.from_user.id}')
        tasks = cursor.fetchall()

        for value in tasks:
            markup.add(types.KeyboardButton(value[0]))
        msg = bot.send_message(msg.from_user.id,
                               text = "Выбери одно дело из списка",
                               reply_markup=markup)
        bot.register_next_step_handler(msg, delete_one_plan_)

def delete_one_plan_(msg):
    with sqlite3.connect('planner_hse.db') as con:
        cursor = con.cursor()
        cursor.execute('DELETE FROM planner WHERE user_id==? AND plan==?', (msg.from_user.id, msg.text))
        con.commit()
    bot.send_message(msg.chat.id, 'Ура, минус одна задача!')
    todo_com(msg, "Чем еще могу помочь?")

def delete_all_plans(msg):
    with sqlite3.connect('planner_hse.db') as con:
        cursor = con.cursor()
        cursor.execute('DELETE FROM planner WHERE user_id=={}'.format(msg.from_user.id))
        con.commit()
    bot.send_message(msg.chat.id, 'Удалены все дела. Хорошего отдыха!')
    todo_com(msg, "Чем еще могу помочь?")

def other(call):
    bot.send_message(call.chat.id, 'Раздел "Другое" в разработке')

def callback_worker(call):
    if call.text == "Вернуться в главное меню":
        show_main_menu(call)
        return
    elif call.text == "Добавить дело в список":
        msg = bot.send_message(call.chat.id, 'Давайте добавим дело! Напишите его в чат')
        bot.register_next_step_handler(msg, add_plan)

    elif call.text == "Показать список дел":
        try:
            show_plans(call)
        except Exception:
            bot.send_message(call.chat.id, 'Здесь пусто. Можно отдыхать :-)')
            todo_com(call, "Чем еще могу помочь?")

    elif call.text == "Удалить дело из списка":
        try:
            delete_one_plan(call)
        except Exception :
            bot.send_message(call.chat.id, 'Здесь пусто. Можно отдыхать :-)')
            todo_com(call, "Чем еще могу помочь?")

    elif call.text == "Удалить все дела из списка":
        try:
            delete_all_plans(call)
        except Exception :
            bot.send_message(call.chat.id, 'Здесь пусто. Можно отдыхать :-)')
            todo_com(call, "Чем еще могу помочь?")

    elif call.text == "Другое":
        other(call)
        todo_com(call, "Чем еще могу помочь?")

    elif call.text == "Пока все!":
        bot.send_message(call.chat.id, 'Хорошего дня! Когда захотите продолжнить нажмите на команду "/todo"')
        show_main_menu(call)

@bot.message_handler(commands=['weather'])
def weather_command(message):
    msg = bot.send_message(message.chat.id, 'Напишите название города:')
    bot.register_next_step_handler(msg, get_weather)
def get_weather(message):
    city = message.text
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&lang=ru&appid=79d1ca96933b0328e1c7e3e7a26cb347"
        weather_data=requests.get(url).json()

        temperature = weather_data["main"]["temp"]
        temperature_feels=weather_data["main"]["feels_like"]
        wind_speed = weather_data["wind"]["speed"]
        cloud_cover = weather_data["weather"][0]["description"]
        humidity = weather_data["main"]["humidity"]

        weather_text=(f"Погода в городе {city} :\n"
                      f"Температура воздуха: {temperature}C\n"
                             f"Ощущается как: {temperature_feels}C\n"
                             f"Ветер: {wind_speed}km/h\n"
                             f"Облачность: {cloud_cover}\n"
                             f"Влажность: {humidity}%")
        bot.send_message(message.chat.id, weather_text)
        show_main_menu(message)
    except KeyError:
        bot.send_message(message.chat.id, f"К сожалению, город : {city} не был найден, попробуйте другое название")

@bot.message_handler(commands=['file'])
def file_inf(message):
    msg = bot.send_message(message.chat.id, 'Отправьте файл для обработки')
    bot.register_next_step_handler(msg, handle_file)
def handle_file(message):
    try:
        if message.document:
            file_info = bot.get_file(message.document.file_id)
            file_name = message.document.file_name or "document"
            file_size = message.document.file_size
        elif message.photo:
            file_info = bot.get_file(message.photo[-1].file_id)
            file_name = "photo.jpg"
            file_size = message.photo[-1].file_size
        elif message.video:
            file_info = bot.get_file(message.video.file_id)
            file_name = message.video.file_name or "video"
            file_size = message.video.file_size
        elif message.audio:
            file_info = bot.get_file(message.audio.file_id)
            file_name = message.audio.file_name or "audio"
            file_size = message.audio.file_size
        else:
            bot.send_message(message.chat.id, " Неподдерживаемый тип файла")
            return

        bot.send_message(message.chat.id, " Обрабатываю файл...")

        os.makedirs("temp_files", exist_ok=True)
        temp_path = f"temp_files/{file_info.file_id}_{file_name}"

        downloaded_file = bot.download_file(file_info.file_path)
        with open(temp_path, 'wb') as new_file:
            new_file.write(downloaded_file)
        with open(temp_path, 'rb') as f:
            file_content = f.read()
            file_hash = hashlib.sha256(file_content).hexdigest()

        if file_size < 1024:
            size_str = f"{file_size} байт"
        elif file_size < 1024 * 1024:
            size_str = f"{file_size / 1024:.2f} КБ"
        else:
            size_str = f"{file_size / (1024 * 1024):.2f} МБ"



        bot.send_message(message.chat.id, " Информация о файле:\n\n"
            f" Имя: {file_name}\n"
            f" Размер: {size_str} ({file_size} байт)\n"
            f" SHA-256: {file_hash}")

        os.remove(temp_path)

    except Exception :
        bot.send_message(message.chat.id, f" Ошибка при обработке файла")
    show_main_menu(message)

stats={"Орел" : 0, "Решка": 0}
@bot.message_handler(commands= ["game"])
def start_bot(message):
  markup = InlineKeyboardMarkup()
  markup.add(InlineKeyboardButton("делай", callback_data="flip"))
  markup.add(InlineKeyboardButton("статистика", callback_data="stata"))
  bot.send_message(message.chat.id, "Подбрось монетку. Орел, решка?", reply_markup=markup)
@bot.callback_query_handler(func= lambda call: call.data== "flip")
def flip(call):
  res = random.choice(['Орел', 'Решка'])
  stats[res] +=1
  bot.edit_message_text(chat_id = call.message.chat.id,
                        message_id= call.message.message_id,
                        text=res)
  show_main_menu(call.message)
@bot.callback_query_handler(func= lambda call: call.data== "stata")
def stata(call):
  bot.edit_message_text(chat_id = call.message.chat.id,
                        message_id= call.message.message_id,
                        text=str(stats.items()))

  show_main_menu(call.message)
currency = CurrencyConverter()
amount=0


@bot.message_handler(commands=["convertator"])
def start(message):
    bot.send_message(message.chat.id, "Введите сумму")
    bot.register_next_step_handler(message, summa)


def summa(message):
    global amount

    if message.text.startswith('/'):
        bot.process_new_messages([message])
        return

    try:
        amount = int(message.text.strip())
    except ValueError:
        bot.send_message(message.chat.id, "Неверный формат, введите сумму")
        bot.register_next_step_handler(message, summa)
        return

    if amount > 0:
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn1 = types.InlineKeyboardButton("USD/EUR", callback_data="usd/eur")
        btn2 = types.InlineKeyboardButton("EUR/USD", callback_data="eur/usd")
        btn3 = types.InlineKeyboardButton("USD/GBP", callback_data="usd/gbp")
        btn4 = types.InlineKeyboardButton("USD/RUB", callback_data="usd/rub")
        btn5 = types.InlineKeyboardButton("EUR/RUB", callback_data="eur/rub")
        btn6 = types.InlineKeyboardButton("Другое значение", callback_data="else")
        markup.add(btn1, btn2, btn3, btn4, btn5, btn6)
        bot.send_message(message.chat.id, "Выберите пару валют", reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "Число должно быть больше 0")
        bot.register_next_step_handler(message, summa)


@bot.callback_query_handler(
    func=lambda call: call.data in ["usd/eur", "eur/usd", "usd/gbp", "usd/rub", "eur/rub", "else"])
def callback(call):
    if call.data != "else":
        values = call.data.upper().split("/")

        res = convert_currency(amount, values[0], values[1])
        if res is not None:
            bot.send_message(call.message.chat.id, f" {amount} {values[0]} = {round(res, 2)} {values[1]}")
            show_main_menu(call.message)
        else:
            bot.send_message(call.message.chat.id , "Ошибка конвертации")
            show_main_menu(call.message)
    else:
        bot.send_message(call.message.chat.id, "Введите пару значений через слэш (например: USD/RUB)")
        bot.register_next_step_handler(call.message, my_currency)


def my_currency(message):
    global amount

    if message.text.startswith('/'):
        bot.process_new_messages([message])
        return

    try:
        values = message.text.upper().split("/")

        if len(values) != 2:
            bot.send_message(message.chat.id, "Неверный формат. Введите пару через слэш (например: USD/RUB)")
            bot.register_next_step_handler(message, my_currency)
            return

        res = convert_currency(amount, values[0], values[1])
        if res is not None:
            bot.send_message(message.chat.id , f" {amount} {values[0]} = {round(res, 2)} {values[1]}")
            show_main_menu(message)
        else:
            bot.send_message(message.chat.id, "Ошибка конвертации. Валюта не найдена.")
            bot.register_next_step_handler(message, my_currency)
    except Exception as e:
        bot.send_message(message.chat.id, "Что-то не так. Введите пару заново:")
        bot.register_next_step_handler(message, my_currency)


def convert_currency(amount, from_currency, to_currency):
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        response = requests.get(url)
        data = response.json()

        if to_currency in data['rates']:
            rate = data['rates'][to_currency]
            return amount * rate
        else:
            return None
    except:
        return None

bot.polling(none_stop=True)
