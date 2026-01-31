from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bots import db

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Настройки ⚙️")],
    [KeyboardButton(text="stuff"), KeyboardButton(text="stuff")]
], resize_keyboard=True)

settings_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Добавить событие", callback_data="add"),
     InlineKeyboardButton(text="Удалить событие", callback_data="remove")],
    [InlineKeyboardButton(text="Мои события", callback_data="show")],
    [InlineKeyboardButton(text="Закрыть панель", callback_data="close")]
])

async def events(table_name, mode):
    kb = InlineKeyboardBuilder()
    for x in await db.get_data(table_name):
        kb.row(InlineKeyboardButton(text=x[1],callback_data=mode + "_" + str(x[0])))
    events_kb = kb.adjust(3)
    events_kb.row(InlineKeyboardButton(text="Назад", callback_data="back"))
    return events_kb.as_markup()
