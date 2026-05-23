import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton

from config import BOT_TOKEN
from questions import holland_questions, klimov_questions, mbti_questions
from scoring import compute_holland, compute_klimov, compute_mbti
from database import users
from report import generate_report

# Инициализация
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Клавиатуры
yes_no_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Да"), KeyboardButton(text="Нет")]], resize_keyboard=True)

# Состояния для FSM
class TestState(StatesGroup):
    holland = State()
    klimov = State()
    mbti = State()

# ---------- СТАРТ ----------
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🧠 Оксфордский подход к твоему будущему.\n\n"
        "Этот тест поможет понять твои сильные стороны и найти направление.\n"
        "Сначала бесплатный блок (тест Холланда, 24 вопроса). После него ты сможешь открыть полный анализ (Климов, MBTI, подробный отчёт).\n\n"
        "Готов? Напиши /test"
    )

# ---------- НАЧАЛО ТЕСТА ----------
@dp.message(Command("test"))
async def cmd_test(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    # Создаём запись о пользователе
    users[user_id] = {"paid": False, "answers": []}
    await state.update_data(block="holland", index=0, answers=[])
    await state.set_state(TestState.holland)
    # Задаём первый вопрос
    await ask_question(message, state)

async def ask_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    block = data["block"]
    idx = data["index"]
    answers = data["answers"]
    if block == "holland":
        if idx < len(holland_questions):
            q = holland_questions[idx]
            await message.answer(f"🧩 Бесплатный блок (Холланд). Вопрос {idx+1}/{len(holland_questions)}:\n\n{q['text']}", reply_markup=yes_no_kb)
        else:
            # Закончили тест Холланда -> вычисляем результат
            holland_res = compute_holland(answers)
            await state.update_data(holland_result=holland_res)
            # Предложение оплатить
            await message.answer(
                f"✅ Бесплатный блок завершён!\n\nВаш ведущий тип по Холланду: *{holland_res['best']}*\n\n"
                "Чтобы пройти углублённую диагностику (методики Климова, MBTI) и получить полный отчёт с дорожной картой — оплатите доступ. Стоимость: 149 рублей (Telegram Stars).\n\n"
                "👉 Нажмите кнопку ниже, чтобы оплатить.",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="💎 Оплатить 149⭐", callback_data="pay")]
                ])
            )
            await state.clear()  # Временно сбрасываем, но результат сохранили
    # Аналогично для других блоков (klimov, mbti) - они будут после оплаты

# ---------- ОБРАБОТКА ОТВЕТОВ НА ТЕСТ ХОЛЛАНДА ----------
@dp.message(TestState.holland)
async def process_holland_answer(message: types.Message, state: FSMContext):
    if message.text not in ["Да", "Нет"]:
        await message.answer("Пожалуйста, ответьте 'Да' или 'Нет'.")
        return
    answer = 1 if message.text == "Да" else 0
    data = await state.get_data()
    answers = data["answers"]
    answers.append(answer)
    idx = data["index"] + 1
    await state.update_data(answers=answers, index=idx)
    if idx < len(holland_questions):
        await ask_question(message, state)
    else:
        # Все вопросы заданы
        await ask_question(message, state)  # он сам завершит блок

# ---------- ОПЛАТА (ЗАГЛУШКА ЧЕРЕЗ TELEGRAM STARS) ----------
@dp.callback_query(lambda c: c.data == "pay")
async def process_pay(callback: types.CallbackQuery, state: FSMContext):
    # Если нужно реальное принятие платежа, требуется настройка через @BotFather и PaymentToken.
    # Сделаем простую имитацию: после оплаты вручную переводим в paid статус.
    # В реальном проекте здесь должен быть вызов bot.send_invoice и предчек.
    await callback.message.answer("🔄 Оплата через Telegram Stars пока в тестовом режиме. Для демо просто напишите /confirm_payment.")
    await callback.answer()

@dp.message(Command("confirm_payment"))
async def confirm_payment(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if user_id not in users:
        await message.answer("Начните тест командой /test сначала.")
        return
    users[user_id]["paid"] = True
    # Запускаем платные блоки
    await message.answer("✅ Доступ к полной диагностике открыт! Переходим к тесту Климова.")
    # Сохраняем новое состояние
    await state.set_state(TestState.klimov)
    await state.update_data(block="klimov", index=0, answers=[])
    await ask_klimov_question(message, state)

async def ask_klimov_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    idx = data["index"]
    if idx < len(klimov_questions):
        q = klimov_questions[idx]
        await message.answer(f"📌 Тест Климова. Вопрос {idx+1}/{len(klimov_questions)}:\n\n{q['text']}", reply_markup=yes_no_kb)
    else:
        # Закончили Климов -> сохраняем результат
        answers = data["answers"]
        klimov_res = compute_klimov(answers)
        await state.update_data(klimov_result=klimov_res)
        # Переходим к MBTI
        await state.set_state(TestState.mbti)
        await state.update_data(block="mbti", index=0, answers=[])
        await ask_mbti_question(message, state)

@dp.message(TestState.klimov)
async def process_klimov_answer(message: types.Message, state: FSMContext):
    if message.text not in ["Да", "Нет"]:
        await message.answer("Ответьте 'Да' или 'Нет'.")
        return
    answer = 1 if message.text == "Да" else 0
    data = await state.get_data()
    answers = data["answers"]
    answers.append(answer)
    idx = data["index"] + 1
    await state.update_data(answers=answers, index=idx)
    if idx < len(klimov_questions):
        await ask_klimov_question(message, state)
    else:
        await ask_klimov_question(message, state)  # завершит и переключит на mbti

async def ask_mbti_question(message: types.Message, state: FSMContext):
    data = await state.get_data()
    idx = data["index"]
    if idx < len(mbti_questions):
        q = mbti_questions[idx]
        await message.answer(f"📊 Личностный опросник. Вопрос {idx+1}/{len(mbti_questions)}:\n\n{q['text']}\n\n(Да – согласен, Нет – не согласен)", reply_markup=yes_no_kb)
    else:
        # Все вопросы MBTI заданы
        answers = data["answers"]
        mbti_type = compute_mbti(answers)
        # Получаем ранее сохранённые результаты
        state_data = await state.get_data()
        holland_res = state_data.get("holland_result")
        klimov_res = state_data.get("klimov_result")
        # Собираем всё вместе
        results = {
            "holland": holland_res,
            "klimov": klimov_res,
            "mbti": mbti_type
        }
        # Генерируем отчёт
        user_id = message.from_user.id
        report_text = generate_report(user_id, users.get(user_id, {}), results)
        await message.answer(report_text, reply_markup=ReplyKeyboardRemove())
        await message.answer("Спасибо за прохождение! Вы можете пройти тест заново командой /test.")
        await state.clear()

@dp.message(TestState.mbti)
async def process_mbti_answer(message: types.Message, state: FSMContext):
    if message.text not in ["Да", "Нет"]:
        await message.answer("Ответьте 'Да' или 'Нет'.")
        return
    answer = 1 if message.text == "Да" else 0
    data = await state.get_data()
    answers = data["answers"]
    answers.append(answer)
    idx = data["index"] + 1
    await state.update_data(answers=answers, index=idx)
    if idx < len(mbti_questions):
        await ask_mbti_question(message, state)
    else:
        await ask_mbti_question(message, state)  # завершит и выдаст отчёт

# ---------- ЗАПУСК ----------
async def main():
    print("✅ Бот запущен и готов к работе")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())