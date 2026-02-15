import os
import re
import asyncio
from dotenv import load_dotenv
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.default import DefaultBotProperties

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from db import init_db, upsert_user, set_daily, get_user, list_daily_users
from keyboards import main_kb, break_kb
from gpt import FortuneGPT

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
DEFAULT_TZ = os.getenv("TZ", "Europe/Tallinn")

TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

class DailySetup(StatesGroup):
    waiting_time = State()

dp = Dispatcher()
scheduler = AsyncIOScheduler()
gpt = FortuneGPT(api_key=OPENAI_API_KEY, model=OPENAI_MODEL)

async def send_daily_cookie(bot: Bot, chat_id: int):
    await bot.send_message(
        chat_id,
        "🥠 Ваша ежедневная печенька готова.\nНажмите кнопку, чтобы разломить:",
        reply_markup=break_kb(),
    )

def job_id(chat_id: int) -> str:
    return f"daily_{chat_id}"

def schedule_user(bot: Bot, chat_id: int, hhmm: str, tz: str):
    hour, minute = map(int, hhmm.split(":"))
    jid = job_id(chat_id)

    # пересоздаём, если уже есть
    try:
        scheduler.remove_job(jid)
    except Exception:
        pass

    trigger = CronTrigger(hour=hour, minute=minute, timezone=ZoneInfo(tz))
    scheduler.add_job(send_daily_cookie, trigger=trigger, args=[bot, chat_id], id=jid, replace_existing=True)

def unschedule_user(chat_id: int):
    try:
        scheduler.remove_job(job_id(chat_id))
    except Exception:
        pass

@dp.message(CommandStart())
async def start(m: Message):
    upsert_user(m.chat.id, tz=DEFAULT_TZ)
    await m.answer(
        "Привет. Я — печенька с предсказаниями.\n"
        "Можно разломить прямо сейчас или оформить ежедневную. 🥠",
        reply_markup=main_kb(),
    )

@dp.callback_query(F.data == "cookie:break")
async def break_cookie(cq: CallbackQuery):
    user = get_user(cq.message.chat.id)
    tz = (user.tz if user and user.tz else DEFAULT_TZ)

    await cq.answer("Ломаю печеньку…")
    text = await asyncio.to_thread(gpt.generate, tz)
    await cq.message.answer(f"\n\n🥠 Предсказание:\n\n{text}\n\n", reply_markup=main_kb())

@dp.callback_query(F.data == "daily:setup")
async def daily_setup(cq: CallbackQuery, state: FSMContext):
    await cq.answer()
    await state.set_state(DailySetup.waiting_time)
    await cq.message.answer(
        "Ок. Во сколько присылать ежедневную печеньку?\n"
        "Отправь время в формате HH:MM (например, 09:30)."
    )

@dp.message(DailySetup.waiting_time)
async def daily_time_entered(m: Message, state: FSMContext):
    t = m.text.strip()
    if not TIME_RE.match(t):
        await m.answer("Не похоже на HH:MM. Пример: 09:30")
        return

    upsert_user(m.chat.id, tz=DEFAULT_TZ)
    set_daily(m.chat.id, enabled=True, time_hhmm=t, tz=DEFAULT_TZ)

    # планируем
    schedule_user(m.bot, m.chat.id, t, DEFAULT_TZ)

    await state.clear()
    await m.answer(
        f"Принято. Буду присылать печеньку каждый день в {t} ({DEFAULT_TZ}).",
        reply_markup=main_kb(),
    )

@dp.callback_query(F.data == "daily:off")
async def daily_off(cq: CallbackQuery):
    await cq.answer()
    set_daily(cq.message.chat.id, enabled=False)
    unschedule_user(cq.message.chat.id)
    await cq.message.answer("Ежедневная печенька отключена. 🛑", reply_markup=main_kb())

async def on_startup(bot: Bot):
    # восстановление расписания из БД
    for chat_id, daily_time, tz in list_daily_users():
        schedule_user(bot, chat_id, daily_time, tz or DEFAULT_TZ)

async def main():
    init_db()
    bot = Bot(
        BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="Markdown"),
    )
    scheduler.start()
    await on_startup(bot)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
