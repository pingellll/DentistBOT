import telebot
from telebot import types
from table_parse import *
from UserClass import *

# Токен вашего бота
TOKEN = '7116960867:AAFfHg4W_nqeB980ON60tqcCQf-WZH2uA9Y'
RECORD_FILE = "patient_records.txt"
EXPERT_ID = '739758783'
QUESTIONS_FILE = "questions.txt"

# Создание объекта бота
bot = telebot.TeleBot(TOKEN)

# Фейковые данные для дат и времени айаафф
dates = dict()
users = dict()
portfolios = ["Профессиональная гигиена", "Фторирование", "Отбеливание", "Лечение кариеса", "Художественная реставрация", "Удаление", "Прицельный снимок", "Коронка/накладка/винир exam", "ИмплантантOsstem",
             "Имплантант Any ridge", "Коронка на имплантант цирконий", "Лечение и пломбировка одного канала", "Build up", "Элайнеры"]

# Главное меню
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton('Услуги'), types.KeyboardButton('Записаться'))
    markup.row(types.KeyboardButton('Связаться'), types.KeyboardButton('Портфолио'))
    markup.row(types.KeyboardButton('Система лояльности'), types.KeyboardButton('Мои записи'))
    bot.send_message(message.chat.id, "Выберите пункт меню:", reply_markup=markup)

# Обработка кнопки "Услуги" в главном меню
@bot.message_handler(func=lambda message: message.text == 'Услуги')
def menu_options(message):
    PHOTO_FILE = open('pricelist.png', 'rb')
    bot.send_photo(message.chat.id, PHOTO_FILE)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton('Задать вопрос'), types.KeyboardButton('Записаться'))
    markup.row(types.KeyboardButton('Назад'))
    bot.send_message(message.chat.id, "Выберите действие:", reply_markup=markup)

# Обработка кнопки "Назад" в меню "Услуги"
@bot.message_handler(func=lambda message: message.text == 'Назад')
def back_to_main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton('Услуги'), types.KeyboardButton('Записаться'))
    markup.row(types.KeyboardButton('Связаться'), types.KeyboardButton('Портфолио'))
    markup.row(types.KeyboardButton('Система лояльности'), types.KeyboardButton('Мои записи'))
    bot.send_message(message.chat.id, "Выберите пункт меню:", reply_markup=markup)

# Обработка кнопки "Записаться" в главном меню
@bot.message_handler(func=lambda message: message.text == 'Записаться')
def make_appointment_main_menu(message):
    global users
    users[message.from_user.id] = UserClass(message.from_user.id, message.from_user.username)
    show_dates(message.chat.id)

# Обработка кнопки "Связаться" в главном меню
@bot.message_handler(func=lambda message: message.text == 'Связаться')
def contact_us_main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("Я передумал"))  # TODO: Придумайте норм название для этой команды

    bot.send_message(message.chat.id, "Напиши вопрос", reply_markup=markup)

    bot.register_next_step_handler(message, send_question)

# Обработка кнопки "Портфолио" в главном меню
@bot.message_handler(func=lambda message: message.text == 'Портфолио')
def portfolio_main_menu(message):
    show_portfolio(message.chat.id)

# Обработка кнопки "Система лояльности" в главном меню
@bot.message_handler(func=lambda message: message.text == 'Система лояльности')
def loyaly_main_menu(message):
    bot.send_message(message.chat.id, "В разработке")
    start(message)


#Отображение записей пользователя
@bot.message_handler(func=lambda message: message.text == 'Мои записи')
def show_records(message):
    user_records = search_recordings(RECORD_FILE, message.from_user.id)

    if not user_records:
        bot.send_message(message.chat.id, "Похоже, у тебя нет записей...")

    else:
        for record in user_records:
            bot.send_message(message.chat.id, record)

    start(message)

# Обработка кнопки "Связаться" в меню "Услуги"
@bot.message_handler(func=lambda message: message.text == 'Задать вопрос', content_types=['text'])
def contact_us_services_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("Я передумал"))  # TODO: Придумайте норм название для этой команды

    bot.send_message(message.chat.id, "Напиши вопрос", reply_markup=markup)

    bot.register_next_step_handler(message, send_question_us)

# Обработка кнопки "Записаться" в меню "Услуги"
@bot.message_handler(func=lambda message: message.text == 'Записаться', content_types=['text'])
def make_appointment_services_menu(message):
    global users
    users[message.from_user.id] = UserClass(message.from_user.id, message.from_user.username)

    show_dates(message.chat.id)

# Отображение доступных дат
def show_dates(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    global dates
    dates = run_operation(OPERATION_SEARCH)

    for date in dates.keys():
        markup.row(types.KeyboardButton(date))
    markup.row(types.KeyboardButton('Назад'))
    bot.send_message(chat_id, "Выберите дату:", reply_markup=markup)

# Обработка выбора даты и отображение доступного времени
@bot.message_handler(func=lambda message: message.text in dates.keys())
def show_times(message):
    global dates, users
    users[message.from_user.id].date = message.text
    date = message.text
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for time in dates[date]:
        markup.row(types.KeyboardButton(time))
    markup.row(types.KeyboardButton('Назад в меню даты'))
    bot.send_message(message.chat.id, "Выберите время:", reply_markup=markup)

# Обработка кнопки "Назад в меню даты" в меню "Записаться"
@bot.message_handler(func=lambda message: message.text == 'Назад в меню даты')
def back_to_date(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for d in dates.keys():
        markup.row(types.KeyboardButton(d))
    markup.row(types.KeyboardButton('Назад'))
    bot.send_message(message.chat.id, "Выберите дату:", reply_markup=markup)


def check_active_user(message):
    try:
        if message.text in dates[users[message.from_user.id].date]:
            return True
    except:
        return False

# Обработка выбора времени и запрос данных для записи
@bot.message_handler(func=lambda message: check_active_user(message))
def request_info(message):

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("Хотя давайте в другой день"))

    global dates, users
    users[message.from_user.id].time = message.text
    date = users[message.from_user.id].date
    time = message.text
    if run_operation(OPERATION_CLOSE, str(date) + DELIMITER + str(time), GREEN):
        bot.send_message(message.chat.id, "Введите ваше ФИО:", reply_markup=markup)
        bot.register_next_step_handler(message, process_info)
    else:
        bot.send_message(message.chat.id, "Выбранное время уже занято, выберите другое.")


# Завершение записи
def end_booking(message, phone):
    global users
    users[message.from_user.id].phone = phone

    result = run_operation(OPERATION_CLOSE, str(users[message.from_user.id].date) + DELIMITER
                  + str(users[message.from_user.id].time))
    if result == 1:
        users[message.from_user.id].record(RECORD_FILE)

        bot.send_message(message.chat.id, "Запись успешно принята!", reply_markup=types.ReplyKeyboardRemove())
        start(message)  # Возвращение в главное меню
    else:
        bot.send_message(message.chat.id, "Ой... Кажется, что-то пошло не так. Попробуйте записаться чуть позже")
        start(message)


# Функция для обработки номера телефона
def process_phone(message):
    # TODO: краш на кривых данных

    phone = message.text

    '''Подгоняем кривой номер под правильный формат (+7 и 10 цифр)'''
    if phone[0] == '8' and len(phone) == 11:
        phone = "+7" + phone[1::]
        end_booking(message, phone)
    elif len(phone) == 10:
        phone = "+7" + phone
        end_booking(message, phone)
    elif phone[0:2] == "+7" and len(phone) == 12:
        end_booking(message, phone)
    else:
        bot.send_message(message.chat.id, "Как как? Извините, не расслышал)", reply_markup=types.ReplyKeyboardRemove())
        bot.register_next_step_handler(message, process_phone)


def no_lastname(message):
    global users
    users[message.from_user.id].fname = message.text
    bot.send_message(message.chat.id, "Еще чуть-чуть... Введите свой номер телефона (начиная с +7):",
                     reply_markup=types.ReplyKeyboardRemove())
    bot.register_next_step_handler(message, process_phone)


# Функция для обработки введенной информации (ФИО)
def process_info(message):
    # TODO: краш на кривых данных

    if message.text == "Хотя давайте в другой день":
        show_dates(message.chat.id)

    elif message.text == "У меня нет отчества":
        bot.send_message(message.chat.id, "Хорошо, хорошо... Тогда давайте только имя и фамилию", reply_markup=types.ReplyKeyboardRemove())

        bot.register_next_step_handler(message, no_lastname)

    else:
        global users
        try:
            fname, mname, lname = message.text.split()
            users[message.from_user.id].fname = fname
            users[message.from_user.id].mname = mname
            users[message.from_user.id].lname = lname

            bot.send_message(message.chat.id, "Еще чуть-чуть... Введите свой номер телефона (начиная с +7):",
                             reply_markup=types.ReplyKeyboardRemove())
            bot.register_next_step_handler(message, process_phone)

        except ValueError:

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.row(types.KeyboardButton("У меня нет отчества"))

            bot.send_message(message.chat.id, "Как как? Извините, не расслышал)", reply_markup=markup)
            bot.register_next_step_handler(message, process_info)


# Отправка вопроса специалисту
def send_question(message):
    question = message.text
    if question == "Я передумал":
        print("question amended")
        start(message)

    else:
        print("question accepted")
        ask_msg = bot.send_message(EXPERT_ID, f"Вопрос от пользователя"
                                    f" {message.from_user.first_name}: {question}")

        with open(QUESTIONS_FILE, "a") as f:
            f.write(" ".join([str(message.chat.id), message.from_user.first_name,
                              str(message.message_id), str(ask_msg.message_id), message.text]) + DELIMITER)


        bot.send_message(message.chat.id, "Вопрос отправлен, жди ответ")
        start(message)


def send_question_us(message):
    if message.text == "Я передумал":
        menu_options(message)
    else:
        send_question(message)

def check_answer(message):
    print("checking answer")
    if str(message.from_user.id) == EXPERT_ID:
        print("expert answers")
        replied_id = message.reply_to_message.id
        with open(QUESTIONS_FILE) as f:
            text = f.read().split(DELIMITER)
            for line in text:
                if line.split()[3] == str(replied_id):
                    return line
    return -1


# Ответ специалиста
# TODO: Какое-то гавно написал тут...
@bot.message_handler(func=lambda message: check_answer(message) != -1)
def give_answer(message):
    user_id, usr_fname, msg_id, exp_msg_id, *msg = check_answer(message).split()
    print(user_id, usr_fname, msg_id, exp_msg_id, msg)
    if user_id != EXPERT_ID:
        print("sending answer to user")
        bot.send_message(user_id, f"Ответ на твой вопрос:\n" + " ".join(msg) +
                         "\n Уже здесь! Вот он:\n" + message.text)

    else:
        bot.send_message(user_id, "Специалист ответил на вопрос")
    start(message)  # Возвращение в главное меню

#Обработка кнопки Портфолио в главном меню
@bot.message_handler(func=lambda message: message.text in portfolios)
def show_portfolio(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for portfolio in portfolios:
        markup.row(types.KeyboardButton(portfolio))
    markup.row(types.KeyboardButton('Назад'))
    bot.send_message(chat_id, "Выберите услугу:", reply_markup=markup)


# Запуск бота
bot.polling()