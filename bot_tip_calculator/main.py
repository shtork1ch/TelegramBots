import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
import sqlite3
from aiogram.fsm.state import State,StatesGroup
import os
from dotenv import load_dotenv

# Создаю класс UserStep
class UserStep(StatesGroup):
    users_amount = State() # сумма пользователя
    tip_percentage = State() # процент чаевых которые может оставить пользователь

class TipCalculator:
    def __init__(self,token):
        self.bot = Bot(token=token)
        self.dp = Dispatcher() # принимаю от пользователя сообщение

        #Обрабатываю сообщение
        self.Handlers()

        # Заношу все данные в базу данных
        self.init_DataBase()
    def init_DataBase(self):
        self.conn = sqlite3.connect('TipsHistory.db')
        self.cur = self.conn.cursor()
        self.cur.execute("""CREATE TABLE IF NOT EXISTS calculator(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            percentage INTEGER NOT NULL,
            tips REAL,
            total REAL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP    
        )""")
        self.conn.commit()

    def Handlers(self):
        # Команда start
        @self.dp.message(CommandStart())
        async def start_calculator(message: Message):
            await message.answer("👋 Привет! Я бот для расчёта чаевых.\n"
                "Используй команды:\n"
                "/calculate - рассчитать чаевые\n"
                "/history - история расчётов\n"
                "/help - помощь")
        @self.dp.message(Command("help"))
        async def help_for_users(message: Message):
            await message.answer( "📋 Помощь по боту:\n\n"
                "1. /calculate - начать расчёт\n"
                "2. Введите сумму счёта (например: 1500)\n"
                "3. Выберите процент чаевых (10, 15, 20)\n"
                "4. Получите результат!\n\n"
                "Пример: Счёт 1000 руб + 15% чаевых = 1150 руб")
        @self.dp.message(Command("calculate"))
        async def calculate_user(message: Message,state: FSMContext):
            await message.answer("💵Введите сумму счета (в рублях)")
            await state.set_state(UserStep.users_amount)
        @self.dp.message(UserStep.users_amount)
        async def calculate_tips(message: Message,state: FSMContext):
            """Обрабатываю сумму счета"""
            try:
                amount = float(message.text)
                if amount <= 0:
                    await message.answer("❌ Сумма должна быть больше 0! (например: 1500):")
                    return
                await state.update_data(amount=amount) # сохраняем в состоянии
                # Делаем кнопку чаевых
                tips_button = ReplyKeyboardMarkup(keyboard=[
                    [KeyboardButton(text="5%")],
                    [KeyboardButton(text="10%")],
                    [KeyboardButton(text="15%")],
                    [KeyboardButton(text="20%")],
                    [KeyboardButton(text="Другой процент")]
                ], resize_keyboard=True, one_time_keyboard=True)
                await message.answer(f"✅Сумма {amount} руб\n"
                                     "Выберите процент чаевых",reply_markup=tips_button)
                await state.set_state(UserStep.tip_percentage)
            except ValueError:
                await message.answer("❌ Пожалуйста, введите число (например: 1500):")
        @self.dp.message(UserStep.tip_percentage)
        async def calculate_tips(message: Message,state: FSMContext):
            try:
                # Берем сумму из состояния
                data = await state.get_data()
                amount = data['amount']
                percentage_text = message.text
                if percentage_text == "Другой процент":
                    await message.answer("Введите свой процент (например: 18 или 18%):",reply_markup=ReplyKeyboardRemove())
                    return
                percentage = float(percentage_text.replace('%','').strip())
                if percentage > 100 or percentage < 0:
                    await message.answer("❌ Процент должен быть от 0 до 100. Попробуйте снова:")
                    return

                tip = amount * percentage / 100 # Чаевые
                total = amount + tip # вся сумма
                result_message = (
                    f"🧮 Результат расчёта:\n\n"
                    f"💵 Сумма счёта: {amount:.2f} руб\n"
                    f"💸 Чаевые ({percentage}%): {tip:.2f} руб\n"
                    f"💰 Итого к оплате: {total:.2f} руб\n\n"
                    f"💡 Совет: {self.get_tip_advice(percentage)}"
                )
                await message.answer(result_message,reply_markup=ReplyKeyboardRemove())

                # Записываю в историю
                self.save_calculation(message.from_user.id, amount, percentage,tip,total)

                await state.clear()

            except ValueError:
                await message.answer("❌ Пожалуйста, введите процент (например: 15 или 15%):")
        @self.dp.message(Command('history'))
        async def history_for_users(message: Message):
            history = self.get_user_history(message.from_user.id)
            if not history:
                await message.answer("📭 У вас ещё нет истории расчётов.")
                return
            history_text = "📊 Ваша история расчётов:\n\n"
            stats = self.get_user_statistics(message.from_user.id)
            for i, (amount, percentage, tip, total, created_at) in enumerate(history[-5:],1):
                history_text += (
                    f"{i}. {created_at}\n"
                    f"   Сумма: {amount} руб | {percentage}% | Чаевые: {tip:.2f} руб | Итого: {total:.2f} руб\n\n"
                )
            if stats:
                history_text += f"📈 Всего расчётов: {stats['total']}\n"
                history_text += f"💸 Всего чаевых: {stats['total_tips']:.2f} руб\n"
                history_text += f"💰 Всего оплачено: {stats['total_amount']:.2f} руб"
            await message.answer(history_text)

    def get_tip_advice(self,percentage):
        if percentage < 10:
            return "Можно добавить ещё немного для хорошего обслуживания 😊"
        elif 10 <= percentage <= 15:
            return "Стандартный размер чаевых, всё в порядке 👍"
        elif 16 <= percentage <= 20:
            return "Отличные чаевые! Официант будет рад 🎉"
        else:
            return "Очень щедро! Вы сделали чей-то день лучше 🌟"
    def save_calculation(self,user_id,amount,percentage,tips,total):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO calculator (user_id, amount, percentage, tips, total) VALUES (?, ?, ?, ?, ?)",(user_id,amount,percentage,tips,total))
        self.conn.commit()
        print("✅ Записано в историю!")

    def get_user_history(self,user_id,limit=5):
        cur = self.conn.cursor()
        cur.execute("SELECT amount, percentage, tips, total, created_at FROM calculator WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",(user_id,limit))
        return cur.fetchall()

    def get_user_statistics(self,user_id):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*), SUM(amount), SUM(tips) FROM calculator WHERE user_id = ?",(user_id,))
        total, total_amount, total_tips = cur.fetchone()
        if total:
            return {"total":total, "total_amount":total_amount or 0, "total_tips":total_tips or 0}
        return None

    async def run(self):
        print("🤖 Бот-калькулятор чаевых запущен!")
        print("📊 База данных: tips_history.db")
        print("🚀 Используйте Ctrl+C для остановки")
        try:
            await self.dp.start_polling(self.bot)
        finally:
            await self.bot.session.close()
            self.conn.close()


if __name__ == '__main__':
    # Загружаю токен из файла
    try:
        load_dotenv()
        TOKEN = os.getenv("TOKEN")
        # Если токена нет
        if TOKEN is None:
            print("❌ Ошибка: Токен бота не найден!")
            print("Создайте файл .env с содержимым:")
            print("TOKEN=ваш_токен_от_BotFather")
        else:
            bot = TipCalculator(TOKEN)
            asyncio.run(bot.run())
    except Exception as e:
        print("Exit")


