from aiogram.fsm.state import State, StatesGroup

class AddTask(StatesGroup):
    task = State()

class DelTask(StatesGroup):
    task = State()

class AddReminder(StatesGroup):
    time = State()
    date = State()
    reminder = State()

class DelReminder(StatesGroup):
    index = State()