# test pipeline
# test pipeline 2
# test pipeline 3
import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Состояния — шаги диалога с пользователем
class CalorieForm(StatesGroup):
    gender = State()
    age = State()
    weight = State()
    height = State()
    activity = State()

# Клавиатуры
gender_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]],
    resize_keyboard=True,
    one_time_keyboard=True

)

activity_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Минимальная (сидячий образ жизни)")],
        [KeyboardButton(text="Лёгкая (тренировки 1-2 раза в неделю)")],
        [KeyboardButton(text="Средняя (тренировки 3-5 раз в неделю)")],
        [KeyboardButton(text="Высокая (тренировки 6-7 раз в неделю)")],
        [KeyboardButton(text="Очень высокая (регулярный спорт + физический труд)")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.set_state(CalorieForm.gender)
    await message.answer("Привет! Я помогу рассчитать твою норму калорий 🥗\n\nВыбери пол:", reply_markup=gender_kb)

@dp.message(CalorieForm.gender, F.text.in_(["Мужской", "Женский"]))
async def get_gender(message: Message, state: FSMContext):
    await state.update_data(gender=message.text)
    await state.set_state(CalorieForm.age)
    await message.answer("Введи свой возраст (лет):")

@dp.message(CalorieForm.age)
async def get_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введи число 🙂")
        return
    await state.update_data(age=int(message.text))
    await state.set_state(CalorieForm.weight)
    await message.answer("Введи свой вес (кг):")

@dp.message(CalorieForm.weight)
async def get_weight(message: Message, state: FSMContext):
    try:
        weight = float(message.text.replace(",", "."))
    except ValueError:
        await message.answer("Пожалуйста, введи число 🙂")
        return
    await state.update_data(weight=weight)
    await state.set_state(CalorieForm.height)
    await message.answer("Введи свой рост (см):")

@dp.message(CalorieForm.height)
async def get_height(message: Message, state: FSMContext):
    try:
        height = float(message.text.replace(",", "."))
    except ValueError:
        await message.answer("Пожалуйста, введи число 🙂")
        return
    await state.update_data(height=height)
    await state.set_state(CalorieForm.activity)
    await message.answer("Выбери уровень активности:", reply_markup=activity_kb)

@dp.message(CalorieForm.activity)
async def get_activity(message: Message, state: FSMContext):
    activity_map = {
        "Минимальная (сидячий образ жизни)": 1.2,
        "Лёгкая (тренировки 1-2 раза в неделю)": 1.375,
        "Средняя (тренировки 3-5 раз в неделю)": 1.55,
        "Высокая (тренировки 6-7 раз в неделю)": 1.725,
        "Очень высокая (регулярный спорт + физический труд)": 1.9
    }
    if message.text not in activity_map:
        await message.answer("Пожалуйста, выбери вариант из меню 🙂")
        return

    data = await state.get_data()
    await state.clear()

    gender = data["gender"]
    age = data["age"]
    weight = data["weight"]
    height = data["height"]
    activity = activity_map[message.text]

    # Формула Миффлина-Сан Жеора
    if gender == "Мужской":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    calories = bmr * activity

    restart_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔄 Рассчитать заново")]],
        resize_keyboard=True
    )

    await message.answer(
        f"✅ Твоя норма калорий:\n\n"
        f"🔥 Поддержание веса: *{calories:.0f}* ккал\n"
        f"📉 Похудение: *{calories - 300:.0f}* ккал\n"
        f"📈 Набор массы: *{calories + 300:.0f}* ккал",
        parse_mode="Markdown",
        reply_markup=restart_kb
    )


@dp.message(F.text == "🔄 Рассчитать заново")
async def restart(message: Message, state: FSMContext):
    await state.set_state(CalorieForm.gender)
    await message.answer("Выбери пол:", reply_markup=gender_kb)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
