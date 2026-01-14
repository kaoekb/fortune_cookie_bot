from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥠 Разломить печеньку", callback_data="cookie:break")],
        [InlineKeyboardButton(text="⏰ Ежедневная печенька", callback_data="daily:setup")],
        [InlineKeyboardButton(text="🛑 Отключить ежедневную", callback_data="daily:off")],
    ])

def break_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥠 Разломить печеньку", callback_data="cookie:break")]
    ])
