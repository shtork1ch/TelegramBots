from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
import os
from dotenv import load_dotenv
import sqlite3
import asyncio
import random
from datetime import datetime
from typing import Dict

ADMIN = [] # вставьте свой id

class Users(StatesGroup):
    user_id = State()
class Stat(StatesGroup):
    user_id = State()

class GuessTheNumber:
    def __init__(self,token:str):
        self.bot = Bot(token=token)
        self.dp = Dispatcher()

        # ------------- Время игры ------------
        #self.start_game = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        #self.end_game = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # ------------- Конец ------------

        # ------------- Для игры ------------
        #self.min_num = random.randint(1, 200)
        #self.max_num = random.randint(self.min_num + 10, self.min_num + 200)
        #self.secret_num = random.randint(self.min_num, self.max_num)
        #self.attempts = 0
        #self.total_attempts = (self.max_num - self.min_num) // 15
        # ------------- Конец ------------
        self.user_games: Dict[int, dict] = {}  # Добавили это
        self.handlers()
        self.init_data_base()


    def init_data_base(self):
        self.conn = sqlite3.connect('ActiveGames.db')
        self.cur = self.conn.cursor()
        self.cur.execute('''CREATE TABLE IF NOT EXISTS games(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            status TEXT,
            Active TEXT,
            secret INTEGER NOT NULL,
            atte TEXT,
            start_game TEXT,
            end_game TEXT
            )''')
        self.cur.execute('''CREATE TABLE IF NOT EXISTS stats(
                    user_id INTEGER NOT NULL,
                    total INTEGER NOT NULL DEFAULT 0,
                    wins INTEGER NOT NULL DEFAULT 0,
                    losses INTEGER NOT NULL DEFAULT 0,
                    record INTEGER NOT NULL DEFAULT 0,
                    total_attempts INTEGER NOT NULL DEFAULT 0
                    )''')
        self.conn.commit()
        print("✅ База данных запущена!")

    def create_new_game(self,user_id:int):
        """Создает новую игру для конкретного пользователя"""
        min_num = random.randint(1, 200)
        max_num = random.randint(min_num + 10, min_num + 200)
        secret_num = random.randint(min_num, max_num)
        total_attempts = (max_num - min_num) // 15

        self.user_games[user_id] = {
            'min_num': min_num,
            'max_num': max_num,
            'secret_num': secret_num,
            'attempts': 0,
            'total_attempts': total_attempts,
            'start_game': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'end_game': ""
        }
        return self.user_games[user_id]

    def get_user_game(self, user_id: int):
        """Получает игру пользователя или создает новую"""
        if user_id not in self.user_games:
            return None
        return self.user_games[user_id]


    def handlers(self):
        @self.dp.message(CommandStart())
        async def start_cmd(message: Message):
            await message.delete()
            self.set_user_stat(message.from_user.id) # создаю таблицу для игрока
            await message.answer(f"""🎮 *Добро пожаловать в игру "Угадай число"!*

*Привет, {message.from_user.first_name} {message.from_user.last_name}* 👋

🎯 *Я бот, который загадывает число!*
✨ *Вот как это работает:*

1️⃣ *Я загадываю случайное число*
2️⃣ *Ты пытаешься его отгадать*
3️⃣ *Я даю подсказки после каждой попытки*

🔍 *Мои подсказки:*
   📉 Если моё число *меньше* твоего варианта - скажу *"Моё число меньше!"*
   📈 Если моё число *больше* твоего варианта - скажу *"Моё число больше!"*
   🎉 Если ты *угадал* - скажу *"Ты угадал моё число! Поздравляю!"* 🥳

🚀 *Чтобы начать игру, нажми кнопку* *"Загадать число"**или введите* /game

💡 *Совет:* Попробуйте стратегию *"бинарного поиска"* - начинайте с середины диапазона!

❓ *Нужна помощь?* - /help
❌ *Выйти из игры* - /exit считается за поражение и добавляются все попытки, который вам отвели на угадывание числа

*Удачи в игре!* 🍀""",parse_mode="Markdown")

        @self.dp.message(Command('help'))
        async def help_cmd(message: Message):
            await message.delete()
            await message.answer("""
        🎮 *Помощь по игре "Угадай число"*

        📖 *Основные команды:*
        /start - Начало работы с ботом
        /game - Начать новую игру
        /help - Показать это сообщение
        /exit - Выйти из текущей игры
        /stat - Показать статистику
        /history - Показать историю последних 8 игр 🆕
        
        📊 *Команда /history показывает:*
• Последние 8 ваших игр
• Дата и время каждой игры
• Загаданное число
• Количество попыток
• Результат (победа/проигрыш)

        🎯 *Как играть:*
        1. Нажмите *"Загадать число"**или введите* /game
        2. Я загадываю число
        3. Вы отправляете свой вариант числа
        4. Я даю подсказку:
           • 📈 *"Моё число больше"* - если загаданное число больше вашего
           • 📉 *"Моё число меньше"* - если загаданное число меньше вашего
        5. Продолжайте, пока не угадаете!

        💡 *Стратегии игры:*
        • *Метод половинного деления* - начинайте с середины диапазона
        • *Учитывайте подсказки* - сужайте диапазон после каждого ответа
        • *Запоминайте границы* - чтобы не повторять варианты

        ⚠️ *Важно:*
        • Вводите только целые числа в случайном диапазоне!
        • Игра продолжается, пока число не будет угадано
        • Можно выйти из игры командой /exit
        • Одна игра - один пользователь

        📞 *Если возникли проблемы:*
        • Убедитесь, что вводите числа, а не текст
        • Проверьте, начали ли вы игру командой /game
        • Если бот не отвечает - отправьте /start
        • История пуста? Сыграйте несколько игр! 🆕

        🎉 *Удачи в игре!*
            """,parse_mode="Markdown")

        @self.dp.message(Command('stat'))
        async def stat_cmd(message: Message):
            await message.delete()
            statistics = self.get_stat(message.from_user.id)
            text_statistics = f"""
            📊 <b>СТАТИСТИКА ИГРОКА</b>

            ┌─────────────────────────────┐
            │        📈 ОБЩАЯ             │
            ├─────────────────────────────┤
            │  🎮 Всего игр:   <code>{statistics[0][0]}</code> │
            │  🏆 Побед:       <code>{statistics[0][1]}</code> │
            │  💔 Поражений:   <code>{statistics[0][2]}</code> │
            │  🎯 Попыток:     <code>{statistics[0][4]}</code> │
            └─────────────────────────────┘

            ┌─────────────────────────────┐
            │        🏅 ДОСТИЖЕНИЯ        │
            ├─────────────────────────────┤
            │  ⭐ Рекорд:      <code>{statistics[0][3]}</code> │
            │  📊 Win Rate:    <code>{round(statistics[0][1] / statistics[0][0] * 100,2) if statistics[0][0] > 0 else 0}%</code> │
            │  🎯 Ср. попыток: <code>{round(statistics[0][4] / statistics[0][0],2) if statistics[0][0] > 0 else 0}</code> │
            └─────────────────────────────┘
            """
            await message.answer(text_statistics, parse_mode="html")

        @self.dp.message(Command('history'))
        async def history_cmd(message: Message):
            await message.delete()
            status_game = self.cur.execute("""SELECT COUNT(Active) FROM games WHERE user_id = ? and Active = ? """, (message.from_user.id,"true")).fetchone()[0]
            if status_game == 0: # если нет активных игр, то можно смотреть свою историю игр
                history = self.get_history(message.from_user.id)
                if not history:
                    await message.answer("📊У вас еще нет истории игр")
                    return
                else:
                    index = 1
                    history_text = ""
                    for item in history:
                        if item[0] == 'win':
                            history_text += (f"{index}. 🏆Победа🏆 Число: {item[1]} Попыток: {item[2]}\n"
                                             f"Начал игру: {item[3]}\n"
                                             f"Завершил игру: {item[4]}\n"
                                             f"------------------------------------------------------------\n")
                        else:
                            history_text += (f"{index}. 💔Поражение💔 Число: {item[1]} Попыток: {item[2]}\n"
                                             f"Начал игру: {item[3]}\n"
                                             f"Завершил игру: {item[4]}\n"
                                             f"------------------------------------------------------------\n")
                        index += 1
                    await message.answer(history_text)
            else:
                await message.answer("❌ Прежде чем смотреть историю завершите игру!")
        @self.dp.message(Command('admin'))
        async def admin_room(message: Message):
            if message.from_user.id in ADMIN:
                markup = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Показать id игроков",callback_data="id"), InlineKeyboardButton(text="Показать историю игроков",callback_data="UsersHistory")],
                    [InlineKeyboardButton(text="Показать статистику игрока",callback_data="Database_on_id")]
                ])
                await message.answer("👑Вы администратор. "
                                     "Выберите действие",reply_markup=markup)

            else:
                await message.answer("❌Извините, у вас нет прав для этой команды!")

        @self.dp.callback_query(F.data == "id")
        async def id_callback(callback: CallbackQuery):
            index = 1
            users_id = self.cur.execute("""SELECT user_id FROM stats""").fetchall()
            text_statistics = ""
            for id in users_id:
                text_statistics += f"{index}. id{id[0]}"
                if id[0] in ADMIN:
                    text_statistics += " - администратор👑\n"
                else:
                    text_statistics += "\n"
                index += 1
            await callback.message.answer(text_statistics)

        @self.dp.callback_query(F.data == "UsersHistory")
        async def users_history_callback(callback: CallbackQuery, state: FSMContext):
            await state.set_state(Users.user_id)
            await callback.message.answer("Введите id игрока (только цифры)")


        @self.dp.message(Users.user_id)
        async def users_callback(message: Message, state: FSMContext):
            user_id = message.text.replace("id", "").strip()
            user_history = self.cur.execute("""SELECT status, secret, atte, start_game, end_game FROM games WHERE user_id = ? ORDER BY end_game DESC LIMIT 8""",(user_id,)).fetchall()

            if len(user_history) == 0:
                await message.answer("У пользователя нет истории...")
                return
            else:
                index = 1
                text_id = f"История игрока id: {user_id}\n"
                for item in user_history:

                    if item[0] == 'win':
                        text_id += (f"{index}. 🏆Победа🏆 Число: {item[1]} Попыток: {item[2]}\n"
                                             f"Начал игру: {item[3]}\n"
                                             f"Завершил игру: {item[4]}\n"
                                             f"------------------------------------------------------------\n")
                    else:
                        text_id += (f"{index}. 💔Поражение💔 Число: {item[1]} Попыток: {item[2]}\n"
                                             f"Начал игру: {item[3]}\n"
                                             f"Завершил игру: {item[4]}\n"
                                             f"------------------------------------------------------------\n")
                    index += 1
                await message.answer(text_id)
            await state.clear()


        @self.dp.callback_query(F.data == "Database_on_id")
        async def database_on_id_callback(callback: CallbackQuery, state: FSMContext):
            await state.set_state(Stat.user_id)
            await callback.message.answer("Введите id игрока (только цифры)")

        @self.dp.message(Stat.user_id)
        async def users_callback(message: Message, state: FSMContext):
            user_id = message.text.replace("id", "").strip()
            user_history = self.cur.execute("""SELECT * FROM stats WHERE user_id = ?""",(user_id,)).fetchall()[0]
            text_statistics = f"""
                        📊 <b>СТАТИСТИКА ИГРОКА id{user_id}</b>

                        ┌─────────────────────────────┐
                        │        📈 ОБЩАЯ             │
                        ├─────────────────────────────┤
                        │  🎮 Всего игр:   <code>{user_history[1]}</code> │
                        │  🏆 Побед:       <code>{user_history[2]}</code> │
                        │  💔 Поражений:   <code>{user_history[3]}</code> │
                        │  🎯 Попыток:     <code>{user_history[5]}</code> │
                        └─────────────────────────────┘

                        ┌─────────────────────────────┐
                        │        🏅 ДОСТИЖЕНИЯ        │
                        ├─────────────────────────────┤
                        │  ⭐ Рекорд:      <code>{user_history[4]}</code> │
                        │  📊 Win Rate:    <code>{round(user_history[2] / user_history[1] * 100, 2) if user_history[1] > 0 else 0}%</code> │
                        │  🎯 Ср. попыток: <code>{round(user_history[5] / user_history[1], 2) if user_history[1] > 0 else 0}</code> │
                        └─────────────────────────────┘
                        """
            await message.answer(text_statistics, parse_mode="html")
            await state.clear()

        @self.dp.message(Command('game'))
        async def game_cmd(message: Message):
            user_id = message.from_user.id
            self.cur.execute('''SELECT COUNT(Active) FROM games WHERE user_id = ? and Active = ?''', (message.from_user.id,"true"))
            active_game = self.cur.fetchone()[0]
            if active_game == 0: # активных игр нет
                # Получаем игру пользователя
                game_data = self.create_new_game(user_id)

                self.cur.execute("INSERT INTO games(user_id, active,secret,start_game) VALUES(?,?,?,?)",
                                 (user_id,'true',game_data['secret_num'], game_data['start_game']))
                self.cur.execute("UPDATE stats SET total = total + 1 WHERE user_id = ?",(message.from_user.id,))
                await message.answer("✅ Вы начали новую *игру*!\n\n"
                                     f"Начинайте вводить числа в диапазоне от {game_data['min_num']} до {game_data['max_num']}.\n"
                                     f"У вас есть {game_data['total_attempts']} попыток",parse_mode="Markdown")
            else: # если есть активная игра
                await message.answer("❌ Вы не можете начать *игру*, так как уже находитесь в *игре*!",parse_mode="Markdown")
                return
            self.conn.commit()
        @self.dp.message()
        async def guess_cmd(message: Message):
            user_id = message.from_user.id
            active_game = self.cur.execute("""SELECT COUNT(Active) FROM games WHERE user_id = ? and Active = ?""",(user_id,"true")).fetchone()[0]
            game_data = self.get_user_game(user_id)
            if active_game == 0:
                await message.answer(f"❌ Вы не начали *игру*, введите команду /game!", parse_mode="Markdown")
                return
            # Получаем игру пользователя

            if message.text == "/exit" and active_game != 0:
                game_data['end_game'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # записываю конец игры
                await message.answer(f"✅ Вы завершили игру командой /exit!\n"
                                     f"Мое число было: {game_data['secret_num']}", parse_mode="Markdown")
                self.cur.execute("""UPDATE games SET Active = ?,atte = ?, end_game = ? WHERE user_id = ? and Active = ?""",
                                 ("false",game_data['total_attempts'], game_data['end_game'],user_id,"true"))
                self.cur.execute("UPDATE stats SET losses = losses + 1, total_attempts = total_attempts + ? WHERE user_id = ?",
                                 (game_data['total_attempts'],user_id))
                self.conn.commit()
                return
            try:
                value = int(message.text)
                if value < game_data['min_num'] or value > game_data['max_num']:
                    await message.answer(f"❌ Можно вводить целые *числа* в диапазоне от {game_data['min_num']} до {game_data['max_num']}!", parse_mode="Markdown")
                elif value < game_data['secret_num']:
                    game_data['attempts'] += 1
                    await message.answer(f"Мое число больше!⬆️ У тебя осталось {game_data['total_attempts']-game_data['attempts']} попыток")
                elif value > game_data['secret_num']:
                    game_data['attempts'] += 1
                    await message.answer(f"Мое число меньше!⬇️ У тебя осталось {game_data['total_attempts']-game_data['attempts']} попыток")

                elif value == game_data['secret_num']:
                    game_data['attempts'] += 1
                    game_data['end_game'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # записываю конец игры
                    self.cur.execute("""UPDATE games SET Active = ?, Status = ?, atte = ?, end_game = ? WHERE user_id = ? and Active = ?""",
                                     ("false","win",str(game_data['attempts']), game_data['end_game'],user_id,"true"))
                    self.cur.execute("UPDATE stats SET wins = wins + 1, total_attempts = total_attempts + ? WHERE user_id = ?", (game_data['attempts'], message.from_user.id))
                    await message.answer(f"Ты угадал мое число c *{game_data['attempts']}* попытки!🏆🥇\n"
                                         "✅Игра завершилась!", parse_mode="Markdown")
                    if self.get_stat(message.from_user.id)[0][3] > game_data['attempts'] or self.get_stat(message.from_user.id)[0][3] == 0:
                        await message.answer("У тебя новый рекорд! Поздравляю!")
                        self.cur.execute(
                            "UPDATE stats SET record = ? WHERE user_id = ?",
                            (game_data['attempts'],user_id))
                    self.conn.commit()
                    # Удаляю игру
                    if user_id in self.user_games:
                        del self.user_games[user_id]
                    return

                if game_data['total_attempts']-game_data['attempts'] <= 0:
                    game_data['end_game'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # записываю конец игры
                    self.cur.execute("""UPDATE games SET Active = ?, Status = ?, atte = ?, end_game = ? WHERE user_id = ? and Active = ?""",
                                     ("false", "lose",str(game_data['attempts']), game_data['end_game'],message.from_user.id, "true"))
                    self.cur.execute("UPDATE stats SET losses = losses + 1, total_attempts = total_attempts+ ? WHERE user_id = ?",
                        (game_data['attempts'],message.from_user.id,))
                    await message.answer(f"❌ Ты проиграл! Мое число было: {game_data['secret_num']} ", parse_mode="Markdown")
                    self.conn.commit()
                    # Удаляю игру
                    if user_id in self.user_games:
                        del self.user_games[user_id]
                    return
            except ValueError:
                await message.answer("❌ Можно вводить только целые *числа*!", parse_mode="Markdown")
    def set_user_stat(self,user_id):
        id = self.cur.execute("""SELECT COUNT(user_id) FROM stats WHERE user_id = ?""",(user_id,)).fetchone()[0]
        if id == 0: # человек новый и у него нет своей таблицы
            self.cur.execute("INSERT INTO stats(user_id, total, wins, losses, record, total_attempts) VALUES(?, ?, ?, ?, ?, ?)",(user_id, 0, 0, 0, 0, 0))
            self.conn.commit()
            print(f"✅ Таблица пользователя id{user_id} успешно создана")
        else:
            print(f"❌ Пользователь id{user_id} уже добавлен в базу данных")
    def get_stat(self,user_id):
        stat = self.cur.execute("""SELECT total, wins, losses, record, total_attempts FROM stats WHERE user_id = ?""",(user_id,)).fetchall()
        return stat

    def get_history(self,user_id):
        history = self.cur.execute("""SELECT status, secret, atte, start_game, end_game FROM games WHERE user_id = ? ORDER BY id DESC LIMIT 8""",
                                   (user_id,)).fetchall()
        return history

    # Запуск бота
    async def run(self):
        print("🤖Запуск бота!")
        print("⏪Для остановки нажми Ctrl+C")
        print("❤️Приятного пользования!")
        await self.dp.start_polling(self.bot)



if __name__ == '__main__':
    load_dotenv()
    token = os.getenv('TOKEN')
    bot = GuessTheNumber(token)
    asyncio.run(bot.run())






