import asyncio

from aiogram import Router, F
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram.filters import Command, CommandStart
from datetime import datetime, date
import sqlite3

from buttons import start_button
from FSM import AddTask, DelTask, AddReminder, DelReminder

router = Router()
@router.message(CommandStart())
async def command_start(message: Message):
    create_data_base()
    await message.answer(text=(
        f"👋 <b>Привет, {message.from_user.first_name}!</b>\n\n"
        
        f"🎯 <b>Я бот-помощник для задач и напоминаний!</b>\n\n"
        
        "📝 <b>Что я умею:</b>\n"
        "• Создавать задачи и напоминания\n"
        "• Напоминать о важных делах вовремя\n"
        "• Хранить твой список задач\n\n"
        
        "🚀 <b>Начни прямо сейчас!</b>\n"
        "Выбери действие из меню ниже или используй команды:\n"
        "• /help - справка по командам\n"
        "• /start - главное меню\n\n"
        
        "💡 <i>Не забывай про команду</i> <b>/help</b> <i>если что-то непонятно!</i>"
    ),
    reply_markup=start_button,
    parse_mode="HTML"
)


@router.message(Command('help'))
async def command_help(message: Message):
    await message.answer(
        text=(
            "📋 <b>КОМАНДЫ БОТА</b> 📋\n\n"

            "✨ <i>Основной функционал доступен через меню под строкой ввода!</i>\n\n"

            "🛠️ <b>Альтернативные команды:</b>\n\n"

            "📝 <b>Работа с задачами:</b>\n"
            "• /add_task — добавить новую задачу\n"
            "• /del_task — удалить задачу\n"
            "• /list_task — список всех задач\n\n"

            "⏰ <b>Работа с напоминаниями:</b>\n"
            "• /add_reminder — добавить напоминание\n"
            "• /del_reminder — удалить напоминание\n"
            "• /list_reminder — список напоминаний\n\n"

            "💡 <i>Выбирайте удобный способ работы — меню или команды!</i>"
        ),
        parse_mode="HTML")


# ---------------- Задачи начало ----------------------
@router.message(F.text.lower() == 'добавить задачу')
@router.message(Command("add_task"))
async def command_add_task(message: Message, state: FSMContext):
    #print("add_task")
    await message.answer("Напишите задачу, которую хотите добавить\n\n"
                         "Если передумали - напишите /exit")

    await state.set_state(AddTask.task)

@router.message(AddTask.task)
async def add_task(message: Message,state: FSMContext):
    if message.text == "/exit":
        await message.answer("✅Вы передумали добавлять")
        await state.clear()
        return
    task = message.text
    conn = sqlite3.connect('TaskAndReminder.db')
    cursor = conn.cursor()
    cursor.execute('''INSERT INTO task(user_id, task) VALUES (?, ?)''', (message.from_user.id, task))
    await message.answer("Задача успешно добавлена🎯")
    await state.clear()
    conn.commit()
    conn.close()


@router.message(F.text.lower() == 'удалить задачу')
@router.message(Command("del_task"))
async def command_add_task(message: Message, state: FSMContext):
    conn = sqlite3.connect('TaskAndReminder.db')
    cursor = conn.cursor()
    tasks = cursor.execute('''SELECT * FROM task WHERE user_id = ? ORDER BY date ASC''', (message.from_user.id,)).fetchall()
    if len(tasks) == 0:
        await message.answer("❌Вы не можете удалить задачу, так как вы еще не добавили не одной задачи!❌")
        return
    text = "🎯*УДАЛЕНИЕ НАПОМИНАНИЙ*🗑\n\n"
    for task in tasks:
        text += f"{task[0]}. Задача: *{task[2]}*. Добавлена: *{task[3]}*\n"
    await message.answer(text, parse_mode="Markdown")
    await message.answer("Напишите номер задачи которую надо удалить. ТОЛЬКО номер!\n\n"
                         "Если передумали удалять, введите /exit")
    conn.close()
    await state.set_state(DelTask.task)

@router.message(DelTask.task)
async def del_task(message: Message, state: FSMContext):
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    if message.text == "/exit":
        await message.answer("✅Вы передумали удалять")
        conn.close()
        await state.clear()
        return
    if not message.text.isdigit():
        await message.answer("❌Можно ввести только номер!")
        return
    value = int(message.text)
    if cur.execute("""SELECT COUNT(*) FROM task WHERE user_id = ? AND id = ?""", (message.from_user.id,value)).fetchone()[0] == 0:
        await message.answer("❌Задачи под таким номером нет!")
        conn.close()
        await state.clear()
        return
    else:
        cur.execute("""DELETE FROM task WHERE user_id = ? AND id = ?""", (message.from_user.id,value))
        await message.answer("Удаление задачи прошло успешно!🗑")
        await state.clear()
        conn.commit()
        conn.close()


@router.message(F.text.lower() == 'список задач')
@router.message(Command("list_task"))
async def command_add_task(message: Message):

    conn = sqlite3.connect('TaskAndReminder.db')
    cursor = conn.cursor()
    tasks = cursor.execute('''SELECT * FROM task WHERE user_id = ? ORDER BY date ASC''', (message.from_user.id,)).fetchall()
    if len(tasks) == 0:
        await message.answer("❌Вы не добавили ни одной задачи!❌")
        return
    text = "🎯*ЗАДАЧИ*🎯\n\n"
    for task in tasks:
        text += f"{task[0]}. Задача: *{task[2]}*. Добавлена: *{task[3]}*\n"
    await message.answer(text, parse_mode="Markdown")
    conn.close()

# ---------------- Задачи конец ----------------------

@router.message(F.text.lower() == 'добавить напоминание')
@router.message(Command("add_reminder"))
async def add_time(message: Message, state: FSMContext):
    await message.answer("⏰Введите время для напоминания. Пример ввода: 16:29 или 01:12, или 00:00\n\n"
                         "Если передумали вводить напоминание, то напишите /exit")
    await state.set_state(AddReminder.time)


@router.message(AddReminder.time)
async def add_date(message: Message, state: FSMContext):
    if message.text == "/exit":
        await message.answer("✅Вы передумали добавлять напоминание")
        await state.clear()
        return
    if len(message.text) == 5 and message.text[2] == ":" and (message.text[:2].isdigit() and message.text[3:].isdigit()):
        if 0 <= int(message.text[:2]) <= 23 and 0 <= int(message.text[3:]) <= 59:
            await state.update_data(time=message.text)
            await message.answer("Введите дату. Если напоминание на сегодня, то введите команду /now. Дата: гггг-мм-дд\n\n"
                                 "Если передумали вводить напоминание, то напишите /exit")
            await state.set_state(AddReminder.date)
        else:
            await message.answer(f"❌Ваш ввод неверный. Вы превысили диапазоны!\n"
                                 f"Первые две цифры от 0 до 23\n"
                                 f"Вторые две цифры от 0 до 59\n")
            return
    else:
        await message.answer(f"❌Ваш ввод неверный. Правильные примеры: 16:34, 12:56, 01:19, 00:23")
        return
@router.message(AddReminder.date)
async def add_reminder(message: Message, state: FSMContext):
    if message.text == "/exit":
        await message.answer("✅Вы передумали добавлять напоминание")
        await state.clear()
        return
    today = str(date.today())
    time_today = str(datetime.now().strftime("%H:%M"))
    data = await state.get_data()
    user_time = str(data['time'])
    if message.text == "/now":
        if int(user_time[:2]) > int(time_today[:2]) or  (int(user_time[:2]) == int(time_today[:2]) and int(user_time[3:]) >= int(time_today[3:])):
            await message.answer(f"📅Вы ввели сегодняшнюю дату: {date.today()}")
            await state.update_data(date=date.today())
            await message.answer("Введите напоминание")
            await state.set_state(AddReminder.reminder)
        else:
            await message.answer(f"❌Нельзя использовать команду /now, потому что указанное время уже прошло\n\n"
                                 "Введите другую дату: гггг-мм-дд ")
            return

    elif len(message.text) != 10:
        await message.answer(f"❌Ваш ввод неверный. Правильно: гггг-мм-дд (Например: 2007-03-06)")
        return
    elif len(message.text) == 10:
        date_user = message.text
        if date_user[:4].isdigit() and date_user[4] == "-" and date_user[5:7].isdigit() and date_user[7] == "-" and date_user[8:10].isdigit():
            if int(date_user[:4]) > int(today[:4]): # год больше
                await state.update_data(date=message.text)
                await message.answer("Ого так долго!"
                                     f"\n Дата {date_user} добавлена!📅")
                await message.answer("Введите напоминание")
                await state.set_state(AddReminder.reminder)

            elif int(date_user[:4]) == int(today[:4]) and int(date_user[5:7]) > int(today[5:7]): # если года одинаковые, то месяц должен быть больше
                await state.update_data(date=message.text)
                await message.answer("Придется немного подождать!"
                                    f"\n Дата {date_user} добавлена!📅")
                await message.answer("Введите напоминание")
                await state.set_state(AddReminder.reminder)

            elif int(date_user[:4]) == int(today[:4]) and int(date_user[5:7]) == int(today[5:7]) and int(date_user[8:10]) >= int(today[8:10]):
                await state.update_data(date=message.text)
                await message.answer("Это напоминание придет быстро!"
                                     f"\n Дата {date_user} добавлена!📅")
                await message.answer("Введите напоминание")
                await state.set_state(AddReminder.reminder)

            else:
                await message.answer("❌Вы ввели дату, которая уже прошла!")
                return

        else:
            await message.answer("❌ваш ввод неверный! Правильно: гггг-мм-дд (Например: 2007-03-06)" )

@router.message(AddReminder.reminder)
async def add_reminder(message: Message, state: FSMContext):
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    data = await state.get_data() # получаю время и дату
    await message.answer(f"⚡Ваше напоминание: {message.text} Дата: {data['date']} Время: {data['time']}⚡")
    cur.execute("""INSERT INTO reminder(user_id, chat_id, reminder, date, time) VALUES (?, ?, ?, ?, ?)""",
                (message.from_user.id,message.chat.id, message.text, data['date'], data['time']))
    conn.commit()
    conn.close()
    await state.clear()

@router.message(F.text.lower() == 'удалить напоминание')
@router.message(Command("del_reminder"))
async def del_reminder(message: Message, state: FSMContext):
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    reminders = cur.execute("""SELECT * FROM reminder WHERE user_id = ?""", (message.from_user.id,)).fetchall()
    if len(reminders) == 0:
        await message.answer("❌Вы не можете удалить напоминание, так как вы еще не добавили не одно напоминание!❌")
        conn.close()
        return
    text = "🗑*УДАЛЕНИЕ НАПОМИНАНИЙ*📋"
    for reminder in reminders:
        text += f"{reminder[0]}. Напоминание: {reminder[2]} Дата: {reminder[3]}, Время: {reminder[4]}\n"
    text += ("\nВыберите напоминание которое надо удалить. Введите только номер напоминания.\n"
             "\nЕсли передумали удалять, введите команду /exit")
    await message.answer(text, parse_mode="Markdown")
    conn.close()
    await state.set_state(DelReminder.index)

@router.message(DelReminder.index)
async def del_reminder(message: Message, state: FSMContext):
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    if message.text == "/exit":
        await message.answer("Вы передумали удалять")
        conn.close()
        await state.clear()
        return
    if not message.text.isdigit():
        await message.answer("❌Можно ввести только номер!")
        return
    value = int(message.text)
    if cur.execute("""SELECT COUNT(*) FROM reminder WHERE user_id = ? and id = ?""", (message.from_user.id,value)).fetchall()[0] == 0:
        await message.answer("❌Напоминания под таким номером нет!")
        return

    cur.execute("""DELETE FROM reminder WHERE user_id = ? AND id = ?""", (message.from_user.id,value))
    await message.answer("Удаление задачи прошло успешно!🗑")
    conn.commit()
    conn.close()
    await state.clear()

@router.message(F.text.lower() == 'список напоминаний')
@router.message(Command("list_reminder"))
async def list_reminder(message: Message):
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    reminders = cur.execute("""SELECT * FROM reminder WHERE user_id = ?""", (message.from_user.id,)).fetchall()
    if len(reminders) == 0:
        await message.answer("❌Вы не добавили ни одного напоминания!❌")
        conn.close()
        return
    text = "📋*НАПОМИНАНИЯ*📋\n\n"
    for reminder in reminders:
        text += f"{reminder[0]}. Напоминание: {reminder[3]} Дата: {reminder[4]}, Время: {reminder[5]}\n"
    await message.answer(text, parse_mode="Markdown")


# Вспомогательные функции
def create_data_base():
    conn = sqlite3.connect('TaskAndReminder.db')
    cur = conn.cursor()
    # Для задач пользователей
    cur.execute('''CREATE TABLE IF NOT EXISTS task(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                task TEXT NOT NULL,
                date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    )''')
    # Для напоминаний пользователей
    cur.execute('''CREATE TABLE IF NOT EXISTS reminder(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                reminder TEXT NOT NULL,
                date VARCHAR(10) NOT NULL,
                time VARCHAR(5) NOT NULL
    )''')
    conn.commit()
    conn.close()
    print("База данных загружена!✅")



