import os
import sqlite3
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
import asyncio
from dotenv import load_dotenv
from handlers import router
from datetime import datetime

async def check_reminders(bot: Bot):
    print("Асинхронная задача проверки времени запущена!✅")
    while True:
        try:
            conn = sqlite3.connect('TaskAndReminder.db')
            cur = conn.cursor()
            now = datetime.now().strftime('%Y-%m-%d %H:%M')
            #print(f"{now[:10]}|{now[11:]}")
            cur.execute('''SELECT chat_id, user_id, reminder FROM reminder WHERE date = ? AND time = ?''', (str(now[:10]),str(now[11:])))
            reminders = cur.fetchall()
            #print(reminders if len(reminders) > 0 else "reminders пустой!")
            for chat_id, user_id, reminder  in reminders:
                try:
                    text_reminder = f"⏰Напоминание на {str(now[:10])} {str(now[11:])}! {reminder}"
                    await bot.send_message(chat_id=chat_id,text=text_reminder,parse_mode=ParseMode.HTML)
                    cur.execute("""DELETE FROM reminder WHERE date = ? AND time = ? AND reminder = ? AND user_id = ?""",
                                (str(now[:10]),str(now[11:]),reminder, user_id))
                    conn.commit()
                except Exception as e:
                    print(f"Ошибка отправки в цикле! {e}")
            conn.close()
        except Exception as e:
            print(f"Ошибка отправки! {e}")

        await asyncio.sleep(30)


async def main():
    load_dotenv()
    bot = Bot(token=os.getenv('TOKEN'))
    asyncio.create_task(check_reminders(bot))
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exiting...")