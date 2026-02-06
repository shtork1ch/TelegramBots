from aiogram.types import ReplyKeyboardMarkup, KeyboardButton



start_button = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Добавить задачу"), KeyboardButton(text="Добавить напоминание")],
        [KeyboardButton(text="Удалить задачу"),KeyboardButton(text="Удалить напоминание")],
        [KeyboardButton(text="Список задач"), KeyboardButton(text="Список напоминаний")]
    ],resize_keyboard=True)